package dev.migration.cards.domain;

/**
 * Entity CARDDATA, from app/cpy/CVACT02Y.cpy (01 CARD-RECORD, RECLN 150).
 * Field names = COBOL names in camelCase (including the spelling "Expiraion" of the source).
 * No field has decimals (PIC without V): no BigDecimal; fixed-length numeric identifiers
 * stay long/int and are rendered at fixed width by the codec (leading zeros).
 */
public record Card(
        String cardNum,             // CARD-NUM            PIC X(16)  (primary key)
        long cardAcctId,            // CARD-ACCT-ID        PIC 9(11)  (AIX key)
        int cardCvvCd,              // CARD-CVV-CD         PIC 9(03)
        String cardEmbossedName,    // CARD-EMBOSSED-NAME  PIC X(50)
        String cardExpiraionDate,   // CARD-EXPIRAION-DATE PIC X(10)
        String cardActiveStatus) {  // CARD-ACTIVE-STATUS  PIC X(01)
}
