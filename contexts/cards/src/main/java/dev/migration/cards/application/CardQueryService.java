package dev.migration.cards.application;

import dev.migration.cards.domain.*;
import java.util.List;
import org.springframework.stereotype.Service;

/** Read-only use cases: COCRDLIC (paginated list) and COCRDSLC (detail). */
@Service
public class CardQueryService {
    private final CardRepository repo;
    private final int pageSize;

    public CardQueryService(CardRepository repo, @org.springframework.beans.factory.annotation.Value("${cards.page-size:7}") int pageSize) {
        this.repo = repo; this.pageSize = pageSize;
    }

    /** COCRDLIC page forward (PF8): from startKey (included; null = start of file). */
    public List<Card> listForward(String startKey) { return repo.browseForward(startKey == null ? "" : startKey, pageSize); }

    /** COCRDLIC previous page (PF7). */
    public List<Card> listBackward(String beforeKey) { return repo.browseBackward(beforeKey, pageSize); }

    /** COCRDSLC by card number. */
    public Card byNumber(String cardNum) { return repo.findByCardNum(cardNum).orElseThrow(() -> new CardNotFoundException(cardNum)); }

    /** COCRDSLC by account (CARDAIX path). */
    public List<Card> byAccount(long acctId) { return repo.findByCardAcctId(acctId); }
}
