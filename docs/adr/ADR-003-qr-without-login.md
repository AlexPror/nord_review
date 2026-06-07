# ADR-003: QR без логина; опциональный PIN проекта

## Status

Accepted (2026-06-04)

## Context

Монтажник на объекте не должен проходить OAuth Яндекс. Закрытые объекты могут требовать ограничения доступа.

## Decision

- **v1.0:** публичный opaque token в QR достаточен для pilot; security через entropy + rate limit.
- **v1.1:** опциональный `project_pin` (4–6 цифр) на landing перед открытием PDF.
- OAuth Yandex — **только admin**, не field.

## Consequences

- Утечка QR = доступ к чертежу до revoke; процесс revoke в runbook.
- PIN не защищает от screenshot; организационные меры.
