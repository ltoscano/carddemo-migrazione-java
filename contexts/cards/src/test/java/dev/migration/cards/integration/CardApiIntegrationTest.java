package dev.migration.cards.integration;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import dev.migration.cards.domain.Card;
import dev.migration.cards.domain.CardRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

/** Level 2 - integration: Spring Boot + adapter JPA on H2 (schema.sql derived from CVACT02Y) + controller REST. */
@SpringBootTest(properties = "cards.repository=jpa")
@AutoConfigureMockMvc
class CardApiIntegrationTest {
    @Autowired MockMvc mvc;
    @Autowired CardRepository repo;

    @BeforeEach
    void seed() {
        for (int i = 1; i <= 9; i++) repo.save(new Card(String.format("%016d", i), 100L + (i % 2), i, "Name " + i, "2025-01-01", "Y"));
    }

    @Test void getByNumber() throws Exception {
        mvc.perform(get("/card/0000000000000003")).andExpect(status().isOk()).andExpect(jsonPath("$.cardEmbossedName").value("Name 3"));
    }
    @Test void notFoundIs404() throws Exception { mvc.perform(get("/card/9999999999999999")).andExpect(status().isNotFound()); }
    @Test void listIsPagedBy7() throws Exception {
        mvc.perform(get("/card")).andExpect(status().isOk()).andExpect(jsonPath("$.items.length()").value(7)).andExpect(jsonPath("$.lastKey").value("0000000000000007"));
        mvc.perform(get("/card").param("startKey", "0000000000000008")).andExpect(jsonPath("$.items.length()").value(2));
    }
    @Test void backwardPage() throws Exception {
        mvc.perform(get("/card").param("beforeKey", "0000000000000004")).andExpect(jsonPath("$.items.length()").value(3)).andExpect(jsonPath("$.firstKey").value("0000000000000001"));
    }
    @Test void byAccountUsesAlternateKey() throws Exception {
        mvc.perform(get("/card").param("cardAcctId", "101")).andExpect(jsonPath("$.length()").value(5));
    }
    @Test void updateRewritesAndValidates() throws Exception {
        String ok = "{\"cardAcctId\":101,\"cardCvvCd\":7,\"cardEmbossedName\":\"Changed\",\"cardExpiraionDate\":\"2030-05-01\",\"cardActiveStatus\":\"N\"}";
        mvc.perform(put("/card/0000000000000001").contentType(MediaType.APPLICATION_JSON).content(ok)).andExpect(status().isOk());
        mvc.perform(get("/card/0000000000000001")).andExpect(jsonPath("$.cardActiveStatus").value("N"));
        String bad = ok.replace("\"N\"", "\"Q\"");
        mvc.perform(put("/card/0000000000000001").contentType(MediaType.APPLICATION_JSON).content(bad)).andExpect(status().isUnprocessableEntity());
    }
}
