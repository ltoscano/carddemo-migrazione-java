package dev.migration.messaging.infrastructure;

import dev.migration.messaging.application.ProcessedRequestLog;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class JdbcProcessedRequestLog implements ProcessedRequestLog {
    private final JdbcTemplate jdbc;
    public JdbcProcessedRequestLog(JdbcTemplate jdbc) { this.jdbc = jdbc; }

    @Override
    public void record(String correlationId, String func, long key) {
        jdbc.update("insert into processed_request(correlation_id, func, req_key, handled_at) values (?,?,?, now())", correlationId, func, key);
    }
}
