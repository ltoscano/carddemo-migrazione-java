package dev.migration.cards.api.dto;

import dev.migration.cards.domain.Card;

/** Write DTO: fields of CARD-UPDATE-RECORD (app/cbl/COCRDUPC.cbl:314-320). The key comes from the path, not from the body. */
public record CardUpdateRequest(long cardAcctId, int cardCvvCd, String cardEmbossedName, String cardExpiraionDate, String cardActiveStatus) {
    public Card toCard(String cardNum) { return new Card(cardNum, cardAcctId, cardCvvCd, cardEmbossedName, cardExpiraionDate, cardActiveStatus); }
}
