package dev.migration.cards.characterization;

import static org.junit.jupiter.api.Assertions.*;

import dev.migration.cards.application.CardExportJob;
import dev.migration.cards.infrastructure.CardRecordCodec;
import dev.migration.cards.infrastructure.memory.InMemoryCardRepository;
import java.util.*;
import org.junit.jupiter.api.*;

/**
 * Level 3 - characterization. Oracle: real output of the COBOL program CBACT02C run with GnuCOBOL (golden/CBACT02C/expected.stdout),
 * generato da scripts/gen-golden.sh a partire da app/data/ASCII/carddata.txt (copia in golden/CBACT02C/input-carddata.txt).
 * The test does NOT invoke the COBOL: it compares the Java with the versioned fixture.
 */
class Cbact02cCharacterizationTest {
    static GoldenFixture fx;
    static List<String> actual;

    @BeforeAll
    static void setUp() throws Exception {
        fx = new GoldenFixture("CBACT02C");
        fx.verifyIntegrity();
        var repo = new InMemoryCardRepository();
        fx.input.forEach(l -> repo.save(CardRecordCodec.parse(l)));
        actual = new CardExportJob().run(repo.findAllOrdered());
    }

    @Test
    void fixtureHasExpectedShape() {
        assertEquals(52, fx.expected.size());              // 50 record + START + END (manifest: stdout_lines)
        assertEquals(fx.caseJson.get("stdout_lines").asInt(), fx.expected.size());
        assertEquals("cobc (GnuCOBOL) 3.2.0", fx.manifest.get("cobc").asText());
    }

    @Test
    void javaOutputMatchesCobolGoldenFieldByField() {
        var diffs = FieldComparator.compare(fx.expected, actual, fx.mask(), fx.header(), fx.footer());
        assertTrue(diffs.isEmpty(), () -> "differenze: " + diffs.stream().limit(5).toList());
    }

    @Test
    void comparatorDetectsRealDifferences() {
        List<String> mutated = new ArrayList<>(actual);
        mutated.set(2, mutated.get(2).substring(0, 30) + "X" + mutated.get(2).substring(31));   // CARD-EMBOSSED-NAME, record 2
        var diffs = FieldComparator.compare(fx.expected, mutated, fx.mask(), fx.header(), fx.footer());
        assertEquals(1, diffs.size());
        assertEquals("CARD-EMBOSSED-NAME", diffs.get(0).field());
    }

    @Test
    void maskedFieldsAreIgnored() {
        List<String> mutated = new ArrayList<>(actual);
        mutated.set(2, mutated.get(2).substring(0, 30) + "X" + mutated.get(2).substring(31));
        assertTrue(FieldComparator.compare(fx.expected, mutated, Set.of("CARD-EMBOSSED-NAME"), fx.header(), fx.footer()).isEmpty());
    }
}
