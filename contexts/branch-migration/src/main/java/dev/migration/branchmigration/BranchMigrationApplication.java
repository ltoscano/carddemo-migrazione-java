package dev.migration.branchmigration;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Entry point of the branch-migration bounded context. */
@SpringBootApplication
public class BranchMigrationApplication {
    public static void main(String[] args) {
        SpringApplication.run(BranchMigrationApplication.class, args);
    }
}
