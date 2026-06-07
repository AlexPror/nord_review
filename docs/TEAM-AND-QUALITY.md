# Команда, качество, ADR

Как вести NordReview, когда разработчик один сейчас, но проект рассчитан на рост. Для соло-разработчика — **упрощённый**, но не нулевой процесс.

---

## 1. Definition of Done (DoD) — задача закрыта когда

- [ ] Код в `main` через PR (self-review допустим, но чеклист пройден).
- [ ] TypeScript / Python typecheck без ошибок.
- [ ] Unit-тесты на draw-overlay coords, screenshot report, API schema.
- [ ] Manual smoke на **одном** реальном Android + iPhone для UI-задач.
- [ ] Нет секретов в diff; `.env.example` обновлён если новые env.
- [ ] User-facing текст на **русском**, без технического жаргона для field UI.
- [ ] `CHANGELOG.md` — запись в Unreleased для user-visible изменений.

---

## 2. Git workflow

```
main          — production-ready
develop       — optional; для solo можно только main + feature branches
feature/*     — короткоживущие (< 3 дней)
hotfix/*      — prod fix
```

**Conventional Commits:** `feat:`, `fix:`, `docs:`, `chore:` — для автоматического changelog позже.

**PR template** (`.github/pull_request_template.md`):

- What / Why
- Screenshots (mobile)
- Security impact (yes/no)
- DeskReview repo untouched (yes)

---

## 3. Architecture Decision Records (ADR)

Папка `docs/adr/`. Шаблон:

```markdown
# ADR-001: PostgreSQL вместо SQLite в prod

## Status
Accepted

## Context
...

## Decision
...

## Consequences
...
```

**Первые ADR записать до этапа 3:**

- ADR-001: Monorepo npm workspaces
- ADR-002: Draw in-memory v1 vs saved markup v1.2+
- ADR-003: Public QR without login vs PIN per project
- ADR-004: Yandex Disk as sole file store v1

---

## 4. Code ownership (когда команда > 1)

| Область | Owner |
|---------|-------|
| `packages/draw-overlay` | Frontend |
| `packages/pdf-viewer` | Frontend |
| `apps/api` | Backend |
| `docs/`, infra | Tech lead |
| Security review | Любой PR с auth/proxy |

Файл `CODEOWNERS` — при втором разработчике.

---

## 5. Техдолг

- Бюджет **15–20%** спринта на рефакторинг / тесты / docs.
- Label `tech-debt` в issues; не копить > 10 открытых перед v1.0.

---

## 6. Контракты API

- OpenAPI schema из FastAPI → `apps/api/openapi.json` в CI artifact.
- Frontend `packages/shared/api-types.ts` генерировать **orval** / openapi-typescript (этап 3).
- Breaking API → bump minor + migration note.

---

## 7. Локализация

- v1: **только RU** UI; i18n infrastructure (`vue-i18n`) — заложить ключи, не переводы.
- PDF content — язык чертежа, приложение не переводит.

---

## 8. Accessibility

- WCAG 2.1 Level A minimum для field UI.
- Focus visible на toolbar; aria-labels на icon buttons.
- Не полагаться только на цвет статуса замечания — добавить иконку/текст.

---

## 9. Onboarding нового разработчика

1. Read `README.md` → `DEVELOPMENT-PLAN.md` §1–3.
2. `docker compose up` → `/p/demo`.
3. Прочитать [MIGRATION-FROM-DESKREVIEW.md](MIGRATION-FROM-DESKREVIEW.md) — **не клонировать DeskReview в monorepo**.
4. Первый PR: fix typo в docs (проверка CI).

Оценка: **1 рабочий день** до первого merge.

---

## 10. Оценка сроков (planning poker solo)

Использовать **т-shirt sizes** в issues; не коммитить календарные даты без buffer:

| Size | Календарно (solo, 50% на NordReview) |
|------|--------------------------------------|
| S | 0.5–1 день |
| M | 2–3 дня |
| L | 1 неделя |
| XL | split на подзадачи |

Buffer **×1.3** на интеграцию Yandex и mobile QA.
