package dev.migration.cards.application;

import dev.migration.cards.application.port.CardEventPublisher;
import dev.migration.cards.domain.*;
import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * COCRDUPC: READ UPDATE + validations + REWRITE (app/cbl/COCRDUPC.cbl:1427,1477).
 * NOT PORTED (open point): detection of "DATA-WAS-CHANGED-BEFORE-UPDATE" (line 207) -> requires a version/ETag; COULD-NOT-LOCK-FOR-UPDATE (line 205).
 */
@Service
public class CardUpdateService {
    private final CardRepository repo;
    private final CardEventPublisher events;

    public CardUpdateService(CardRepository repo, CardEventPublisher events) { this.repo = repo; this.events = events; }

    @Transactional
    public Card update(String cardNum, Card requested) {
        Card before = repo.findByCardNum(cardNum).orElseThrow(() -> new CardNotFoundException(cardNum));
        Card after = new Card(before.cardNum(), requested.cardAcctId(), requested.cardCvvCd(), requested.cardEmbossedName(),
                requested.cardExpiraionDate(), requested.cardActiveStatus());
        List<String> errors = CardValidation.validate(after);
        if (!errors.isEmpty()) throw new CardValidationException(errors);
        Card saved = repo.save(after);
        events.cardUpdated(before, saved);
        return saved;
    }
}
