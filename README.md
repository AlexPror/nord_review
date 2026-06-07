# NordReview

**NordReview** — мобильный и полевой инструмент **NordFox** для просмотра PDF-чертежей по QR, **рисования поверх листа** (без сохранения) и **скриншот-отчётов**. Файлы проекта — на **Яндекс.Диске**.

> Отдельный продукт от **DeskReview** (инженерная платформа PDF + 3D). Код переносится **выборочно** из репозитория [`3d_viewer`](https://github.com/AlexPror/3D_viewer). Репозиторий DeskReview **не модифицируется**.

## Возможности (MVP)

- Сканирование QR → landing `/p/{token}` → просмотр PDF на телефоне
- Pinch-zoom до 6400%, pan, миниатюры страниц
- Рисование поверх чертежа (in-memory), скриншот → PDF-отчёт
- Автоимпорт PDF с публичной папки Яндекс.Диска
- Admin: список токенов, генерация QR, **экспорт листа QR для цеха (PDF)**
- Логирование UI + API (страница `/log`)

## Быстрый старт (Windows)

```bat
copy .env.example .env
dev.bat
```

`dev.bat` поднимает API (**8000**) и Web (**5173**), создаёт demo PDF при необходимости.

| URL | Назначение |
|-----|------------|
| http://localhost:5173 | Главная |
| http://localhost:5173/p/demo | Демо-чертёж |
| http://localhost:5173/admin/qr | QR-коды, импорт с Диска, скачать PDF для цеха |
| http://localhost:5173/log | Панель логов |
| http://localhost:8000/api/health | Health API |

Остановка: `stop-dev.bat`

### Телефон в той же Wi‑Fi

В `.env` укажите IP ПК (не `localhost`):

```env
NORDREVIEW_PUBLIC_WEB_URL=http://192.168.0.101:5173
VITE_API_BASE_URL=
```

Перезапустите dev. QR должны вести на IP ПК, порт **5173**.

### Удалённый доступ (демо)

```bat
remote-tunnel.bat
```

Скопируйте HTTPS-URL туннеля в `NORDREVIEW_PUBLIC_WEB_URL`, добавьте его в `NORDREVIEW_CORS_ORIGINS`, перезапустите API и **пересоздайте/скачайте QR**.

## Структура monorepo

```
apps/
  api/          FastAPI, SQLite, Yandex Disk proxy, QR PDF export
  web/          Vue 3 + Vite PWA
packages/
  pdf-viewer/   Мобильный PDF viewer
  draw-overlay/ Рисование поверх листа
  report/       PDF-отчёты (jspdf)
  shared/       API client, типы, logger
docs/           План, безопасность, операции
brand/          Лого NR, CSS-токены
```

## Конфигурация

Скопируйте `.env.example` → `.env`. Основные переменные:

| Переменная | Описание |
|------------|----------|
| `NORDREVIEW_PUBLIC_WEB_URL` | Базовый URL в QR (`/p/{token}`) |
| `YANDEX_DISK_PUBLIC_URL` | Публичная папка на Диске |
| `YANDEX_DISK_PROJECT_PATH` | Путь к проекту внутри папки |
| `AUTO_IMPORT_DISK_ON_STARTUP` | Импорт PDF при старте API |
| `VITE_API_BASE_URL` | Пусто = `/api` через Vite proxy (для телефона) |

## Передача QR в цех

1. Admin → **Импорт с Диска**
2. **Скачать лист QR (PDF)** — таблица по модулям, P1–P4, подписи и пути на Диске
3. Распечатать A4 или отправить PDF начальнику / мастеру

API: `GET /api/admin/qr/catalog.pdf`

## Разработка

```bash
npm install
pip install -e "apps/api[dev]"
npm run typecheck
cd apps/api && python -m pytest
```

Docker (PostgreSQL + api + web):

```bash
docker compose up --build
```

## Документация

| Документ | Содержание |
|----------|------------|
| [docs/DEVELOPMENT-PLAN.md](docs/DEVELOPMENT-PLAN.md) | План v1.1, API, этапы |
| [docs/PRODUCT-WORKFLOWS.md](docs/PRODUCT-WORKFLOWS.md) | Цех, RACI, обучение |
| [docs/OPERATIONS.md](docs/OPERATIONS.md) | Prod, SLO, runbooks |
| [docs/SECURITY.md](docs/SECURITY.md) | Threat model |
| [docs/BRAND.md](docs/BRAND.md) | NordFox UI |
| [docs/MIGRATION-FROM-DESKREVIEW.md](docs/MIGRATION-FROM-DESKREVIEW.md) | Перенос из DeskReview |

## Статус

**Этап 3 (MVP)** — токены в SQLite, импорт с Диска, mobile PDF viewer, рисование, admin QR, экспорт PDF для цеха.

---

**NordFox** · фасадные системы · [nordfox.ru](https://nordfox.ru/)
