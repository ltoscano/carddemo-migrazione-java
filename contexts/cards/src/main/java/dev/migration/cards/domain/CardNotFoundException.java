package dev.migration.cards.domain;

/** Equivalent of RESP DFHRESP(NOTFND) in the READs of COCRDSLC/COCRDUPC. */
public class CardNotFoundException extends RuntimeException {
    public CardNotFoundException(String key) { super("Card not found: " + key); }
}
