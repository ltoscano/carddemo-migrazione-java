package dev.migration.cards.infrastructure.jpa;

import dev.migration.cards.domain.Card;
import jakarta.persistence.*;

/** Maps the card_data table (schema.sql, derived from CVACT02Y). */
@Entity
@Table(name = "card_data")
public class CardEntity {
    @Id @Column(name = "card_num", length = 16) private String cardNum;
    @Column(name = "card_acct_id", nullable = false) private long cardAcctId;
    @Column(name = "card_cvv_cd", nullable = false) private int cardCvvCd;
    @Column(name = "card_embossed_name", length = 50, nullable = false) private String cardEmbossedName;
    @Column(name = "card_expiraion_date", length = 10, nullable = false) private String cardExpiraionDate;
    @Column(name = "card_active_status", length = 1, nullable = false) private String cardActiveStatus;

    protected CardEntity() {}
    public CardEntity(Card c) {
        this.cardNum = c.cardNum(); this.cardAcctId = c.cardAcctId(); this.cardCvvCd = c.cardCvvCd();
        this.cardEmbossedName = c.cardEmbossedName(); this.cardExpiraionDate = c.cardExpiraionDate(); this.cardActiveStatus = c.cardActiveStatus();
    }
    public Card toDomain() { return new Card(cardNum, cardAcctId, cardCvvCd, cardEmbossedName, cardExpiraionDate, cardActiveStatus); }
}
