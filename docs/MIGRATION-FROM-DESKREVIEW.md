# Перенос функционала из DeskReview

> **Правило:** репозиторий `3d_viewer` (DeskReview) **только читаем**. Copy-paste в `nord_review` с рефакторингом. DeskReview **не правим**.

---

## In scope v1 — переносим

| Область | Источник в DeskReview | Целевой модуль NordReview | Примечания |
|---------|----------------------|---------------------------|------------|
| PDF просмотр | `PdfViewer.vue` | `packages/pdf-viewer/` | Mobile-first; **без** markup save |
| **Рисование (сессия)** | Идеи overlay из `PdfViewer.vue` | `packages/draw-overlay/` | **Новый лёгкий код**; не копировать `pdfMarkup.ts` целиком |
| Редактор скриншота | `ScreenshotEditorModal.vue` | `packages/screenshot/` | Упростить для touch |
| Галерея отчёта | `ReportScreenshotsModal.vue` | `packages/screenshot/` | |
| Анимация в корзину | `ScreenshotFlyToBasket.vue` | `packages/screenshot/` | Опционально MVP+1 |
| Экспорт PDF-отчёта | `App.vue` (`onExportReport`, jspdf) | `packages/report/` | Без 3D-измерений |
| Яндекс.Диск (дерево) | `YandexDiskTree.vue` | `packages/yadisk-ui/` | Только admin |
| API Диска | `server/yadisk_routes.py` | `apps/api/` | Subset |
| Логирование | `logger.ts` | `packages/shared/` | |
| QR landing | `App.vue` production-mode | `apps/web/routes/p/[token].vue` | |

---

## Отложено (v1.x+) — не переносим сейчас

| Область | Источник | Когда |
|---------|----------|-------|
| Модель сохраняемых замечаний | `pdfMarkup.ts` | v1.2+ если нужен save |
| Статусы замечаний | `remarkStatus.ts` | v1.2+ |
| Sidecar JSON / IndexedDB markup | `pdfMarkup.ts`, `pdfPaths.ts` | v1.2+ |
| Export PDF с flatten | pdf-lib в DeskReview | v1.2+ |

---

## Out of scope — не переносим

| Компонент | Путь |
|-----------|------|
| 3D viewer | `Viewer3D.vue`, Three.js |
| STEP / OCCT | `stepLoader.ts`, `server/step_to_glb.py` |
| Чат, Yjs, collab | `server/collab_*`, `CollaborativeEditor.vue` |
| 3D замечания | `model3dRemarks.ts` |

---

## Стратегия extract

```
1. Новый repo nord_review.
2. v1: draw-overlay с нуля (проще pdfMarkup.ts).
3. Screenshot/report — copy + strip 3D/chat deps.
4. pdfMarkup.ts — только когда появится требование «сохранять замечания».
```

---

## Зависимости npm v1

| Пакет | v1 |
|-------|-----|
| vue, vite, typescript | ✓ |
| pdfjs-dist | ✓ |
| jspdf | ✓ |
| qrcode | admin |
| pdf-lib | **нет** (v1.2+) |

---

## Чеклист перед копированием

- [ ] Файл не тянет Viewer3D, App.vue, collab
- [ ] Нет sidecar / remarkStatus в v1 bundle
- [ ] DeskReview `git status` чистый после сессии
