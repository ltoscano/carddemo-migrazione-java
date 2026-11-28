package dev.migration.messaging;

import static org.junit.jupiter.api.Assertions.*;

import dev.migration.messaging.infrastructure.FailureInjector;
import dev.migration.messaging.infrastructure.FailureInjector.Point;
import jakarta.jms.*;
import java.util.Collections;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.condition.EnabledIf;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jms.config.JmsListenerEndpointRegistry;
import org.springframework.jms.core.BrowserCallback;
import org.springframework.jms.core.JmsTemplate;

/**
 * TARGET PATTERN, NOT equivalence with the legacy. In app-vsam-mq there is no UPDATE to bind to the PUT (COACCT01/CODATE01 only read ACCTDAT);
 * COPAUA0C (authorization module) replies before the IMS write and today the two steps are not atomic (docs/mq-analysis.md). Here we verify
 * that, with Narayana + XA, "GET request + INSERT on PostgreSQL + PUT reply" are ONE transaction: if anything fails before the commit
 * no reply is visible, no row is written, and the request stays on the queue (GET rolled back).
 * Requires an Artemis broker (61616) and PostgreSQL with max_prepared_transactions>0 (5433): scripts/start-local-infra.sh or docker-compose.yml.
 */
@SpringBootTest
@EnabledIf(value = "dev.migration.messaging.XaInfra#up", disabledReason = "Artemis (61616) and/or PostgreSQL (5433) unreachable: XA test skipped, not simulated")
class XaAtomicityTargetPatternTest {
    @Autowired JmsTemplate jms;
    @Autowired JdbcTemplate jdbc;
    @Autowired FailureInjector failures;
    @Autowired JmsListenerEndpointRegistry registry;
    @Autowired QueueProperties queues;

    @BeforeEach void clean() throws Exception {
        failures.set(Point.NONE);
        registry.getListenerContainer("accountRequestListener").stop();       // no consumption while the state is being cleaned
        TimeUnit.MILLISECONDS.sleep(500);
        drain(queues.accountInput()); drain(queues.accountReply());
        jdbc.update("delete from processed_request"); jdbc.update("delete from account_read_model");
        jdbc.update("insert into account_read_model values (1, 'Y', 100.50, 1000, 500, '2020-01-01', '2030-01-01', '2028-01-01', 'GRP')");
        registry.getListenerContainer("accountRequestListener").start();
    }

    private void drain(String q) { jms.setReceiveTimeout(200); while (jms.receive(q) != null) { } }
    private int depth(String q) {
        return jms.browse(q, (BrowserCallback<Integer>) (s, b) -> Collections.list(b.getEnumeration()).size());
    }
    private void send(String text) { jms.send(queues.accountInput(), s -> { TextMessage m = s.createTextMessage(text); m.setJMSCorrelationID("test-corr"); return m; }); }
    private static String req() { return "INQA00000000001" + " ".repeat(985); }

    @Test void commitPublishesReplyAndWritesRow() throws Exception {
        send(req());
        jms.setReceiveTimeout(10_000);
        Message reply = jms.receive(queues.accountReply());
        assertNotNull(reply, "no reply");
        String body = ((TextMessage) reply).getText();
        assertTrue(body.startsWith("ACCOUNT ID : 00000000001ACCOUNT STATUS : YBALANCE : 000000010050"), body.substring(0, 60));
        assertEquals("test-corr", reply.getJMSCorrelationID());
        assertEquals(1, jdbc.queryForObject("select count(*) from processed_request", Integer.class));
    }

    @Test void rollbackAfterDbWriteLeavesNoRowNoReplyAndKeepsRequest() throws Exception { rollbackAt(Point.AFTER_DB_WRITE); }

    @Test void rollbackAfterSendLeavesNoRowNoReplyAndKeepsRequest() throws Exception { rollbackAt(Point.AFTER_SEND); }

    private void rollbackAt(Point p) throws Exception {
        failures.set(p);
        send(req());
        long end = System.currentTimeMillis() + 15_000;
        while (failures.hits() < 1 && System.currentTimeMillis() < end) TimeUnit.MILLISECONDS.sleep(100);
        assertTrue(failures.hits() >= 1, "the failure was never triggered");
        registry.getListenerContainer("accountRequestListener").stop();      // stops further deliveries before verifying
        TimeUnit.MILLISECONDS.sleep(500);
        assertEquals(0, jdbc.queryForObject("select count(*) from processed_request", Integer.class), "row written despite the rollback");
        assertEquals(0, depth(queues.accountReply()), "risposta pubblicata nonostante il rollback");
        assertEquals(1, depth(queues.accountInput()), "the request did not return to the queue (GET not rolled back)");
        failures.set(Point.NONE);
    }
}
