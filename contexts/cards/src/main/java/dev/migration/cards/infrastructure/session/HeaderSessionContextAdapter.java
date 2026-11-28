package dev.migration.cards.infrastructure.session;

import dev.migration.cards.application.port.SessionContextPort;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

/**
 * STUB. Reads the session context from HTTP headers (X-Cdemo-User-Id, X-Cdemo-User-Type, X-Cdemo-Acct-Id, X-Cdemo-Card-Num).
 * In production it will be replaced by an adapter towards the shared core (token/session) that feeds the same 4 COMMAREA fields.
 */
@Component
public class HeaderSessionContextAdapter implements SessionContextPort {
    @Override
    public SessionContext current() {
        if (!(RequestContextHolder.getRequestAttributes() instanceof ServletRequestAttributes a)) return new SessionContext(null, null, null, null);
        HttpServletRequest r = a.getRequest();
        String acct = r.getHeader("X-Cdemo-Acct-Id");
        return new SessionContext(r.getHeader("X-Cdemo-User-Id"), r.getHeader("X-Cdemo-User-Type"), acct == null ? null : Long.valueOf(acct), r.getHeader("X-Cdemo-Card-Num"));
    }
}
