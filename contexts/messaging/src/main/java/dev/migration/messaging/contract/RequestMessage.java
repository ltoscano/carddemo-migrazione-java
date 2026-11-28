package dev.migration.messaging.contract;

/**
 * Layout REQUEST-MSG-COPY (COACCT01.cbl:110-113, CODATE01.cbl:110-113), text message of 1000 bytes:
 * WS-FUNC PIC X(04) | WS-KEY PIC 9(11) | WS-FILLER PIC X(985).
 * COACCT01 replies only if WS-FUNC = 'INQA' and WS-KEY > 0 (COACCT01.cbl:393).
 */
public record RequestMessage(String wsFunc, long wsKey) {
    public static final int LENGTH = 1000;

    public static RequestMessage parse(String text) {
        String t = text == null ? "" : text;
        String p = t.length() < LENGTH ? t + " ".repeat(LENGTH - t.length()) : t;
        String key = p.substring(4, 15).trim();
        long k;
        try { k = key.isEmpty() ? 0 : Long.parseLong(key); } catch (NumberFormatException e) { k = 0; }   // WS-KEY non-numeric: treated as 0 (branch "INVALID REQUEST PARAMETERS")
        return new RequestMessage(p.substring(0, 4), k);
    }

    public String format() {
        String f = wsFunc.length() >= 4 ? wsFunc.substring(0, 4) : wsFunc + " ".repeat(4 - wsFunc.length());
        return String.format("%s%011d", f, wsKey) + " ".repeat(985);
    }
}
