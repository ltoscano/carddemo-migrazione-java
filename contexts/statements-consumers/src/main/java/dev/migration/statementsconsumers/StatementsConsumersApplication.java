package dev.migration.statementsconsumers;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Entry point of the statements-consumers bounded context. */
@SpringBootApplication
public class StatementsConsumersApplication {
    public static void main(String[] args) {
        SpringApplication.run(StatementsConsumersApplication.class, args);
    }
}
