# NordFox — бренд и UI NordReview

NordReview — цифровой сервис **NORDFOX**. Визуальный язык — промышленный, инженерный ([nordfox.ru](https://nordfox.ru/)).

---

## Логотип

| Элемент | Спецификация |
|---------|--------------|
| **Знак** | **NR** — monogram в квадрате или скруглённом квадрате (radius 8–12 px @ 48 px) |
| **Шрифт знака** | Geometric sans: **Inter**, **DM Sans** или system-ui; weight **700–800** |
| **Подпись** | `NordReview` — weight 600; подзаголовок `NordFox` — weight 400 |
| **Favicon / PWA** | Только **NR**; минимум 32×32 |

---

## Цвета (рабочая палитра)

| Токен | HEX | Использование |
|-------|-----|---------------|
| `--nr-bg-app` | `#0f1419` | Фон приложения |
| `--nr-bg-surface` | `#1a2332` | Карточки |
| `--nr-text-primary` | `#eef2f7` | Текст |
| `--nr-text-muted` | `#8fa3bc` | Подписи |
| `--nr-accent` | `#2d6cdf` | CTA |
| `--nr-screenshot-badge` | `#e85d04` | Счётчик скриншот-отчёта |
| `--nr-draw-red` | `#e63946` | Рисование (default) |
| `--nr-draw-yellow` | `#f4d03f` | Рисование |
| `--nr-draw-white` | `#ffffff` | Рисование на тёмном PDF |

**PDF-канвас:** светлый фон вокруг листа; лист — белый.

---

## PDF viewer toolbar (mobile, v1)

Снизу, min **44 px**:

1. Масштаб / fit / миниатюры
2. **Рисование** — arrow, line, rect, text; undo; clear
3. **Скриншот** (главная фиксация для цеха)
4. Корзина отчёта (badge)

**Нет в v1:** «Сохранить замечания», список статусов, экспорт sidecar.

Под toolbar — hint: «Разметка не сохраняется. Используйте скриншот.»

---

## Tone of voice (RU)

- «Чертёж», «Нарисовать», «Скриншот», «Отправить отчёт»
- Не «Сохранить замечание» в v1

---

## Связь с DeskReview

| NordReview v1 | DeskReview |
|---------------|------------|
| Рисование в сессии + скрин | Сохраняемые замечания, `*.deskreview-markup.json` |

Сохраняемые замечания NordReview — **v1.2+** (`*.nordreview-markup.json`).
