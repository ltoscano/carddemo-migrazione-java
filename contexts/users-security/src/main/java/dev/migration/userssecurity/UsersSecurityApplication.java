package dev.migration.userssecurity;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Entry point of the users-security bounded context. */
@SpringBootApplication
public class UsersSecurityApplication {
    public static void main(String[] args) {
        SpringApplication.run(UsersSecurityApplication.class, args);
    }
}
