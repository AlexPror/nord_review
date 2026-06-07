# ADR-001: Monorepo, FastAPI + Vue 3 + PostgreSQL

## Status

Accepted (2026-06-06)

## Context

NordReview v1 requires mobile-first field UX, PDF proxy backend, QR tokens, and selective extract from DeskReview. Single-repo coordination reduces drift between API contract and frontend types.

## Decision

- **Monorepo** with npm workspaces (`apps/web`, `packages/*`) and Python API in `apps/api`.
- **Frontend:** Vue 3 + TypeScript + Vite + Pinia; feature packages under `packages/`.
- **Backend:** FastAPI (Python 3.11+), PostgreSQL 15+ in docker-compose from day 0.
- **DeskReview (`3d_viewer`)** remains read-only reference; no submodule.

## Consequences

- Shared types via `packages/shared` and OpenAPI (stage 3+).
- CI runs lint, typecheck, and package tests in one pipeline.
- Deploy: static web + API container + managed Postgres.
