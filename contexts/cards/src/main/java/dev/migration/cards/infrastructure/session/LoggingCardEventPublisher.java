package dev.migration.cards.infrastructure.session;

import dev.migration.cards.application.port.CardEventPublisher;
import dev.migration.cards.domain.Card;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** STUB: publishes CardUpdated only to the log. Replace with an adapter towards the event bus of the shared core. */
@Component
public class LoggingCardEventPublisher implements CardEventPublisher {
    private static final Logger log = LoggerFactory.getLogger(LoggingCardEventPublisher.class);
    @Override public void cardUpdated(Card before, Card after) { log.info("CardUpdated cardNum={} (stub, no bus)", after.cardNum()); }
}
