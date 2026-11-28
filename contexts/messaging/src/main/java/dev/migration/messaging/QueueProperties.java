package dev.migration.messaging;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * Queue names. Reply/error: constants in the COBOL source (COACCT01.cbl:198,294; CODATE01.cbl:147,243).
 * Input: NOT in the code (the program is started by a trigger and reads MQTM-QNAME, COACCT01.cbl:191); the only name in the repo is in the README
 * (app/app-vsam-mq/README.md:53 CARDDEMO.REQUEST.QUEUE), inconsistent with the code: see open points. That is why it is configurable.
 */
@ConfigurationProperties(prefix = "messaging.queues")
public record QueueProperties(String accountInput, String dateInput, String accountReply, String dateReply, String error) {
    public QueueProperties {
        if (accountInput == null) accountInput = "CARDDEMO.REQUEST.QUEUE";
        if (dateInput == null) dateInput = "";                          // empty = CODATE01 listener not active (name unknown)
        if (accountReply == null) accountReply = "CARD.DEMO.REPLY.ACCT";
        if (dateReply == null) dateReply = "CARD.DEMO.REPLY.DATE";
        if (error == null) error = "CARD.DEMO.ERROR";
    }
}
