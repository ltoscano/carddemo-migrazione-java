package dev.migration.cards.characterization;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

/** Loads a golden fixture (src/test/resources/golden/<program>/) and verifies its integrity with the SHA-256 manifest. */
final class GoldenFixture {
    final Path dir; final JsonNode caseJson; final JsonNode manifest;
    final List<String> expected; final List<String> input;

    GoldenFixture(String program) throws Exception {
        dir = Path.of(GoldenFixture.class.getResource("/golden/" + program).toURI());
        ObjectMapper m = new ObjectMapper();
        caseJson = m.readTree(dir.resolve("case.json").toFile());
        manifest = m.readTree(dir.resolve("manifest.json").toFile());
        expected = Files.readAllLines(dir.resolve("expected.stdout"), StandardCharsets.ISO_8859_1);
        input = Files.readAllLines(dir.resolve("input-carddata.txt"), StandardCharsets.ISO_8859_1);
    }

    /** The manifest records the SHA-256 values produced by gen-golden.sh: if a file changes, the fixture is corrupted. */
    void verifyIntegrity() throws Exception {
        manifest.get("outputs").fields().forEachRemaining(e -> check(e.getKey(), e.getValue().asText()));
        manifest.get("inputs").fields().forEachRemaining(e -> checkFile("input-carddata.txt", e.getValue().get("sha256").asText()));
    }
    private void check(String name, String sha) { checkFile(name, sha); }
    private void checkFile(String name, String sha) {
        try {
            byte[] h = MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(dir.resolve(name)));
            String hex = HexFormat.of().formatHex(h);
            if (!hex.equals(sha)) throw new AssertionError("fixture corrotta: " + name + " sha256 " + hex + " != manifest " + sha);
        } catch (IOException | java.security.NoSuchAlgorithmException e) { throw new RuntimeException(e); }
    }
    Set<String> mask() {
        Set<String> s = new HashSet<>();
        caseJson.path("mask").forEach(n -> s.add(n.asText()));
        return s;
    }
    int header() { return caseJson.path("record_layout").path("header_lines").asInt(0); }
    int footer() { return caseJson.path("record_layout").path("footer_lines").asInt(0); }
}
