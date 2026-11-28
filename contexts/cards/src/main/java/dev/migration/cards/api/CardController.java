package dev.migration.cards.api;

import dev.migration.cards.api.dto.*;
import dev.migration.cards.application.CardExportJob;
import dev.migration.cards.application.CardQueryService;
import dev.migration.cards.application.CardUpdateService;
import dev.migration.cards.domain.Card;
import dev.migration.cards.domain.CardRepository;
import java.util.List;
import org.springframework.web.bind.annotation.*;

/**
 * REST contract of the cards context. Naming DERIVED BY TEMPLATE (not present in the COBOL code): see README / bounded-contexts.md.
 *  GET  /card                    <- COCRDLIC (transaction CCLI), pagination from `startKey` (PF8) or `beforeKey` (PF7), page = 7 rows
 *  GET  /card/{cardNum}          <- COCRDSLC (CCDL), read by primary key
 *  GET  /card?cardAcctId=        <- COCRDSLC, read by alternate key (CARDAIX)
 *  PUT  /card/{cardNum}          <- COCRDUPC (CCUP), REWRITE
 *  POST /card/export             <- CBACT02C (batch), returns the lines that the batch prints with DISPLAY
 */
@RestController
@RequestMapping("/card")
public class CardController {
    private final CardQueryService query;
    private final CardUpdateService update;
    private final CardExportJob export;
    private final CardRepository repo;

    public CardController(CardQueryService q, CardUpdateService u, CardExportJob e, CardRepository r) { query = q; update = u; export = e; repo = r; }

    @GetMapping
    public Object list(@RequestParam(required = false) String startKey, @RequestParam(required = false) String beforeKey,
                       @RequestParam(required = false) Long cardAcctId) {
        if (cardAcctId != null) return query.byAccount(cardAcctId).stream().map(CardResponse::of).toList();
        List<Card> page = beforeKey != null ? reversed(query.listBackward(beforeKey)) : query.listForward(startKey);
        List<CardResponse> items = page.stream().map(CardResponse::of).toList();
        return new CardPage(items, items.isEmpty() ? null : items.get(0).cardNum(), items.isEmpty() ? null : items.get(items.size() - 1).cardNum());
    }

    @GetMapping("/{cardNum}")
    public CardResponse get(@PathVariable String cardNum) { return CardResponse.of(query.byNumber(cardNum)); }

    @PutMapping("/{cardNum}")
    public CardResponse put(@PathVariable String cardNum, @RequestBody CardUpdateRequest body) { return CardResponse.of(update.update(cardNum, body.toCard(cardNum))); }

    @PostMapping("/export")
    public List<String> exportBatch() { return export.run(repo.findAllOrdered()); }

    private static List<Card> reversed(List<Card> l) { var r = new java.util.ArrayList<>(l); java.util.Collections.reverse(r); return r; }
}
