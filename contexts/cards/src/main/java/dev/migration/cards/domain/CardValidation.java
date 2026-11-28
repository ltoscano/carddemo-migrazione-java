package dev.migration.cards.domain;

import java.util.ArrayList;
import java.util.List;

/**
 * Checks of COCRDUPC (paragraphs 1220-EDIT-CARD .. 1260-EDIT-EXPIRY-YEAR, app/cbl/COCRDUPC.cbl:762-945).
 * PORTED: PIC lengths, status Y/N (FLG-YES-NO-VALID, line 91), month 1-12 (VALID-MONTH, line 95), year 1950-2099 (VALID-YEAR, line 99).
 * TO PORT (see README "What remains"): alphabetic-only name (1230-EDIT-NAME, CONVERTING LIT-ALL-ALPHA-FROM), numeric ccnum format.
 */
public final class CardValidation {
    private CardValidation() {}

    public static List<String> validate(Card c) {
        List<String> e = new ArrayList<>();
        if (c.cardNum() == null || c.cardNum().length() != 16) e.add("cardNum: 16 characters (PIC X(16))");
        if (c.cardAcctId() < 0 || c.cardAcctId() > 99_999_999_999L) e.add("cardAcctId: max 11 digits (PIC 9(11))");
        if (c.cardCvvCd() < 0 || c.cardCvvCd() > 999) e.add("cardCvvCd: max 3 digits (PIC 9(03))");
        if (c.cardEmbossedName() == null || c.cardEmbossedName().length() > 50) e.add("cardEmbossedName: max 50 characters (PIC X(50))");
        if (!"Y".equals(c.cardActiveStatus()) && !"N".equals(c.cardActiveStatus())) e.add("cardActiveStatus: 'Y' or 'N' (FLG-YES-NO-VALID)");
        String d = c.cardExpiraionDate();
        if (d == null || !d.matches("\\d{4}-\\d{2}-\\d{2}")) {
            e.add("cardExpiraionDate: format YYYY-MM-DD (PIC X(10), e.g. data in app/data/ASCII/carddata.txt)");
        } else {
            int year = Integer.parseInt(d.substring(0, 4)), month = Integer.parseInt(d.substring(5, 7));
            if (month < 1 || month > 12) e.add("expiry month 1-12 (VALID-MONTH)");
            if (year < 1950 || year > 2099) e.add("expiry year 1950-2099 (VALID-YEAR)");
        }
        return e;
    }
}
