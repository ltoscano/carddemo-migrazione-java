package dev.migration.messaging.infrastructure;

import java.util.concurrent.atomic.AtomicReference;
import org.springframework.stereotype.Component;

/** Failure injection point, used ONLY by the XA rollback tests (default: no failure). */
@Component
public class FailureInjector {
    public enum Point { NONE, AFTER_DB_WRITE, AFTER_SEND }
    private final AtomicReference<Point> point = new AtomicReference<>(Point.NONE);
    private final java.util.concurrent.atomic.AtomicInteger hits = new java.util.concurrent.atomic.AtomicInteger();

    public void set(Point p) { point.set(p); hits.set(0); }
    public int hits() { return hits.get(); }
    void at(Point p) { if (point.get() == p) { hits.incrementAndGet(); throw new IllegalStateException("injected failure after " + p); } }
}
