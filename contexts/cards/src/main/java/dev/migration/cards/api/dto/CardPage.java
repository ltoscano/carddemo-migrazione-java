package dev.migration.cards.api.dto;

import java.util.List;

/** COCRDLIC page: rows + keys for PF7/PF8 (nextKey = first key of the next page). */
public record CardPage(List<CardResponse> items, String firstKey, String lastKey) {}
