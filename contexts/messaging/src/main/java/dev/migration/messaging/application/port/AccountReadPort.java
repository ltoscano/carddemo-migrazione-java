package dev.migration.messaging.application.port;

import java.math.BigDecimal;
import java.util.Optional;

/**
 * Port towards the "accounts" context (owner of ACCTDATA). COACCT01 reads ACCTDAT read-only (EXEC CICS READ DATASET(ACCTDAT), COACCT01.cbl:~397);
 * no write. Here it is a read of the read model exposed by the accounts context.
 */
public interface AccountReadPort {
    Optional<AccountView> byId(long acctId);

    /** Fields MOVEd from ACCOUNT-RECORD (CVACT01Y) to WS-ACCT-RESPONSE in COACCT01. */
    record AccountView(long acctId, String activeStatus, BigDecimal currBal, BigDecimal creditLimit, BigDecimal cashCreditLimit,
                       String openDate, String expiraionDate, String reissueDate, String groupId) {}
}
