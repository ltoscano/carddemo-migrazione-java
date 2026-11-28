package dev.migration.messaging.infrastructure;

import dev.migration.messaging.QueueProperties;
import dev.migration.messaging.contract.DateReply;
import jakarta.jms.JMSException;
import jakarta.jms.TextMessage;
import java.time.LocalDateTime;
import org.springframework.boot.autoconfigure.condition.ConditionalOnExpression;
import org.springframework.jms.annotation.JmsListener;
import org.springframework.jms.core.JmsTemplate;
import org.springframework.stereotype.Component;

/**
 * Equivalent of CODATE01 (CDRD): every request receives 'SYSTEM DATE : mm-dd-yyyy SYSTEM TIME : hh:mm:ss' on CARD.DEMO.REPLY.DATE.
 * Active only if messaging.queues.date-input is configured (the name of the input queue is not in the repo).
 */
@Component
@ConditionalOnExpression("!'${messaging.queues.date-input:}'.isEmpty()")
public class DateRequestListener {
    private final JmsTemplate jms; private final QueueProperties queues;
    public DateRequestListener(JmsTemplate jms, QueueProperties q) { this.jms = jms; this.queues = q; }

    @JmsListener(id = "dateRequestListener", destination = "${messaging.queues.date-input}", containerFactory = "xaListenerFactory")
    public void onMessage(TextMessage in) throws JMSException {
        String reply = DateReply.format(LocalDateTime.now());
        jms.send(queues.dateReply(), s -> { TextMessage m = s.createTextMessage(reply); m.setJMSCorrelationID(in.getJMSCorrelationID()); return m; });
    }
}
