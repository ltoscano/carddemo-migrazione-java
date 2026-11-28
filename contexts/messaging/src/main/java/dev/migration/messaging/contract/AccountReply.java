package dev.migration.messaging.contract;

import java.math.BigDecimal;

/**
 * Layout WS-ACCT-RESPONSE (COACCT01.cbl:131-169) moved into REPLY-MESSAGE X(1000) (space padding, COACCT01.cbl:~420).
 * Labels and lengths from the VALUE/PIC clauses of the source. Amounts S9(10)V99 -> BigDecimal with 2 decimals.
 * NB: COACCT01 does not set WS-ACCT-CURR-CYC-CREDIT / WS-ACCT-CURR-CYC-DEBIT (no MOVE in paragraph 4000): they stay at zero in the reply.
 */
public record AccountReply(long wsAcctId, String wsAcctActiveStatus, BigDecimal wsAcctCurrBal, BigDecimal wsAcctCreditLimit,
                           BigDecimal wsAcctCashCreditLimit, String wsAcctOpenDate, String wsAcctExpiraionDate, String wsAcctReissueDate,
                           String wsAcctGroupId) {

    public String format() {
        String zero = DisplayFormat.s9v99(BigDecimal.ZERO);
        String body = "ACCOUNT ID : " + DisplayFormat.n(wsAcctId, 11)
                + "ACCOUNT STATUS : " + DisplayFormat.x(wsAcctActiveStatus, 1)
                + "BALANCE : " + DisplayFormat.s9v99(wsAcctCurrBal)
                + "CREDIT LIMIT : " + DisplayFormat.s9v99(wsAcctCreditLimit)
                + "CASH LIMIT : " + DisplayFormat.s9v99(wsAcctCashCreditLimit)
                + "OPEN DATE : " + DisplayFormat.x(wsAcctOpenDate, 10)
                + "EXPR DATE : " + DisplayFormat.x(wsAcctExpiraionDate, 10)
                + "REIS DATE : " + DisplayFormat.x(wsAcctReissueDate, 10)
                + "CREDIT BAL : " + zero
                + "DEBIT BAL : " + zero
                + "GROUP ID : " + DisplayFormat.x(wsAcctGroupId, 10);
        return DisplayFormat.x(body, RequestMessage.LENGTH);
    }

    /** Significant length of WS-ACCT-RESPONSE (sum of labels and PICs). */
    public static final int RESPONSE_LENGTH = 13 + 11 + 17 + 1 + 10 + 12 + 15 + 12 + 13 + 12 + 12 + 10 + 12 + 10 + 12 + 10 + 13 + 12 + 12 + 12 + 11 + 10;
}
