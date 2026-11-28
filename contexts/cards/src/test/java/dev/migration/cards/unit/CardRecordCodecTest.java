package dev.migration.cards.unit;

import static org.junit.jupiter.api.Assertions.*;

import dev.migration.cards.domain.Card;
import dev.migration.cards.infrastructure.CardRecordCodec;
import org.junit.jupiter.api.Test;

class CardRecordCodecTest {
    @Test
    void roundTripAndLength() {
        Card c = new Card("0500024453765740", 50000L, 5, "Aniya Von", "2023-03-09", "Y");
        String rec = CardRecordCodec.format(c);
        assertEquals(CardRecordCodec.RECORD_LENGTH, rec.length());
        assertEquals("00000050000", rec.substring(16, 27));   // PIC 9(11) with leading zeros
        assertEquals("005", rec.substring(27, 30));            // PIC 9(03)
        assertEquals(c, CardRecordCodec.parse(rec));
    }

    @Test
    void layoutCoversWholeRecord() {
        var last = CardRecordCodec.LAYOUT.get(CardRecordCodec.LAYOUT.size() - 1);
        assertEquals(CardRecordCodec.RECORD_LENGTH, last.offset() + last.length());
    }
}
