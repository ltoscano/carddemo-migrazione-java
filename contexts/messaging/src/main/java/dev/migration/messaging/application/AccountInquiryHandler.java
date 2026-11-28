package dev.migration.messaging.application;

import dev.migration.messaging.application.port.AccountReadPort;
import dev.migration.messaging.contract.*;
import org.springframework.stereotype.Component;

/** Logic of COACCT01 4000-PROCESS-REQUEST-REPLY: from the request text to the reply text (without messaging I/O). */
@Component
public class AccountInquiryHandler {
    private final AccountReadPort accounts;
    public AccountInquiryHandler(AccountReadPort accounts) { this.accounts = accounts; }

    public String reply(String requestText) {
        RequestMessage r = RequestMessage.parse(requestText);
        if (!"INQA".equals(r.wsFunc()) || r.wsKey() <= 0) return InvalidRequestReply.badFunction(r.wsKey(), r.wsFunc());
        return accounts.byId(r.wsKey())
                .map(a -> new AccountReply(a.acctId(), a.activeStatus(), a.currBal(), a.creditLimit(), a.cashCreditLimit(), a.openDate(), a.expiraionDate(), a.reissueDate(), a.groupId()).format())
                .orElseGet(() -> InvalidRequestReply.accountNotFound(r.wsKey()));
    }
}
