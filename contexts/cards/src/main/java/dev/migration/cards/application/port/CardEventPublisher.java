package dev.migration.cards.application.port;

import dev.migration.cards.domain.Card;

/** Port towards the shared core (event bus). Event published by the context: CardUpdated (contract in README, derived by template). */
public interface CardEventPublisher {
    void cardUpdated(Card before, Card after);
}
