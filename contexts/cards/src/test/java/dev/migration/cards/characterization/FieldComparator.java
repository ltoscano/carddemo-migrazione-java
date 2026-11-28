package dev.migration.cards.characterization;

import dev.migration.cards.infrastructure.CardRecordCodec;
import java.util.*;

/** Field-by-field comparison (CVACT02Y layout) between expected output (COBOL) and actual output (Java), masking non-deterministic fields. */
final class FieldComparator {
    record Diff(String kind, int record, String field, String expected, String actual) {}

    static List<Diff> compare(List<String> expected, List<String> actual, Set<String> mask, int header, int footer) {
        List<Diff> d = new ArrayList<>();
        List<String> eb = expected.subList(header, expected.size() - footer), ab = actual.subList(header, actual.size() - footer);
        if (eb.size() != ab.size()) d.add(new Diff("record-count", 0, "", String.valueOf(eb.size()), String.valueOf(ab.size())));
        for (int i = 0; i < Math.min(eb.size(), ab.size()); i++) {
            for (var f : CardRecordCodec.LAYOUT) {
                if (f.name().equals("FILLER") || mask.contains(f.name())) continue;
                String e = slice(eb.get(i), f), a = slice(ab.get(i), f);
                if (!e.equals(a)) d.add(new Diff("field", i + 1, f.name(), e, a));
            }
        }
        if (!expected.subList(0, header).equals(actual.subList(0, header))) d.add(new Diff("header", 0, "", expected.get(0), actual.get(0)));
        if (!expected.subList(expected.size() - footer, expected.size()).equals(actual.subList(actual.size() - footer, actual.size()))) d.add(new Diff("footer", 0, "", "", ""));
        return d;
    }
    private static String slice(String line, CardRecordCodec.Field f) {
        String l = line.length() < f.offset() + f.length() ? line + " ".repeat(f.offset() + f.length() - line.length()) : line;
        return l.substring(f.offset(), f.offset() + f.length());
    }
}
