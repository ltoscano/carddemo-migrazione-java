package dev.migration.cards.api.dto;

import dev.migration.cards.domain.Card;

/** Read DTO: fields of CARD-RECORD (CVACT02Y). */
public record CardResponse(String cardNum, long cardAcctId, int cardCvvCd, String cardEmbossedName, String cardExpiraionDate, String cardActiveStatus) {
    public static CardResponse of(Card c) {
        return new CardResponse(c.cardNum(), c.cardAcctId(), c.cardCvvCd(), c.cardEmbossedName(), c.cardExpiraionDate(), c.cardActiveStatus());
    }
}
