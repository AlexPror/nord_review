# Эксплуатация и observability NordReview

Документ для **prod-среды**, on-call и передачи проекта в IT NordFox. Дополняет [DEVELOPMENT-PLAN.md](DEVELOPMENT-PLAN.md) §13.

---

## 1. SLO / SLA (реалистичные для v1)

| Метрика | Цель v1 | Измерение |
|---------|---------|-----------|
| Доступность landing `/p/*` | 99% в рабочие часы (пн–сб 7–22 MSK) | Uptime monitor |
| Время до первой страницы PDF (p95, 4G) | < 8 с для PDF ≤ 15 MB | RUM / synthetic |
| Ошибки `GET /api/doc/*/pdf` | < 1% запросов | Prometheus counter |
| Восстановление после падения VPS | < 30 мин (ручной redeploy) | Runbook |

**Не обещать** 99.9% до появления редundancy и on-call графика.

---

## 2. Observability stack (минимум)

```
apps/api  → structured JSON logs (stdout) → journald / Loki
          → /metrics (Prometheus) optional v1.1
          → Sentry (self-hosted или EU) — только backend, без PDF body

apps/web  → Sentry browser — sample rate 10%, strip PII
          → custom events: pdf_open_ok, pdf_open_fail, screenshot_add_fail
```

### 2.1 Обязательные лог-поля (backend)

```json
{
  "ts": "ISO8601",
  "level": "info",
  "request_id": "uuid",
  "route": "GET /api/doc/{token}/pdf",
  "token_hash": "sha256 prefix",
  "duration_ms": 420,
  "status": 200,
  "client_ip": "x.x.x.x"
}
```

**Никогда в логах:** полный token, OAuth access_token, содержимое PDF, текст замечаний.

### 2.2 Health checks

| Endpoint | Проверяет |
|----------|-----------|
| `GET /api/health` | Process up |
| `GET /api/health/ready` | PostgreSQL ping + optional Yandex API HEAD |
| `GET /api/health/live` | Liveness для k8s/docker |

### 2.3 Алерты (v1.1)

- 5xx rate > 5% за 5 мин → Telegram/email ответственному
- Disk OAuth refresh fail → admin dashboard banner
- Disk space on VPS < 15%

---

## 3. Runbook: типовые инциденты

### 3.1 «QR ведёт на пустую страницу»

1. Проверить `GET /api/nav/{token}` — 404 → token revoked или опечатка.
2. Проверить `is_active` в БД.
3. Сверить QR на детали с admin export (не staging URL на prod гравировке).

### 3.2 «Чертёж не открывается на телефоне»

1. Размер PDF > лимита (50 MB prod) → инженеру: split PDF или linearize.
2. Yandex Disk 503 → статус Яндекса; включить cached copy если настроен.
3. iOS Safari private mode → IndexedDB недоступен; показать инструкцию «обычный режим Safari».

### 3.3 «Рисование пропало»

1. v1: overlay **только в памяти** — ожидаемое поведение после back/reload.
2. Решение для пользователя: **скриншот** до ухода со страницы.
3. v1.2+: save markup — см. runbook позже.

### 3.4 «После деплоя всё сломалось»

1. Rollback docker tag `nordreview-api:previous`.
2. Static web — откат через GitHub Actions re-run previous artifact.
3. Миграции БД — только forward-compatible; down migration заранее в `scripts/rollback/`.

---

## 4. Backup и восстановление

| Объект | Частота | Хранение | RTO |
|--------|---------|----------|-----|
| PostgreSQL (tokens, audit) | Daily + перед deploy | 30 дней off-site | 4 ч |
| `.env` / secrets | При смене | password manager + offline | 1 ч |
| QR pack exports | При каждом release модуля | Диск `/_meta/qr-releases/` | — |
| PDF файлы | — | **Яндекс.Диск** (source of truth) | — |

**Учение раз в квартал:** restore PostgreSQL на staging из backup.

---

## 5. Release process

1. PR → `main` → CI green (lint, test, build).
2. Tag `v1.x.y` + `CHANGELOG.md`.
3. Deploy **staging** → smoke (Playwright + manual iPhone).
4. Deploy **production** в окно согласованное с цехом (не пятница).
5. Post-deploy: `/api/health/ready`, открыть `/p/demo`.

### Feature flags (env)

```
NORDREVIEW_ENABLE_DRAW=true
NORDREVIEW_ENABLE_SAVED_MARKUP=false   # v1.2+
NORDREVIEW_PDF_MAX_MB=50
NORDREVIEW_MAINTENANCE_MESSAGE=
```

При `MAINTENANCE_MESSAGE` — landing показывает banner, PDF read-only.

---

## 6. Capacity и стоимость (ориентир)

| Ресурс | MVP | 50 одновременных монтажников |
|--------|-----|------------------------------|
| VPS | 2 vCPU, 4 GB RAM | 4 vCPU, 8 GB |
| PostgreSQL | on same VPS | managed PG |
| Egress PDF | ~5 GB/мес | ~50 GB/мес — **кеш PDF на диске VPS** |

Кеш: `Cache-Control` + server-side file cache 24h по `(token, document_version)` — снижает нагрузку на Yandex API.

---

## 7. Зависимость от Яндекс.Диска

| Сценарий | Поведение v1 | v1.1 |
|----------|--------------|------|
| API недоступен | 503 + «Повторите позже» | отдать cached PDF если есть |
| Файл удалён на Диске | 404 + контакт инженера | alert admin |
| Смена корп. аккаунта | Re-OAuth admin | runbook миграции |

**Plan B (не MVP):** read-only replica PDF в object storage (S3-compatible) при publish чертежа.

---

## 8. Мониторинг со стороны пользователя

- В footer: «Сообщить о проблеме» → `mailto:` или форма с `request_id` из ошибки.
- В admin: последние 100 ошибок PDF load (без PII).

См. также [PRODUCT-WORKFLOWS.md](PRODUCT-WORKFLOWS.md) — бизнес-процессы.
