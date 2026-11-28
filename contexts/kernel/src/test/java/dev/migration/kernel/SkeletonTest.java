package dev.migration.kernel;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class SkeletonTest {
    @Test
    void modulePackageIsStable() {
        assertEquals("dev.migration.kernel", SkeletonTest.class.getPackageName());
    }
}
