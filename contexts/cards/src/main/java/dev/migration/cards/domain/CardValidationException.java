package dev.migration.cards.domain;

import java.util.List;

public class CardValidationException extends RuntimeException {
    private final List<String> errors;
    public CardValidationException(List<String> errors) { super(String.join("; ", errors)); this.errors = errors; }
    public List<String> errors() { return errors; }
}
