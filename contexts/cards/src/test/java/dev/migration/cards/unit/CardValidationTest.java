package dev.migration.cards.unit;

import static org.junit.jupiter.api.Assertions.*;

import dev.migration.cards.domain.Card;
import dev.migration.cards.domain.CardValidation;
import org.junit.jupiter.api.Test;

/** Level 1 - unit: domain rules without Spring. */
class CardValidationTest {
    private Card card(String status, String exp) { return new Card("0500024453765740", 50000L, 123, "Aniya Von", exp, status); }

    @Test void validCardPasses() { assertTrue(CardValidation.validate(card("Y", "2023-03-09")).isEmpty()); }
    @Test void statusMustBeYorN() { assertEquals(1, CardValidation.validate(card("X", "2023-03-09")).size()); }
    @Test void monthMustBe1to12() { assertTrue(CardValidation.validate(card("Y", "2023-13-09")).stream().anyMatch(s -> s.contains("month"))); }
    @Test void yearMustBe1950to2099() { assertTrue(CardValidation.validate(card("Y", "1949-01-01")).stream().anyMatch(s -> s.contains("year"))); }
    @Test void cardNumMustBe16() { assertFalse(CardValidation.validate(new Card("123", 1, 1, "A", "2023-03-09", "Y")).isEmpty()); }
}
