# План разработки NordReview

**Версия документа:** 1.2  
**Дата:** 04.06.2026 (rev. 3 — упрощение: рисование без save)
**Продукт:** NordReview — полевой просмотр чертежей NordFox  
**Заказчик контекста:** АО «Техностайл» / бренд **NORDFOX**  
**Эталон кода:** DeskReview (`3d_viewer`) — **только чтение и выборочный extract**

---

## Содержание

1. [Цели и границы](#1-цели-и-границы)
2. [Уроки DeskReview](#2-уроки-deskreview-учесть-с-первого-дня)
3. [Архитектура](#3-архитектура)
4. [Стек технологий](#4-стек-технологий)
5. [Функциональные модули](#5-функциональные-модули)
6. [Модель данных](#6-модель-данных)
7. [API](#7-api-backend)
8. [Frontend: маршруты и компоненты](#8-frontend-маршруты-и-компоненты)
9. [Интеграция Яндекс.Диск](#9-интеграция-яндексдиск)
10. [QR и манифест](#10-qr-и-манифест)
11. [Безопасность](#11-безопасность-сводка)
12. [Этапы разработки](#12-этапы-разработки)
13. [DevOps и репозиторий](#13-devops-и-репозиторий)
14. [Тестирование и качество](#14-тестирование-и-качество)
15. [Правовое и организационное](#15-правовое-и-организационное)
16. [Roadmap после v1](#16-roadmap-после-v1)
17. [Риски](#17-риски)
18. [Что было упущено — добавлено в v1.1 плана](#18-что-было-упущено--добавлено-в-v11-плана)
19. [Версионирование чертежа (PDF)](#19-версионирование-чертежа-pdf)
20. [Полевой UX и мобильные ограничения](#20-полевой-ux-и-мобильные-ограничения)
21. [Связанные документы](#21-связанные-документы)

---

## 1. Цели и границы

### 1.1 Миссия

**NordReview** — профессиональный **mobile-first** инструмент для производства и монтажа NordFox:

1. Сканирование **QR** на профиле / документации → стабильная web-страница.
2. Просмотр **PDF-чертежа** в браузере (без AutoCAD).
3. **Рисование** поверх листа (стрелка, линия, рамка, текст) — **только в сессии**, без сохранения.
4. **Скриншот** области (PDF + разметка) + **PDF-отчёт** из скриншотов.
5. Файлы на **Яндекс.Диске**; QR не меняется при обновлении PDF.

> **Сохраняемые замечания** (sidecar JSON, статусы, экспорт слоя) — **не в v1**. Добавим отдельным этапом, если понадобится (опыт DeskReview `pdfMarkup.ts` уже есть).

### 1.2 Пользователи

| Роль | Устройство | Сценарий |
|------|------------|----------|
| **Монтажник / цех** | Смартфон | QR → чертёж → рисование → скрин → отчёт |
| **Мастер / прораб** | Планшет | То же + отчёт на смену |
| **Инженер КМД** | ПК + телефон | Admin: манифест, QR, структура Диска |
| **Начальник** | Телефон | Демо: «работает за 30 секунд» |

### 1.3 In scope (v1.0)

- QR-лендинг `/p/{token}`
- PDF viewer (PDF.js), zoom/pan, миниатюры страниц
- **Рисование на PDF** (overlay в RAM: arrow, line, rect, text; undo; **без сохранения**)
- Скриншот (PDF + overlay) → редактор → корзина → PDF-отчёт (jspdf)
- PWA (manifest + offline shell UI, не PDF)
- Backend: навигация по токену, proxy PDF, OAuth Диска для admin
- Admin UI (минимальный): проекты, слоты профилей, генерация QR
- Бренд NordFox / NR (см. [BRAND.md](BRAND.md))
- **Web Share API** — отправка PDF-отчёта мастеру
- Баннер ревизии чертежа (`document_version`, дата)
- Structured errors + `request_id` для поддержки

### 1.4 Out of scope (v1.0)

- 3D, STEP, GLB, Viewer3D
- Чат, Yjs, WebSocket, Телемост
- 3D-замечания, измерения, сборка
- Полный аналог workspace DeskReview (split 2D/3D/диск/чат)
- Сохраняемые замечания: sidecar JSON, IndexedDB, статусы, экспорт «PDF с пометками»
- Server sync markup (`PUT /api/doc/.../markup`)
- Import `deskreview-markup.json`

> Расширение до 3D — отдельный продуктовый этап «NordReview + DeskReview engine», не смешивать репозитории на v1.

### 1.5 Связь с DeskReview

| NordReview | DeskReview |
|------------|------------|
| Поле, NordFox, QR | Офис, согласование, 3D |
| Рисование **в сессии** + скрин | Полноценные **замечания** с save/export |
| Отдельный git-репозиторий | `AlexPror/3D_viewer` без изменений |

Таблица переноса: [MIGRATION-FROM-DESKREVIEW.md](MIGRATION-FROM-DESKREVIEW.md).

---

## 2. Уроки DeskReview (учесть с первого дня)

Опыт разработки DeskReview v1.7–1.11 — **обязательные архитектурные решения** для NordReview:

| # | Урок DeskReview | Решение NordReview |
|---|-----------------|-------------------|
| 1 | `App.vue` ~5000 строк — всё в одном файле | **Feature packages** + тонкий `apps/web/App.vue` |
| 2 | Sidecar markup | **Не в v1** — скриншот = фиксация; save — v1.x+ |
| 3 | IndexedDB для черновиков | Только **корзина скриншотов** (IndexedDB/local), не слой рисования |
| 4 | OAuth Диска in-memory | Persistent encrypted store |
| 5 | Production mode — placeholder | QR — **first-class route**, не переключатель режима |
| 6 | Desktop-first PDF UI | **Mobile-first** CSS; toolbar снизу; 44 px targets |
| 7 | Скриншот-отчёт смешан с 3D measure report | Отдельный `packages/report` без 3D |
| 8 | CORS/секреты для dev | `.env.example` + fail-fast prod |
| 9 | Нет версии формата | Для **save-замечаний** позже — `formatVersion`; v1 не нужен |
| 11 | Уход со страницы | Рисование **не сохраняется** — при back достаточно «Разметка сбросится» (без блокирующего modal) |
| 12 | sha256 sidecar | **Не в v1** (нет sidecar) |
| 13 | Замечания на другом телефоне | v1: только **скриншот/отчёт** передаётся Share; save — позже |
| 14 | Нет structured errors для поля | `ApiError` code + RU message; `request_id` для IT |
| 15 | PDF.js worker с CDN | **Self-host** worker в `public/` (CSP, offline shell) |
| 16 | iOS Safari memory на больших PDF | Лимит размера + progressive load; warn до открытия |
| 17 | Staging QR попал в гравировку | Prod-only QR export + watermark STAGING |
| 18 | Нет OpenAPI / contract tests | openapi.json в CI; типы для frontend |
| 19 | Один разработчик = bus factor | ADR, runbooks, [TEAM-AND-QUALITY.md](TEAM-AND-QUALITY.md) |

---

## 3. Архитектура

### 3.1 Принципы

- **Component / package boundaries** — UI не импортирует server.
- **Unidirectional data:** API → stores (Pinia) → components.
- **Overlay рисования** — in-memory Pinia store; composited в скриншот; **не пишем на диск**.
- **QR token ≠ path на Диске** — indirection через backend (architecture note).
- **Расширяемость:** позже вынести overlay в `packages/markup-core` (DeskReview `pdfMarkup.ts`) — интерфейс store заложить с v1.

### 3.2 Структура monorepo

```
nord_review/
├── apps/
│   ├── web/                 # Vue 3 + Vite — PWA, mobile-first
│   │   ├── src/
│   │   │   ├── routes/      # /p/:token, /doc/:id, /admin/*
│   │   │   ├── layouts/     # FieldLayout, AdminLayout
│   │   │   ├── stores/      # Pinia
│   │   │   └── App.vue      # < 200 строк
│   └── api/                 # FastAPI (Python 3.11+)
│       ├── routers/
│       │   ├── nav.py       # QR tokens
│       │   ├── documents.py # PDF proxy
│       │   ├── yadisk.py    # extract from DeskReview
│       │   ├── manifest.py
│       │   └── admin.py
│       ├── models/
│       ├── services/
│       └── main.py
├── packages/
│   ├── draw-overlay/        # v1: лёгкий canvas/SVG overlay, in-memory only
│   ├── pdf-viewer/          # PdfViewer mobile + overlay hook
│   ├── screenshot/          # capture (pdf+overlay), editor, gallery
│   ├── report/              # jspdf export
│   ├── yadisk-ui/           # tree (admin only)
│   └── shared/              # logger, types, api-client
│   # markup-core/           # v1.x+: extract pdfMarkup.ts когда понадобится save
├── brand/                   # NR logo, colors.css
├── docs/                    # этот план
├── scripts/                 # deploy, migrate
├── docker-compose.yml
├── package.json             # npm workspaces
├── pyproject.toml           # optional uv/poetry for api
└── README.md
```

### 3.3 Диаграмма потоков

```mermaid
flowchart TB
  subgraph field [Поле — смартфон]
    QR[QR scan]
    Landing["/p/{token}"]
    PDF[PDF Viewer]
    Draw[Рисование in-memory]
    Shot[Скриншот]
    Report[PDF-отчёт]
  end

  subgraph admin [Admin — инженер]
    AdmUI[Admin UI]
    Manifest[Манифест YAML/JSON]
    QRGen[Генерация QR]
    DiskTree[Дерево Диска]
  end

  subgraph backend [apps/api]
    NavAPI[nav tokens DB]
    DocProxy[PDF proxy]
    Yadisk[Yandex Disk OAuth]
  end

  subgraph storage [Хранилище]
    YD[(Яндекс.Диск)]
    DB[(PostgreSQL)]
  end

  QR --> Landing
  Landing --> NavAPI
  NavAPI --> DB
  Landing --> PDF
  PDF --> DocProxy
  DocProxy --> YD
  Draw --> PDF
  PDF --> Shot
  Draw --> Shot
  Shot --> Report
  AdmUI --> Manifest
  Manifest --> NavAPI
  QRGen --> NavAPI
  DiskTree --> Yadisk
  Yadisk --> YD
```

### 3.4 Слои frontend

```
pages (routes)
  └── features/
        ├── field-landing/
        ├── pdf-session/      # viewer + draw overlay + screenshot
        ├── report-basket/
        └── admin/
  └── packages/               # dumb/presentational + logic
```

**Правило импортов:** `routes` → `features` → `packages` → `shared`. Обратные импорты запретить ESLint rule.

---

## 4. Стек технологий

| Слой | Выбор | Обоснование |
|------|-------|-------------|
| Frontend | Vue 3 + TypeScript + Vite | Уже в DeskReview; reuse компонентов |
| State | Pinia | Проще Vuex; stores по feature |
| PDF render | pdfjs-dist | Проверен в DeskReview |
| Report | jspdf | Скриншот-отчёт |
| Validation | zod | API + draw-overlay types |
| pdf-lib | — | **v1.x+** сохраняемые замечания / flatten PDF |
| Backend | FastAPI | yadisk_routes уже есть |
| DB | PostgreSQL 15+ | Tokens, audit; не SQLite в prod |
| Cache | Redis (optional v1.1) | Rate limit, session |
| QR gen | qrcode / segno | PNG/SVG для производства |

**Не использовать в v1:** Three.js, OCCT, Yjs, SQLite (prod).

---

## 5. Функциональные модули

### 5.1 QR Landing (`/p/{token}`)

**Источник идей:** `App.vue` production-mode, `session-yandex-disk-qr-architecture.md`.

- Заголовок: проект, фасад, модуль, слот профиля (`P1`…`P4`).
- Primary CTA: «Открыть чертёж» → `/doc/{token}` или inline viewer.
- Secondary: список PDF модуля (если несколько).
- Footer: NordReview · NordFox, **ревизия и дата** документа (из манифеста).
- Offline: страница «Нет сети» (static shell).
- Блок «Сообщить о проблеме» (email/телефон IT с `request_id` при ошибке).
- Detect in-app browser (Telegram/WeChat) → «Откройте в Safari/Chrome».

### 5.2 PDF Viewer (mobile)

**Источник:** `PdfViewer.vue` — extract + refactor.

| Функция | MVP | v1.1 |
|---------|-----|------|
| Pinch zoom | ✓ | |
| Pan | ✓ | |
| Миниатюры страниц | ✓ | |
| Ctrl+wheel zoom | | desktop admin |
| Виртуализация 100+ стр. | ✓ | |
| Поворот страницы | | ✓ |
| Предупреждение размер > N MB | ✓ | |
| Режим высокой контрастности | | ✓ (поле, солнце) |
| Touch 48 px (перчатки) | | ✓ toggle |

### 5.3 Рисование на PDF (сессия, без сохранения)

**Источник идей:** overlay в `PdfViewer.vue`; **не** переносим `pdfMarkup.ts` / sidecar в v1.

**Инструменты v1:** arrow, line, rect, text; undo (stack ~20); clear page / clear all.

**Намеренно нет в v1:**

- Сохранение в IndexedDB / JSON / server
- Статусы замечаний (`remarkStatus`)
- Экспорт «PDF с пометками» (pdf-lib)
- Автосохранение, beforeunload modal
- Список замечаний в sidebar

**Поведение:**

- Shapes живут в **Pinia `useDrawOverlayStore`** до закрытия документа или «Очистить».
- При уходе назад — toast «Разметка не сохраняется» (не блокируем).
- **Скриншот** — единственный способ «зафиксировать» разметку для передачи.

**Mobile UX:**

- Toolbar снизу; один активный инструмент; min 44 px.
- Цвета: 2–3 preset (красный, жёлтый, белый) — без палитры на v1.

**v1.x+ (если понадобится):** пакет `markup-core` из DeskReview — save, sidecar, статусы.

### 5.4 Скриншот и отчёт

**Источник:** `ScreenshotEditorModal`, `ReportScreenshotsModal`, `ScreenshotFlyToBasket`, `App.vue` export.

Flow:

1. Кнопка «Скриншот» → rasterize текущей страницы PDF **+ overlay рисования**.
2. Редактор (упрощённый): crop, arrow, text.
3. В корзину → badge в header (как DeskReview toolbar).
4. «Все скриншоты» → галерея, reorder, delete, download PNG.
5. «Экспорт отчёта PDF» → titul + images + дата + meta проекта.
6. **«Поделиться»** (`navigator.share`) — PDF отчёт или PNG в WhatsApp / email.

**Не включать v1:** отправка в корп. чат DeskReview (`sendScreenshotToChat`).

### 5.5 Admin

- Login (JWT, httpOnly cookie).
- CRUD проектов / модулей / profile slots.
- Import manifest YAML.
- Preview QR + download PNG/SVG pack (ZIP для цеха).
- Подключение Яндекс.Диска (OAuth) + обзор папки `чертеж/`.
- Revoke token.

### 5.6 PWA

- `manifest.webmanifest`: name NordReview, icons NR.
- Service worker: cache static assets only.
- «Добавить на главный экран» — инструкция на landing.

---

## 6. Модель данных

### 6.1 NavToken (PostgreSQL)

```sql
CREATE TABLE nav_tokens (
  id UUID PRIMARY KEY,
  token VARCHAR(32) UNIQUE NOT NULL,  -- public, high entropy
  project_code VARCHAR(64) NOT NULL,
  facade_code VARCHAR(64),
  module_code VARCHAR(64) NOT NULL,
  profile_slot VARCHAR(16),          -- P1..P4
  label TEXT,
  component_id VARCHAR(64),
  yandex_pdf_path TEXT NOT NULL,     -- internal, never exposed raw
  document_version INT DEFAULT 1,
  document_date DATE,                -- дата ревизии для цеха
  pdf_sha256 CHAR(64),             -- cache invalidation; не для sidecar в v1
  pdf_size_bytes BIGINT,
  project_pin_hash TEXT,             -- optional bcrypt, v1.1
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  revoked_at TIMESTAMPTZ
);

CREATE TABLE audit_events (
  id UUID PRIMARY KEY,
  actor_user_id UUID,
  action VARCHAR(64) NOT NULL,
  entity_type VARCHAR(32),
  entity_id UUID,
  meta JSONB,
  ip INET,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_nav_tokens_token ON nav_tokens(token) WHERE is_active;
```

### 6.2 Draw overlay (in-memory, frontend only)

```typescript
interface DrawShape {
  id: string
  type: 'arrow' | 'line' | 'rect' | 'text'
  page: number
  // normalized 0..1 coords relative to page
  x1: number
  y1: number
  x2: number
  y2: number
  text?: string
  color: string
  strokeRel: number
}
```

Persist **только** скриншоты в корзине отчёта (`ScreenshotItem[]`), не shapes.

### 6.3 Screenshot item

```typescript
interface ScreenshotItem {
  id: string
  documentKey: string
  pageNumber: number
  dataUrl: string  // JPEG preferred
  caption?: string
  createdAt: string
  projectCode?: string
}
```

### 6.4 Manifest (YAML → import)

См. пример в `3d_viewer/notes/session-yandex-disk-qr-architecture.md` §5.

---

## 7. API (backend)

Base: `https://api.<domain>/` или same-origin `/api/`.

| Method | Path | Auth | Описание |
|--------|------|------|----------|
| GET | `/api/nav/{token}` | Public | Meta для landing (без internal paths) |
| GET | `/api/doc/{token}/pdf` | Public + rate limit | Stream PDF |
| POST | `/api/admin/login` | — | JWT |
| GET | `/api/admin/projects` | JWT admin | |
| POST | `/api/admin/manifest/import` | JWT | YAML → tokens |
| POST | `/api/admin/tokens/{id}/revoke` | JWT | |
| GET | `/api/admin/qr/{token}.png` | JWT | QR image |
| POST | `/api/yadisk/oauth/url` | JWT | From DeskReview |
| GET | `/api/yadisk/private/list` | JWT | Admin tree |
| GET | `/api/health` | Public | Liveness |
| GET | `/api/health/ready` | Public | DB + Disk |
| GET | `/api/openapi.json` | Internal/VPN | Contract |

**Стандарт ошибки:**

```json
{
  "error": {
    "code": "PDF_TOO_LARGE",
    "message": "Чертёж слишком большой для телефона. Обратитесь к инженеру.",
    "requestId": "req_abc123"
  }
}
```

**Response `/api/nav/{token}` (public):**

```json
{
  "label": "Каркас левый",
  "project": "Объект X",
  "module": "M-001",
  "profileSlot": "P1",
  "documentVersion": 2,
  "documentDate": "2026-05-28",
  "pdfSizeMb": 4.2,
  "openUrl": "/doc/a8f3k2x9",
  "supportPhone": "+7 …"
}
```

---

## 8. Frontend: маршруты и компоненты

| Route | Component | Пакет |
|-------|-----------|-------|
| `/p/:token` | `FieldLandingPage` | apps/web |
| `/doc/:token` | `DocumentSessionPage` | features/pdf-session |
| `/admin/login` | `AdminLoginPage` | apps/web |
| `/admin/projects` | `AdminProjectsPage` | features/admin |
| `/admin/qr/:token` | `QrPreviewPage` | features/admin |

### Ключевые компоненты (packages)

```
packages/draw-overlay/
  DrawCanvas.vue
  useDrawOverlayStore.ts
  drawTypes.ts
  compositePageWithOverlay.ts   # для скриншота

packages/pdf-viewer/
  PdfCanvas.vue
  PdfThumbnails.vue
  PdfToolbarMobile.vue
  usePdfDocument.ts

packages/screenshot/
  ScreenshotCapture.ts
  ScreenshotEditorModal.vue
  ReportGalleryModal.vue
  FlyToBasket.vue

packages/report/
  buildScreenshotReportPdf.ts
```

---

## 9. Интеграция Яндекс.Диск

### 9.1 Роли доступа

| Сценарий | Механизм |
|----------|----------|
| **Поле (QR)** | Server reads PDF with **service account** or cached download URL; worker **never** OAuth |
| **Admin** | OAuth Yandex as in DeskReview `yadisk_routes.py` |
| **Demo / pilot** | Public folder link — только dev/staging |

### 9.2 Extract из DeskReview

Файл: `server/yadisk_routes.py` → `apps/api/routers/yadisk.py`

**Убрать при переносе:** coupling с collab cookies если не нужен.

**Добавить:** server-side only token storage.

### 9.3 Регламент папок

Использовать структуру из architecture note: `…/M-001/чертеж/*.pdf`.

### 9.4 Кеш PDF на сервере (v1.1)

- При первом `GET /api/doc/{token}/pdf` — stream + write `/var/cache/nordreview/{token}/{version}.pdf`.
- TTL 24–72 h; invalidate при `document_version` change.
- Снижает rate limits Yandex и latency на объекте.

### 9.5 Сервисный аккаунт vs OAuth пользователя

| Подход | Плюсы | Минусы |
|--------|-------|--------|
| OAuth инженера (DeskReview) | Быстрый старт | Token expires; не для 24/7 поля |
| **Yandex OAuth app + refresh на server** | Поле без login | Нужен corp Disk admin |
| Публичная папка DELIVERY | MVP за 2 дня | Слабее контроль доступа |

**Решение MVP:** public folder pilot → migrate to service token (ADR-004).

---

## 10. QR и манифест

### 10.1 Pipeline

1. Инженер готовит `manifest.yaml`.
2. Admin import → создаются записи `nav_tokens` + folders check on Disk.
3. Export `qr-pack.zip`: `P1.png` … `P4.png` + `labels.pdf` для цеха.
4. Гравировка по регламенту NordFox (коррекция H).

### 10.2 URL

Production: `https://nr.nordfox.ru/p/{token}` (пример; согласовать домен).

Staging: `https://staging.nr…/p/{token}`.

---

## 11. Безопасность (сводка)

Полный документ: [SECURITY.md](SECURITY.md).

**Top 5 must-have до prod:**

1. Opaque tokens ≥ 128 bit + rate limiting.
2. PDF только через proxy, SSRF allowlist.
3. OAuth secrets не в frontend; encrypted at rest.
4. CSP + sanitize **text** в draw overlay (XSS).
5. HTTPS + HSTS + private GitHub.

---

## 12. Этапы разработки

### Этап 0 — Инициализация (2–3 дня)

- [ ] Git repo `nord_review` (private GitHub).
- [ ] Monorepo scaffold: `apps/web`, `apps/api`, `packages/*`.
- [ ] `brand/colors.css`, logo NR SVG.
- [ ] `.env.example`, Docker compose (postgres + api + web).
- [ ] CI: lint + typecheck + `npm test` draw-overlay + report.
- [ ] `docs/adr/ADR-001` … `004`; PR template; `CHANGELOG.md`.
- [ ] **DeskReview не трогаем.**

**Deliverable:** пустое приложение «Hello NordReview», health API, деплой staging.

### Этап 1 — MVP demo для начальника (5–7 дней)

- [ ] Hardcoded token `demo` → один PDF (public Disk или static file).
- [ ] Mobile PDF viewer (extract PdfViewer core).
- [ ] Landing `/p/demo` в стиле NordFox.
- [ ] Скриншот → 1-page PDF report.
- [ ] PWA manifest.
- [ ] Web Share на экспорте отчёта.
- [ ] Error states (RU) + demo `request_id`.

**Deliverable:** телефон начальника → QR → PDF → скрин → PDF отчёт → Share.

### Этап 2 — Рисование + скриншот (4–6 дней)

- [ ] `packages/draw-overlay` — in-memory shapes, undo, composite для capture.
- [ ] Интеграция overlay в pdf-viewer.
- [ ] Extract screenshot/report из DeskReview (без markup save).
- [ ] Unit tests: normalized coords, composite canvas.

### Этап 3 — Backend tokens + Disk (7–10 дней)

- [ ] PostgreSQL migrations.
- [ ] `GET /api/nav/{token}`, `GET /api/doc/{token}/pdf`.
- [ ] Extract yadisk routes; service token path.
- [ ] Admin login + import manifest (minimal UI).
- [ ] QR PNG generation.
- [ ] Alembic migrations; seed `demo` token.
- [ ] OpenAPI → typed client.

### Этап 4 — Production hardening (5–7 дней)

- [ ] Security checklist [SECURITY.md](SECURITY.md).
- [ ] Rate limits, audit log.
- [ ] Backup DB script + restore drill на staging.
- [ ] Instructions для цеха + инженеров ([PRODUCT-WORKFLOWS.md](PRODUCT-WORKFLOWS.md)).
- [ ] NOTICE licenses.
- [ ] Playwright E2E в CI; manual matrix iOS/Android.
- [ ] [OPERATIONS.md](OPERATIONS.md) runbooks; uptime monitor.

### Этап 5 — Pilot на объекте (2–4 недели, параллельно поддержке)

- [ ] 1 реальный модуль, 4 QR, обучение 15 мин.
- [ ] KPI review с начальником (см. PRODUCT-WORKFLOWS §7).
- [ ] Сбор обратной связи; backlog v1.1.

**Итого до v1.0:** ~4–6 недель одного разработчика (+ pilot); **demo этапа 1** — ~1 неделя.  
**С buffer ×1.3 и 50% занятости:** планируйте **8–10 недель** до уверенного prod.

---

## 13. DevOps и репозиторий

### 13.1 GitHub — чего достаточно

| Задача | GitHub |
|--------|--------|
| Private git, PR, code review | ✅ |
| Actions CI (build, test) | ✅ |
| Dependabot | ✅ |
| GitHub Pages | ⚠️ только static frontend, **без** API/OAuth |
| Hosting prod API + DB | ❌ нужен VPS / Yandex Cloud / Selectel |
| Stable QR domain | ❌ DNS + TLS (Let's Encrypt) |

**Вывод:** GitHub **достаточен для разработки и CI**; для цеха нужен **сервер + домен** (~500–2000 ₽/мес VPS + домен).

### 13.2 Рекомендуемый deploy

```
GitHub Actions:
  push main → build web → rsync/scp to VPS / S3 static
              build api  → docker pull on VPS
VPS:
  nginx (TLS) → /api → uvicorn
              → /    → static web
  postgres
```

### 13.3 Окружения

| Env | Назначение |
|-----|------------|
| local | docker-compose |
| staging | demo PDF, test Disk |
| production | NordFox internal VPN или public HTTPS |

---

## 14. Тестирование и качество

| Уровень | Что |
|---------|-----|
| Unit | draw-overlay coords, composite, token generator |
| Component | Vitest + Vue Test Utils: toolbar, gallery |
| E2E | Playwright: `/p/demo` → open PDF → screenshot |
| Manual | iPhone + Android mid-range; слабый 4G |
| Security | OWASP ZAP baseline; token brute smoke |
| Contract | OpenAPI diff on PR (breaking change gate) |
| Visual | Optional Percy/chromatic — только admin UI v1.1 |

**Performance budgets:** PDF first page < 3 s on 4G; bundle viewer chunk < 500 KB gzip (pdf.js worker отдельно).

**Device matrix (обязательный manual перед release):**

| Device | Browser | Pass |
|--------|---------|------|
| iPhone 12+ | Safari | |
| Samsung A33/A54 | Chrome | |
| iPad | Safari landscape | |

---

## 15. Правовое и организационное

- Scope NordReview vs DeskReview — см. `3d_viewer/notes/session-2026-05-28-tz-production-qr.md`.
- Расширение scope на **рисование + скриншот-отчёт** — **письменно дополнить** согласование (изначально устное ТЗ — только QR→PDF).
- Исходники NordReview могут оставаться у автора; компании — лицензия на deploy.
- Не использовать реальные чертежи в public demo repo.

---

## 16. Roadmap после v1

| Версия | Функции |
|--------|---------|
| v1.1 | PIN на проект; PDF cache on server |
| v1.2 | **Сохраняемые замечания** (markup-core, sidecar, pdf-lib) |
| v1.3 | Import `deskreview-markup.json` |
| v2.0 | Optional 3D link «открыть в DeskReview» |

---

## 17. Риски

| Риск | Вероятность | Митигация |
|------|-------------|-----------|
| Начальник ждёт «всё DeskReview за неделю» | Высокая | Demo этапа 1 + таблица in/out |
| Яндекс OAuth задержка на prod | Средняя | Pilot public folder |
| PDF 200+ MB на mobile | Средняя | Server tile/pdf linearized; warn |
| Юридический спор о IP | Средняя | Письменное ТЗ v1.1 |
| Случайная правка DeskReview | Низкая | Отдельный repo, policy |
| Монтажник ждёт «замечания в облаке» | Средняя | UI: «сохраняется только скрин»; Share отчёта |
| iOS kill tab → потеря рисования | Низкая | Ожидаемо; скрин до ухода |
| Яндекс Disk API rate limit | Средняя | Server cache; backoff |
| Bus factor (1 dev) | Высокая | Docs, ADR, runbooks |
| Конфликт двух ревизий PDF на Диске | Средняя | Regламент имён; admin validation on import |

---

## 18. Что было упущено — добавлено в v1.1 плана

Профессиональный аудит исходного плана v1.0. Критичные пробелы:

| # | Пробел | Где закрыто |
|---|--------|-------------|
| 1 | **Жизненный цикл ревизии чертежа** | §19, [PRODUCT-WORKFLOWS.md](PRODUCT-WORKFLOWS.md) §1 |
| 2 | **Ожидание save замечаний** | §5.3: только скрин; save в v1.2 |
| 3 | **Web Share** вместо «корп. чата» | §5.4 |
| 4 | **Эксплуатация** (SLO, runbooks, rollback) | [OPERATIONS.md](OPERATIONS.md) |
| 5 | **RACI** кто обновляет PDF / QR | PRODUCT-WORKFLOWS §3 |
| 6 | **Staging vs prod QR** | PRODUCT-WORKFLOWS §5 |
| 7 | **iOS / in-app browsers / перчатки / солнце** | §20, PRODUCT-WORKFLOWS §4 |
| 8 | **Pilot этап** после hardening | §12 этап 5 |
| 9 | **DoD, ADR, OpenAPI** | [TEAM-AND-QUALITY.md](TEAM-AND-QUALITY.md) |
| 10 | **PDF cache + Plan B** при падении Yandex | §9.4, OPERATIONS §7 |
| 11 | **Structured API errors** | §7 |
| 12 | **Реалистичный calendar buffer** | §12 итого |

---

## 19. Версионирование чертежа (PDF)

```
Admin обновляет PDF на Диске
  → bump document_version + pdf_sha256
Field открывает тот же QR
  → API возвращает новую version + дата на landing
  → in-memory рисование сбрасывается при reload (ожидаемо)
```

Sidecar / mismatch markup — **не применимо в v1**.

---

## 20. Полевой UX и мобильные ограничения

| Ограничение | Решение |
|-------------|---------|
| iOS Safari 50MB+ PDF | Pre-check size; suggest «открыть на планшете/inженеру split» |
| IndexedDB cleared | Только корзина скриншотов; рисование не persist |
| `navigator.share` absent | Fallback download |
| Low memory tab kill | Рисование теряется — делать скрин до ухода |
| PDF.js worker CDN blocked | Self-host `pdf.worker.min.mjs` |

---

## 21. Связанные документы

| Документ | Назначение |
|----------|------------|
| [OPERATIONS.md](OPERATIONS.md) | Prod, мониторинг, runbooks, release |
| [PRODUCT-WORKFLOWS.md](PRODUCT-WORKFLOWS.md) | Бизнес-процессы, RACI, обучение цеха |
| [TEAM-AND-QUALITY.md](TEAM-AND-QUALITY.md) | DoD, ADR, git, onboarding |
| [SECURITY.md](SECURITY.md) | Threat model |
| [BRAND.md](BRAND.md) | UI NordFox |
| [MIGRATION-FROM-DESKREVIEW.md](MIGRATION-FROM-DESKREVIEW.md) | Extract code |

---

## Приложение A — чеклист «не сломать DeskReview»

- [ ] Рабочая копия DeskReview: только `git pull`, без commit из nord_review session.
- [ ] Нет submodule `3d_viewer` внутри nord_review на этапе 0.
- [ ] Copy-paste файлов — в новые paths с rename.
- [ ] Issues NordReview — в репо `nord_review`, не в `3D_viewer`.

---

## Приложение B — первое сообщение начальнику (шаблон)

```
Запускаем NordReview — мобильный сервис NordFox:
QR на профиле → чертёж на телефоне → нарисовал → скрин → отчёт PDF.
Рисование не сохраняется — только скриншоты.
Чертежи на Яндекс.Диске, QR не меняем при обновлении файла.
Через 7 дней — рабочий demo на телефоне.
Полная версия с админкой и всеми профилями — 4–6 недель.
3D и чат — отдельно (DeskReview), в NordReview не входят.
```

---

**Документ поддерживает:** `README.md`, [BRAND.md](BRAND.md), [SECURITY.md](SECURITY.md), [MIGRATION-FROM-DESKREVIEW.md](MIGRATION-FROM-DESKREVIEW.md), [OPERATIONS.md](OPERATIONS.md), [PRODUCT-WORKFLOWS.md](PRODUCT-WORKFLOWS.md), [TEAM-AND-QUALITY.md](TEAM-AND-QUALITY.md).
