# Minecraft — «All of Create / Aeronautics» — сервер `3218`

Приватный сервер и клиентская сборка.

| | |
|---|---|
| Лаунчер | **Legacy Launcher** |
| Minecraft | `1.21.1` |
| Загрузчик | NeoForge `21.1.268` |
| Java | 21 (Legacy Launcher качает сам) |
| Модов | 624 |
| Память | 8 ГБ heap (ОЗУ 16 ГБ) |
| Онлайн-режим | выключен (`online-mode=false`) — лицензия не нужна |
| Адрес сервера | выдаётся автоматически, запись в списке: **Aironaftik 3218** |
| Сейчас | `46.188.109.48:3218` — белый IP (WAN0), доступен из интернета |

## Скачать сборку

**https://github.com/rtyfghvbn12/minecraft-all-of-create-aeronautics-real/releases/latest**

Файл: `CreateFullAssembly-Aironaftik-v1.3.zip` (~1.3 ГБ). Внутри — все моды,
конфиги, квесты FTB Quests, KubeJS-скрипты и шейдерпаки.

## Установка (Legacy Launcher) — 5 шагов

1. Скачай **Legacy Launcher**: https://legacylauncher.ru/ — установи, запусти, введи
   любой ник (лицензия не нужна). Это именно **Legacy Launcher**; TLauncher —
   другой лаунчер, он не подходит.
2. В Legacy Launcher создай профиль (например `aeroserver`) и открой его папку игры:
   кнопка **«Папка»** в окне лаунчера (или **Настройки → Открыть папку игры**).
   Обычно это `%APPDATA%\.tlauncher\legacy\minecraft\game` — там лежат
   `mods`, `config`, `versions`.
3. Распакуй скачанный ZIP. Скопируй **содержимое папки `.minecraft`** в эту папку
   `game` — то есть `mods`, `config`, `kubejs`, `defaultconfigs`, `shaderpacks`,
   `servers.dat` и остальное. Файлы `instance.cfg` и `mmc-pack.json` из архива
   **не нужны** — они для Prism.
4. Установи NeoForge: скачай `neoforge-21.1.268-installer.jar`
   (с https://neoforged.net/ или из раздела Releases) и запусти.
   Выбери **Install client** и укажи ту же папку игры, которую открыл в шаге 2.
5. В Legacy Launcher выбери версию **NeoForge 1.21.1** (появится после установки),
   поставь память **8 ГБ** (8192 МБ) в настройках и нажми **Играть**.

Первый запуск долгий (5–20 минут) — мод-лоадер инициализирует 624 мода.

Подробно и с решением проблем: [docs/INSTALL.md](docs/INSTALL.md).

## Адрес сервера

Белый (публичный) IP сервера: **`46.188.109.48:3218`** — он же в записи
**Aironaftik 3218** в списке серверов. Порт 3218 проброшен на роутере ASUS
BRT-AC828 (WAN0, провайдер Teleport Telecom). Второй канал WAN1
(`87.249.25.182`, PPPoE) работает через NAT провайдера (роутер получает
серый `10.195.48.223`) и для подключения не используется.

Адрес также раздаётся автоматически: `host_broadcast` публикует его в канал,
а `friend_update` у друзей сам правит `servers.dat`:

- в игре в списке серверов должна быть запись **Aironaftik 3218**;
- если она не подключается — запусти `friend_update` из папки `tools`
  (Windows: `friend_update.bat`, macOS/Linux: `sh friend_update.sh`). Скрипт раз в
  30 секунд забирает свежий адрес и сам правит `servers.dat`. Python 3 обязателен.

## Что внутри

- 624 мода (Create, Create: Aeronautics, Sable, Apotheosis, Xaero и сотни аддонов);
- оптимизации клиента: ImmediatelyFast, EntityCulling, BadOptimizations,
  Dynamic FPS, Particle Core, RRLS, CreateBetterFPS, ModernFix 5.29.1;
- оптимизации сервера: Noisium, ServerCore, AI-Improvements, ModernFix 5.29.1
  (они же стоят на клиенте — иначе сервер не пустит);
- все квесты FTB Quests;
- KubeJS-скрипты и рецепты;
- конфиги клиента и сервера (FancyMenu, Sodium/Iris, Xaero и т.д.);
- шейдерпаки в папке `shaderpacks`.

Полный список модов: [mods-list.txt](mods-list.txt).

## История изменений

Все обновления и правки сборки — в [docs/CHANGELOG.md](docs/CHANGELOG.md).

## Важно

- Версии модов на клиенте и сервере должны совпадать: если сервер обновился —
  скачай новый релиз.
- Свои моды не добавляй: сервер проверяет совместимость и откажет в подключении.
- `Create: Geo-Resonance` убран из сборки: он крашил клиент на старте
  (`Cannot access enchantment information before it has been loaded`).
- `Create: The Air Wars` убран: из-за него не отрисовывались собранные объекты
  (sub-level'ы Create: Aeronautics / Sable). Это главный фикс версии **v1.2**.
- `FindMe 3.3.5` убран из набора и архива **v1.3**: он крашил клиент на
  NeoForge 21.1.268 (`Payload findme:position_request may not be sent to the
  server!`). Если обновляешься с v1.2 — удали `game\mods\findme-3.3.5-neoforge.jar`.
- В **v1.3** моды не удалялись — только добавлены и обновлены оптимизационные
  (клиент + сервер). Не добавлены: `MoreCulling` (все версии требуют
  `minecraft < 1.21.1`) и `Sodium 0.8.15` / `Sodium Extra 0.9.7` (нужен
  Veil ≥ 4.5.3); остались рабочие Sodium 0.8.13 / Sodium Extra 0.9.4.
- Шейдеры (Iris) пока отключены — они проверялись как причина проблем с
  рендером. Шейдерпаки лежат в архиве и включатся позже.
- Вопросы и баги — в Issues этого репозитория.
- **macOS** (Big Sur и новее): играть можно. Мак даёт OpenGL 4.1, поэтому
  Sable/Veil работают через программные обходные пути, а Sodium/Iris
  (им нужен 4.5) переносятся в `game\mods_off`. На iMac 2014 — 10–25 FPS
  при 2–4 чанках. Подробно: [docs/INSTALL.md](docs/INSTALL.md).
