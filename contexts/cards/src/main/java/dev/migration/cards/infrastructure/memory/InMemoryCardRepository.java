package dev.migration.cards.infrastructure.memory;

import dev.migration.cards.domain.Card;
import dev.migration.cards.domain.CardRepository;
import java.util.*;
import java.util.concurrent.ConcurrentSkipListMap;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Repository;

/** In-memory adapter (default, cards.repository=memory): TreeMap sorted by key = KSDS order. */
@Repository
@ConditionalOnProperty(name = "cards.repository", havingValue = "memory", matchIfMissing = true)
public class InMemoryCardRepository implements CardRepository {
    private final ConcurrentSkipListMap<String, Card> store = new ConcurrentSkipListMap<>();

    @Override public Optional<Card> findByCardNum(String n) { return Optional.ofNullable(store.get(n)); }
    @Override public List<Card> findByCardAcctId(long a) { return store.values().stream().filter(c -> c.cardAcctId() == a).toList(); }
    @Override public List<Card> browseForward(String k, int limit) { return store.tailMap(k, true).values().stream().limit(limit).toList(); }
    @Override public List<Card> browseBackward(String k, int limit) { return store.headMap(k, false).descendingMap().values().stream().limit(limit).toList(); }
    @Override public Card save(Card c) { store.put(c.cardNum(), c); return c; }
    @Override public List<Card> findAllOrdered() { return new ArrayList<>(store.values()); }
}
