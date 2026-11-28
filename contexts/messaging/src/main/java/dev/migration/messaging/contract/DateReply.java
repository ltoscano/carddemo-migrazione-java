package dev.migration.messaging.contract;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * Reply of CODATE01 (CODATE01.cbl, paragraph 4000): STRING 'SYSTEM DATE : ' WS-MMDDYYYY 'SYSTEM TIME : ' WS-TIME.
 * WS-MMDDYYYY = FORMATTIME MMDDYYYY with DATESEP('-') (X(10)), WS-TIME = TIME with TIMESEP (X(8)). Padding to 1000.
 */
public final class DateReply {
    private DateReply() {}
    private static final DateTimeFormatter D = DateTimeFormatter.ofPattern("MM-dd-yyyy"), T = DateTimeFormatter.ofPattern("HH:mm:ss");

    public static String format(LocalDateTime now) {
        return DisplayFormat.x("SYSTEM DATE : " + now.format(D) + "SYSTEM TIME : " + now.format(T), RequestMessage.LENGTH);
    }
}
