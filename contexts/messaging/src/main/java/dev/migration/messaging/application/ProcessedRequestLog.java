package dev.migration.messaging.application;

/**
 * Port of the TARGET PATTERN (not of the legacy): records in a relational table that the request has been served.
 * In app-vsam-mq there is no UPDATE to bind to the reply PUT (ACCTDAT is only read): this write serves to show
 * the XA atomicity "GET + DB write + PUT" required, for example, by a modernized COPAUA0C (reply + authorization update, today not atomic).
 */
public interface ProcessedRequestLog {
    void record(String correlationId, String func, long key);
}
