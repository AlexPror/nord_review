# ADR-004: Яндекс.Диск как единственное хранилище файлов v1

## Status

Accepted (2026-06-04)

## Context

DeskReview уже интегрирован с Yandex Disk API. NordFox использует корпоративный Диск.

## Decision

- v1: PDF source of truth — **Yandex Disk**; PostgreSQL хранит только mapping token → path.
- MVP pilot допускает **public folder**; prod — service refresh token on server.
- Plan B (S3 replica) — v1.1+, не блокирует MVP.

## Consequences

- Зависимость от SLA Яндекса; нужен cache + runbook (OPERATIONS.md §7).
- Миграция на другой storage — отдельный ADR.
