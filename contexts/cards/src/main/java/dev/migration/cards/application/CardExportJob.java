package dev.migration.cards.application;

import dev.migration.cards.domain.Card;
import dev.migration.cards.infrastructure.CardRecordCodec;
import java.util.ArrayList;
import java.util.List;
import org.springframework.stereotype.Service;

/**
 * Equivalent of CBACT02C (app/cbl/CBACT02C.cbl): reads CARDFILE sequentially by key and DISPLAYs every CARD-RECORD,
 * between the lines 'START OF EXECUTION OF PROGRAM CBACT02C' and 'END OF EXECUTION OF PROGRAM CBACT02C'.
 * The output format is the one that the golden fixture (GnuCOBOL) recorded: records of 150 characters.
 */
@Service
public class CardExportJob {
    public static final String START = "START OF EXECUTION OF PROGRAM CBACT02C";
    public static final String END = "END OF EXECUTION OF PROGRAM CBACT02C";

    public List<String> run(List<Card> allCardsInKeyOrder) {
        List<String> out = new ArrayList<>();
        out.add(START);
        for (Card c : allCardsInKeyOrder) out.add(CardRecordCodec.format(c));
        out.add(END);
        return out;
    }
}
