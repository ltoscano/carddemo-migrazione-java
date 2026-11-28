package dev.migration.messaging;

import java.net.InetSocketAddress;
import java.net.Socket;

/** Test condition: broker (61616) and PostgreSQL (5433) reachable. Otherwise the XA tests are SKIPPED (never simulated). */
final class XaInfra {
    private XaInfra() {}
    static boolean up() { return open(61616) && open(5433); }
    private static boolean open(int port) {
        try (Socket s = new Socket()) { s.connect(new InetSocketAddress("127.0.0.1", port), 500); return true; } catch (Exception e) { return false; }
    }
}
