package dev.migration.messaging.infrastructure;

import dev.migration.messaging.QueueProperties;
import dev.migration.messaging.application.AccountInquiryHandler;
import dev.migration.messaging.application.ProcessedRequestLog;
import dev.migration.messaging.contract.RequestMessage;
import jakarta.jms.JMSException;
import jakarta.jms.TextMessage;
import org.springframework.jms.annotation.JmsListener;
import org.springframework.jms.core.JmsTemplate;
import org.springframework.stereotype.Component;

/**
 * Equivalent of COACCT01 (CDRA): GET of the request from the input queue -> processing -> PUT of the reply on CARD.DEMO.REPLY.ACCT.
 * In the legacy, GET and PUT are in SYNCPOINT (MQGMO-SYNCPOINT COACCT01.cbl:347, MQPMO-SYNCPOINT :475) and COACCT01 writes to no other store.
 * Here the listener is JTA/XA transactional (see XaConfig): GET, write to processed_request (TARGET pattern) and PUT are a single XA transaction.
 * As in the COBOL, the correlation id of the reply is that of the request (MQMD-CORRELID := SAVE-CORELID); MQMD-MSGID cannot be set via JMS (open point).
 */
@Component
public class AccountRequestListener {
    private final AccountInquiryHandler handler;
    private final ProcessedRequestLog log;
    private final JmsTemplate jms;
    private final QueueProperties queues;
    private final FailureInjector failures;

    public AccountRequestListener(AccountInquiryHandler h, ProcessedRequestLog l, JmsTemplate jms, QueueProperties q, FailureInjector f) {
        this.handler = h; this.log = l; this.jms = jms; this.queues = q; this.failures = f;
    }

    @JmsListener(id = "accountRequestListener", destination = "${messaging.queues.account-input:CARDDEMO.REQUEST.QUEUE}", containerFactory = "xaListenerFactory")
    public void onMessage(TextMessage in) throws JMSException {
        String text = in.getText();
        RequestMessage req = RequestMessage.parse(text);
        String reply = handler.reply(text);
        String corr = in.getJMSCorrelationID() != null ? in.getJMSCorrelationID() : in.getJMSMessageID();
        log.record(corr, req.wsFunc(), req.wsKey());                 // DB write (target pattern)
        failures.at(FailureInjector.Point.AFTER_DB_WRITE);
        jms.send(queues.accountReply(), s -> {                       // PUT of the reply
            TextMessage m = s.createTextMessage(reply);
            m.setJMSCorrelationID(in.getJMSCorrelationID());
            return m;
        });
        failures.at(FailureInjector.Point.AFTER_SEND);
    }
}
