# Minecraft — «All of Create / Aeronautics» — сервер `3218`

Сборка и документация для приватного сервера под кодовым названием **3218**.
База: **CREATE: Full Assembly 1.0.3** + серверные моды, квесты FTB Quests и KubeJS.

| | |
|---|---|
| Адрес сервера | `46.188.109.48:3218` |
| Minecraft | `1.21.1` |
| Загрузчик | NeoForge `21.1.268` |
| Java | 21 |
| Модов в клиенте | 620 |
| Память клиента | 12 ГБ (уже прописано в сборке) |
| Онлайн-режим | выключен (`online-mode=false`), лицензия не нужна |

## Скачать сборку

Готовая сборка лежит в разделе **Releases** этого репозитория:

**https://github.com/rtyfghvbn12/minecraft-all-of-create-aeronautics-real/releases/latest** → `CreateFullAssembly-Aironaftik.zip` (~1.22 ГБ)

Внутри — импортируемый инстанс для Prism Launcher / MultiMC: все моды, конфиги,
квесты, KubeJS-скрипты и шейдерпаки. Ничего докладывать не нужно.

## Установка (кратко)

1. Установи [Prism Launcher](https://prismlauncher.org/download/) (нужна Java 21 — Prism предложит скачать).
2. Prism → **Add Instance → Import** → выбери ZIP → OK.
3. Проверь память: **Edit → Settings → Memory** — должно быть 12 ГБ (в архиве уже стоит).
4. **Play**. Первый запуск долгий (5–20 минут): скачиваются Minecraft 1.21.1 и NeoForge 21.1.268.
5. Сервер `Aironaftik 3218` уже добавлен в список. Если нет — **Multiplayer → Add Server** → `46.188.109.48:3218`.

Подробно, с решением проблем: [docs/INSTALL.md](docs/INSTALL.md).

## Что внутри

- 620 мод (Create, Create: Aeronautics, Sable, Quest и сотни аддонов);
- все квесты FTB Quests;
- KubeJS-скрипты и рецепты;
- конфиги сервера и клиента (FancyMenu, Sodium/Iris, Xaero и т.д.);
- шейдерпаки в папке `shaderpacks`.

Полный список модов: [mods-list.txt](mods-list.txt).

## История изменений

Все обновления и правки сборки — в [docs/CHANGELOG.md](docs/CHANGELOG.md).

## Важно

- Версии модов на клиенте и сервере должны совпадать. Если сервер обновился —
  скачай новый релиз, старую папку инстанса можно не удалять (Prism создаст новую).
- Моды `tracks_in_bogs`, `createxaerosworldmaptraintracker` и `sable_sa_compat`
  в сборку не входят: они ломали подключение к выделенному серверу.
- Вопросы и баги — в Issues этого репозитория или напрямую Aironaftik.
