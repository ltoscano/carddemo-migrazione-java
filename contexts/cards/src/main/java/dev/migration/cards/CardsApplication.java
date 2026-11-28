package dev.migration.cards;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Bounded context "cards": programs COCRDLIC, COCRDSLC, COCRDUPC (online), CBACT02C (batch). */
@SpringBootApplication
public class CardsApplication {
    public static void main(String[] args) {
        SpringApplication.run(CardsApplication.class, args);
    }
}
