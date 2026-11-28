-- Account read model (STUB of the accounts context): CVACT01Y fields used by COACCT01 to build WS-ACCT-RESPONSE.
CREATE TABLE IF NOT EXISTS account_read_model (
    acct_id            BIGINT PRIMARY KEY,
    active_status      VARCHAR(1)    NOT NULL,
    curr_bal           NUMERIC(12,2) NOT NULL,     -- S9(10)V99
    credit_limit       NUMERIC(12,2) NOT NULL,
    cash_credit_limit  NUMERIC(12,2) NOT NULL,
    open_date          VARCHAR(10),
    expiraion_date     VARCHAR(10),
    reissue_date       VARCHAR(10),
    group_id           VARCHAR(10)
);
-- TARGET PATTERN (not present in the legacy): register of served requests, written in the same XA transaction as the PUT.
CREATE TABLE IF NOT EXISTS processed_request (
    id             BIGSERIAL PRIMARY KEY,
    correlation_id VARCHAR(128),
    func           VARCHAR(4),
    req_key        BIGINT,
    handled_at     TIMESTAMP
);
