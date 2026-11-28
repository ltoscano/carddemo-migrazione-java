package dev.migration.messaging.infrastructure;

import dev.migration.messaging.application.port.AccountReadPort;
import java.util.Optional;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

/** STUB: reads the account_read_model read model (schema.sql). In production: a call to the accounts context. */
@Repository
public class JdbcAccountReadAdapter implements AccountReadPort {
    private final JdbcTemplate jdbc;
    public JdbcAccountReadAdapter(JdbcTemplate jdbc) { this.jdbc = jdbc; }

    @Override
    public Optional<AccountView> byId(long id) {
        return jdbc.query("select acct_id, active_status, curr_bal, credit_limit, cash_credit_limit, open_date, expiraion_date, reissue_date, group_id from account_read_model where acct_id = ?",
                (rs, i) -> new AccountView(rs.getLong(1), rs.getString(2), rs.getBigDecimal(3), rs.getBigDecimal(4), rs.getBigDecimal(5), rs.getString(6), rs.getString(7), rs.getString(8), rs.getString(9)), id)
                .stream().findFirst();
    }
}
