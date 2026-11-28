-- Derived from app/cpy/CVACT02Y.cpy (CARD-RECORD, RECLN 150). Primary key = KEYS(16 0) of CARDFILE.jcl; index = AIX on CARD-ACCT-ID.
-- Mapping: X(n) -> VARCHAR(n); 9(n) without decimals -> NUMERIC(n,0) (no V in the record: no BigDecimal with scale); FILLER X(59) not mapped.
CREATE TABLE IF NOT EXISTS card_data (
    card_num              VARCHAR(16)  NOT NULL,   -- CARD-NUM          PIC X(16)
    card_acct_id          NUMERIC(11,0) NOT NULL,  -- CARD-ACCT-ID      PIC 9(11)
    card_cvv_cd           NUMERIC(3,0)  NOT NULL,  -- CARD-CVV-CD       PIC 9(03)
    card_embossed_name    VARCHAR(50)  NOT NULL,   -- CARD-EMBOSSED-NAME PIC X(50)
    card_expiraion_date   VARCHAR(10)  NOT NULL,   -- CARD-EXPIRAION-DATE PIC X(10) (spelling as in the source)
    card_active_status    VARCHAR(1)   NOT NULL,   -- CARD-ACTIVE-STATUS PIC X(01)
    PRIMARY KEY (card_num)
);
CREATE INDEX IF NOT EXISTS card_data_acct_idx ON card_data (card_acct_id);   -- AIX (CARDAIX)
