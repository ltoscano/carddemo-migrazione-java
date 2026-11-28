package dev.migration.cards.api;

import dev.migration.cards.domain.CardNotFoundException;
import dev.migration.cards.domain.CardValidationException;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class ApiExceptionHandler {
    @ExceptionHandler(CardNotFoundException.class)
    ResponseEntity<Map<String, Object>> notFound(CardNotFoundException e) { return ResponseEntity.status(HttpStatus.NOT_FOUND).body(Map.of("error", e.getMessage())); }

    @ExceptionHandler(CardValidationException.class)
    ResponseEntity<Map<String, Object>> invalid(CardValidationException e) { return ResponseEntity.status(HttpStatus.UNPROCESSABLE_ENTITY).body(Map.of("errors", e.errors())); }
}
