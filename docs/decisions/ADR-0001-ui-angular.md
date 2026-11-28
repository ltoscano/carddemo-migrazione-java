# ADR-0001: UI: Angular

- Status: accepted (decision of the project owner)
- Date: 2026-11-28

## Context
The legacy application has 17 BMS maps in the base module (21 in total with the optional modules), driven by CICS pseudo-conversational transactions. In the Java migration each screen becomes a **parity rewrite**: a REST back end in Java (Spring Boot, in the bounded context that owns the transaction) and a front end that reproduces the screen. One issue per BMS map/transaction (`kind:ui`), plus one shell issue in the `navigation` context.

## Decision
The front end is written in **Angular** (single application, one routed screen per BMS map).

## Motivation
- Suited to enterprise UI: strongly structured framework (modules, dependency injection, TypeScript), which fits a long-lived application maintained by several teams.
- Reusable components: the 17 maps share the same building blocks (header with transaction id/date/time, titled panels, error/message line, PF-key bar, numeric/alphanumeric fields with fixed length). They are implemented once as components and reused.
- Declarative data binding: BMS fields map to form controls bound to the REST payload; field attributes (length, numeric, protected, required) become declarative validators, which keeps the parity checks (fields, validations, PF keys) mechanical.

## Alternatives considered
| Alternative | Why not chosen |
|---|---|
| React (with a forms library) | Valid and widespread, but less prescriptive: structure, forms and DI must be assembled from libraries, more room for divergence between teams. |
| Vue | Same trade-off as React; smaller enterprise footprint in the target organization. |
| Server-side templates (Thymeleaf/JSF) in Spring | Closest to the pseudo-conversational model and no separate front-end build, but weaker component reuse and client-side validation, and keeps UI logic coupled to the back end. |
| Keeping 3270/BMS emulation (terminal emulator in front of a Java back end) | Minimal change for users, but does not modernize the UI and leaves the PF-key/field model as an unstructured terminal protocol. |

## Consequences
- Acceptance of each UI issue is **parity**: same fields (name, length, attributes), same validations and error messages, same PF-key behaviour as the BMS map and the COBOL program. Behavioural equivalence on recorded screens is blocked until a CICS oracle exists (issues `pending-golden`/`blocked`; no fictitious goldens).
- A shell issue in `navigation` provides routing, the common components and the PF-key service; every map issue depends on it.
- The REST API of each screen belongs to the owning bounded context and is part of its contract.
