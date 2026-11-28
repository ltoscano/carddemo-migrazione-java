package dev.migration.cards.application.port;

/**
 * Port towards the shared core: session context = COMMAREA of app/cpy/COCOM01Y.cpy (CARDDEMO-COMMAREA).
 * The bounded context "cards" uses only a part of it: CDEMO-USER-ID, CDEMO-USER-TYPE, CDEMO-ACCT-ID, CDEMO-CARD-NUM.
 * The real implementation (core session/token) is not in this skeleton: see infrastructure/session.
 */
public interface SessionContextPort {
    SessionContext current();

    /** Subset of the COMMAREA (COBOL names in camelCase). CDEMO-USRTYP-ADMIN='A', CDEMO-USRTYP-USER='U' (COCOM01Y). */
    record SessionContext(String cdemoUserId, String cdemoUserType, Long cdemoAcctId, String cdemoCardNum) {}
}
