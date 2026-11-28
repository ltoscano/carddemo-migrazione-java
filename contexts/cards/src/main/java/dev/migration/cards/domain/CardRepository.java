package dev.migration.cards.domain;

import java.util.List;
import java.util.Optional;

/** Persistence port of the CARDDATA entity (file CARDDAT / path CARDAIX). Interface only: the adapters are in infrastructure. */
public interface CardRepository {
    /** COCRDSLC: EXEC CICS READ FILE(CARDDAT) RIDFLD(WS-CARD-RID-CARDNUM) (app/cbl/COCRDSLC.cbl:742). */
    Optional<Card> findByCardNum(String cardNum);

    /** COCRDSLC: EXEC CICS READ FILE(CARDAIX) RIDFLD(WS-CARD-RID-ACCT-ID) (app/cbl/COCRDSLC.cbl:783). */
    List<Card> findByCardAcctId(long cardAcctId);

    /** COCRDLIC: STARTBR/READNEXT on the CARDDAT file in key order, starting from startKey included (app/cbl/COCRDLIC.cbl:1129,1146). */
    List<Card> browseForward(String startKey, int limit);

    /** COCRDLIC: STARTBR/READPREV (app/cbl/COCRDLIC.cbl:1273,1294): records with a key strictly lower than beforeKey, in descending order. */
    List<Card> browseBackward(String beforeKey, int limit);

    /** COCRDUPC: EXEC CICS REWRITE (app/cbl/COCRDUPC.cbl:1477). */
    Card save(Card card);

    /** CBACT02C: complete sequential read in key order. */
    List<Card> findAllOrdered();
}
