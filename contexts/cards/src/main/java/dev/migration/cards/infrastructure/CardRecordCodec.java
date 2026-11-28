package dev.migration.cards.infrastructure;

import dev.migration.cards.domain.Card;
import java.util.List;

/** Codec of the fixed record CARD-RECORD (app/cpy/CVACT02Y.cpy, RECLN 150). Offset = sum of the PIC lengths (cf. layout computed by legacyscan). */
public final class CardRecordCodec {
    public static final int RECORD_LENGTH = 150;

    /** Layout posizionale: nome COBOL, offset, lunghezza. */
    public record Field(String name, int offset, int length) {}

    public static final List<Field> LAYOUT = List.of(
            new Field("CARD-NUM", 0, 16),
            new Field("CARD-ACCT-ID", 16, 11),
            new Field("CARD-CVV-CD", 27, 3),
            new Field("CARD-EMBOSSED-NAME", 30, 50),
            new Field("CARD-EXPIRAION-DATE", 80, 10),
            new Field("CARD-ACTIVE-STATUS", 90, 1),
            new Field("FILLER", 91, 59));

    private CardRecordCodec() {}

    public static String format(Card c) {
        return pad(c.cardNum(), 16) + String.format("%011d", c.cardAcctId()) + String.format("%03d", c.cardCvvCd())
                + pad(c.cardEmbossedName(), 50) + pad(c.cardExpiraionDate(), 10) + pad(c.cardActiveStatus(), 1) + " ".repeat(59);
    }

    public static Card parse(String rec) {
        String r = rec.length() < RECORD_LENGTH ? rec + " ".repeat(RECORD_LENGTH - rec.length()) : rec;
        return new Card(r.substring(0, 16), Long.parseLong(r.substring(16, 27).trim()), Integer.parseInt(r.substring(27, 30).trim()),
                r.substring(30, 80).stripTrailing(), r.substring(80, 90).stripTrailing(), r.substring(90, 91));
    }

    private static String pad(String s, int n) {
        String v = s == null ? "" : s;
        return v.length() >= n ? v.substring(0, n) : v + " ".repeat(n - v.length());
    }
}
