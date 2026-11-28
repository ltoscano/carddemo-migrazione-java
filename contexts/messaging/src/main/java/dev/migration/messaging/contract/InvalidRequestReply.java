package dev.migration.messaging.contract;

/** COACCT01 reply for an invalid request or missing account (NOTFND): text 'INVALID REQUEST PARAMETERS ' + ... (COACCT01.cbl:~415-440). */
public final class InvalidRequestReply {
    private InvalidRequestReply() {}

    /** Ramo NOTFND: 'INVALID REQUEST PARAMETERS ' 'ACCT ID : ' WS-KEY. */
    public static String accountNotFound(long wsKey) {
        return DisplayFormat.x("INVALID REQUEST PARAMETERS ACCT ID : " + DisplayFormat.n(wsKey, 11), RequestMessage.LENGTH);
    }

    /** Invalid function/key branch: ... 'ACCT ID : ' WS-KEY 'FUNCTION : ' WS-FUNC. */
    public static String badFunction(long wsKey, String wsFunc) {
        return DisplayFormat.x("INVALID REQUEST PARAMETERS ACCT ID : " + DisplayFormat.n(wsKey, 11) + "FUNCTION : " + DisplayFormat.x(wsFunc, 4), RequestMessage.LENGTH);
    }
}
