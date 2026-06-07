# ADR-002: Рисование in-memory в v1; save markup отложен

## Status

Accepted (2026-06-04, revised)

## Context

DeskReview имеет полноценные сохраняемые замечания (`pdfMarkup.ts`). NordReview v1 нужен быстрый pilot для цеха.

## Decision

- **v1:** overlay рисования только in-memory (Pinia); фиксация — **скриншот + PDF-отчёт**.
- **v1.2+:** при необходимости — extract `pdfMarkup.ts`, sidecar, server sync.

## Consequences

- Проще разработка и меньше рисков (нет sync/conflict).
- Пользователь должен явно понимать: без скрина разметка не передаётся.
- Интерфейс store shapes проектировать так, чтобы позже подключить persistence.
