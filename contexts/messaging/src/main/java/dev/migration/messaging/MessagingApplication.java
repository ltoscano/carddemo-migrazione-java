package dev.migration.messaging;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;

/** Bounded context "messaging": Java equivalent of COACCT01 (transaction CDRA) and CODATE01 (CDRD), app/app-vsam-mq/cbl. */
@SpringBootApplication
@ConfigurationPropertiesScan
public class MessagingApplication {
    public static void main(String[] args) { SpringApplication.run(MessagingApplication.class, args); }
}
