package dev.migration.messaging.contract;

import java.math.BigDecimal;

/** Formatting of the fixed-width DISPLAY fields of the messages. */
final class DisplayFormat {
    private DisplayFormat() {}

    static String x(String s, int n) {
        String v = s == null ? "" : s;
        return v.length() >= n ? v.substring(0, n) : v + " ".repeat(n - v.length());
    }

    static String n(long v, int digits) { return String.format("%0" + digits + "d", v); }

    /**
     * PIC S9(10)V99 DISPLAY: 12 digits with the implied decimal point. The sign overpunch (last digit) is NOT reproduced:
     * negative values are rejected until there is a real message to verify it against (open point).
     */
    static String s9v99(BigDecimal v) {
        if (v.signum() < 0) throw new IllegalArgumentException("negative amount: sign overpunch not verified (open point)");
        return String.format("%012d", v.movePointRight(2).setScale(0, java.math.RoundingMode.UNNECESSARY).longValueExact());
    }
}
