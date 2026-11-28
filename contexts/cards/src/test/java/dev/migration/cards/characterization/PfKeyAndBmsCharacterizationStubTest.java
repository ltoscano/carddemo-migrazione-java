package dev.migration.cards.characterization;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

/**
 * STUB (open point): comparison of the CICS behaviour of COCRDLIC/COCRDSLC/COCRDUPC (keys PF3/PF7/PF8/PF12, BMS maps COCRDLI/COCRDSL/COCRDUP,
 * EIBAID, COMMAREA) with the Java. GnuCOBOL does not run EXEC CICS: a CICS emulator or the capture of 3270 sessions from a real environment is needed.
 * Until then the online behaviour is covered only by the unit and integration levels (not characterization).
 */
class PfKeyAndBmsCharacterizationStubTest {
    @Disabled("Open point: no way to run EXEC CICS/BMS in this environment; see README section 'What remains'")
    @Test
    void pfKeysAndMapsMatchLegacy() {}
}
