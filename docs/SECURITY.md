# Безопасность NordReview

Документ фиксирует **известные слабые места DeskReview** и **обязательные меры** в NordReview с первого этапа. NordReview обрабатывает **конфиденциальные чертежи** NordFox / заказчиков — модель угроз выше, чем у локального демо.

---

## 1. Модель угроз

| Актор | Цель |
|-------|------|
| Аноним из интернета | Перебор токенов `/p/{token}`, скачивание PDF, DoS |
| Сотрудник цеха (легитимный) | Просмотр только своих объектов; утечка через скриншот — организационная мера |
| Скомпрометированный OAuth Диска | Чтение/удаление всего диска организации |
| XSS через текст рисования | Кража session cookie, подмена UI |
| Инсайдер (утёкший `.env`) | Полный доступ к API Диска и БД токенов |

---

## 2. Слабые места DeskReview → решения NordReview

### 2.1 OAuth Яндекс.Диск

**DeskReview сегодня:** `server/yadisk_routes.py` — токены в `_tokens: dict` в памяти процесса; cookie `yadisk_oauth_sid`; при рестарте сессии слетают.

| Риск | Мера NordReview |
|------|-----------------|
| Потеря сессий | Redis/PostgreSQL + encrypted refresh token |
| Утечка access token в логах | Запрет логировать `Authorization`, `href` с token |
| OAuth только для admin | **QR-лендинг не требует OAuth** — только server-side service token или pre-signed URL |
| CSRF на callback | `state` + PKCE; whitelist redirect URI |

### 2.2 CORS и cookies

**DeskReview:** `allow_origins` localhost + env; `allow_credentials=True`.

| Риск | Мера |
|------|------|
| Wildcard CORS в prod | Явный список `NORDREVIEW_CORS_ORIGINS`; без `*` с credentials |
| Cookie без флагов | `HttpOnly`, `Secure`, `SameSite=Lax` (или Strict для admin) |
| Subdomain takeover | Фиксированный prod-домен в конфиге |

### 2.3 PDF proxy / download

**Риск:** endpoint «скачать PDF по path» → **SSRF** на внутренние URL, `file://`, metadata cloud.

**Меры:**

- Allowlist хостов: только `cloud-api.yandex.net`, `downloader.disk.yandex.ru` (актуальные из API Диска).
- Path только из **записи БД** по `nav_token`, не из query пользователя.
- Лимит размера ответа (например 50 MB для PDF).
- Content-Type validation (`application/pdf`).
- Rate limit per IP и per token.

### 2.4 Навигационные токены QR (`/p/{token}`)

**DeskReview:** не реализовано; в architecture — opaque token.

| Риск | Мера |
|------|------|
| Перебор коротких токенов | **≥ 128 bit** entropy (22+ символа base62); throttle 429 |
| Вечный URL при увольнении | TTL опционально; revoke в admin; audit log |
| Утечка PDF URL в HTML | PDF через **same-origin proxy** `/api/doc/{token}/pdf`, не прямой `disk.yandex.ru` в `<iframe src>` |
| Referrer leak | `Referrer-Policy: strict-origin-when-cross-origin` |

### 2.5 Текст на overlay рисования

| Риск | Мера |
|------|------|
| XSS через `text` на canvas/SVG | Escape; CSP; max length текста (например 500 символов) |
| Huge shape array DoS | Лимит shapes на страницу (например 200) |

### 2.6 Скриншоты (dataUrl)

| Риск | Мера |
|------|------|
| localStorage переполнение | IndexedDB с квотой; сжатие JPEG quality 0.85 |
| Утечка в отчёт PDF | Метаданные без EXIF GPS; watermark «NordFox internal» опционально |
| Отправка «в чат» | **Out of scope v1** — не портировать chat upload без virus scan |

### 2.7 Секреты и конфигурация

**DeskReview:** `collab_auth.warn_if_default_auth_secret()` — паттерн хороший.

| Обязательно | |
|-------------|--|
| `.env` не в git | `.env.example` без значений |
| `JWT_SECRET`, `YANDEX_CLIENT_SECRET`, `TOKEN_ENCRYPTION_KEY` | min 32 bytes random |
| Fail fast при дефолтных секретах в prod | `ENV=production` → exit if weak |
| GitHub | **Private repo**; Secrets только в Actions для deploy |

### 2.8 Аутентификация admin / инженера

**DeskReview collab:** JWT + SQLite users — **не копировать целиком**.

**NordReview v1:**

- Admin UI за **отдельным** login (email+password или SSO позже).
- Роли: `admin`, `engineer`, `viewer_field` (только QR без admin).
- Поле (QR) — **без логина** или опциональный PIN проекта (4–6 цифр) для закрытых объектов.

### 2.9 Transport и headers

```
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
X-Frame-Options: DENY  (или SAMEORIGIN для PDF viewer)
Content-Security-Policy: default-src 'self'; img-src 'self' blob: data:; ...
Permissions-Policy: camera=(), microphone=(), geolocation=()
```

### 2.10 Логирование и audit

- Логировать: `token_id` (hash), action, IP, user-agent — **не** содержимое PDF.
- Audit trail: кто создал/отозвал QR, кто экспортировал отчёт (admin).
- Retention 90 дней (настраиваемо).

### 2.11 Зависимости

- `npm audit` / `pip audit` в CI; Dependabot на private repo.
- Pin versions; lockfile committed.

### 2.12 Резервное копирование

- БД токенов + манифестов — daily backup (см. правило collab-data-backup в DeskReview как аналог).
- Яндекс.Диск — источник истины для файлов; БД — только маппинг.

### 2.13 In-app browsers и фишинг

| Риск | Мера |
|------|------|
| QR ведёт на фишинговый клон | Короткий домен NordFox; HSTS preload; обучение «проверяйте NordReview в адресной строке» |
| Telegram/WeChat WebView | Detect UA; block с инструкцией открыть системный браузер |
| Deep link hijack | Universal Links / App Links только когда будет native wrapper (v2) |

### 2.14 Конкурентная запись (v1.2+ save markup)

Отложено до появления server-side markup.

### 2.15 Supply chain

- Lockfile commit; `npm ci` в CI.
- Subresource Integrity для self-hosted pdf.worker.
- Docker base image pin by digest.

---

## 3. Checklist перед production (NordFox)

- [ ] Pen-test light: перебор token, SSRF на download, XSS в text overlay
- [ ] HTTPS только
- [ ] Секреты в vault / env server, не в frontend bundle
- [ ] NOTICE third-party licenses (PDF.js Apache, pdf-lib MIT)
- [ ] Политика: чертежи не в публичных GitHub Issues / скриншотах demo
- [ ] DPA с Яндексом для корпоративного Диска (организационно)
- [ ] Restore drill PostgreSQL выполнен на staging
- [ ] Device matrix iOS/Android пройден

---

## 4. Что сознательно откладываем

- E2E encryption sidecar (избыточно для v1).
- WAF / Cloudflare — рекомендуется перед публичным DNS, не блокер MVP на VPN.

См. также [DEVELOPMENT-PLAN.md](DEVELOPMENT-PLAN.md), [OPERATIONS.md](OPERATIONS.md).
