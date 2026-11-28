package dev.migration.cards.infrastructure.jpa;

import dev.migration.cards.domain.Card;
import dev.migration.cards.domain.CardRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Repository;

/** Adapter JPA (cards.repository=jpa). Schema: src/main/resources/schema.sql. */
@Repository
@ConditionalOnProperty(name = "cards.repository", havingValue = "jpa")
public class JpaCardRepositoryAdapter implements CardRepository {
    private final SpringDataCardJpa jpa;
    public JpaCardRepositoryAdapter(SpringDataCardJpa jpa) { this.jpa = jpa; }

    @Override public Optional<Card> findByCardNum(String n) { return jpa.findById(n).map(CardEntity::toDomain); }
    @Override public List<Card> findByCardAcctId(long a) { return jpa.findByCardAcctId(a).stream().map(CardEntity::toDomain).toList(); }
    @Override public List<Card> browseForward(String k, int l) { return jpa.forward(k, PageRequest.of(0, l)).stream().map(CardEntity::toDomain).toList(); }
    @Override public List<Card> browseBackward(String k, int l) { return jpa.backward(k, PageRequest.of(0, l)).stream().map(CardEntity::toDomain).toList(); }
    @Override public Card save(Card c) { return jpa.save(new CardEntity(c)).toDomain(); }
    @Override public List<Card> findAllOrdered() { return jpa.findAllByOrderByCardNumAsc().stream().map(CardEntity::toDomain).toList(); }
}
