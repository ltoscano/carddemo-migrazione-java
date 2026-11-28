package dev.migration.messaging;

import static org.junit.jupiter.api.Assertions.*;

import dev.migration.messaging.contract.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import org.junit.jupiter.api.Test;

/** Unit level: layout mapping (no infrastructure). */
class ContractTest {
    @Test void requestRoundTrip() {
        String t = new RequestMessage("INQA", 12345L).format();
        assertEquals(1000, t.length());
        assertEquals("INQA00000012345", t.substring(0, 15));
        assertEquals(new RequestMessage("INQA", 12345L), RequestMessage.parse(t));
    }
    @Test void nonNumericKeyIsZero() { assertEquals(0, RequestMessage.parse("INQAxxxxxxxxxxx").wsKey()); }
    @Test void accountReplyLayout() {
        String r = new AccountReply(7L, "Y", new BigDecimal("123.45"), new BigDecimal("1000.00"), new BigDecimal("500.00"), "2020-01-01", "2030-01-01", "2028-01-01", "GROUPIDXYZ").format();
        assertEquals(1000, r.length());
        assertTrue(r.startsWith("ACCOUNT ID : 00000000007ACCOUNT STATUS : YBALANCE : 000000012345CREDIT LIMIT : 000000100000"));
        assertEquals(AccountReply.RESPONSE_LENGTH, r.stripTrailing().length());
        assertTrue(r.contains("CREDIT BAL : 000000000000DEBIT BAL : 000000000000GROUP ID : GROUPIDXYZ"));
    }
    @Test void negativeAmountsRejectedUntilOverpunchVerified() {
        assertThrows(IllegalArgumentException.class, () -> new AccountReply(1, "Y", new BigDecimal("-1.00"), BigDecimal.ZERO, BigDecimal.ZERO, "", "", "", "").format());
    }
    @Test void dateReply() { assertEquals("SYSTEM DATE : 11-28-2026SYSTEM TIME : 12:00:00", DateReply.format(LocalDateTime.of(2026, 11, 28, 12, 0, 0)).stripTrailing()); }
    @Test void invalidReplies() {
        assertTrue(InvalidRequestReply.accountNotFound(5).startsWith("INVALID REQUEST PARAMETERS ACCT ID : 00000000005"));
        assertTrue(InvalidRequestReply.badFunction(0, "XXXX").contains("FUNCTION : XXXX"));
    }
}
