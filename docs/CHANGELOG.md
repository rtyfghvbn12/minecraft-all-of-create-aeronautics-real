# История изменений сборки

## v1.1 — 12.12.2026

**Исправлено**
- Убран `Create: Geo-Resonance` (`creategeoresonance` 1.2.0) — крашил клиент
  при старте: `Cannot access enchantment information before it has been loaded!`
  (мод перестраивал креативные вкладки до загрузки данных Apothic Enchanting).
  Удалён и с клиента, и с сервера.
- Мир пересоздан с тем же сидом, что и старый, поэтому структуры и биомы
  стоят на прежних местах (сам мир при этом чистый, без старых построек).

**Изменено**
- Документация переведена с Prism Launcher на **Legacy Launcher**
  (папка `%APPDATA%\.tlauncher\legacy\<профиль>\game`).
- Добавлены скрипты автообновления адреса сервера:
  `tools/host_broadcast.py` (хост) и `tools/friend_update.py` + `.bat`/`.sh` (друзья).

## v1.0 — 11.12.2026

Первая публичная сборка сервера `3218` на базе **CREATE: Full Assembly 1.0.3**.

**Добавлено**
- Контент CREATE: Full Assembly: 311 модов, все квесты FTB Quests, KubeJS-скрипты.
- Клиентские моды сборки (FancyMenu, Sodium/Iris, Xaero, шейдерпаки).
- Обновления: Apotheosis 8.9.0, Apothic Attributes 2.11.0, Apothic Enchanting 1.6.4,
  Apothic Spawners 1.4.0, Placebo 9.9.4, Drive-By-Sable r2.1.0.
- `create_tweaked_controllers 1.2.7` (без него падал клиентский `fullassembly_client_compat`).
- `gadgets-and-gizmos-bundled 2.1.3` (нужен для `create_flight_control`).

**Исправлено**
- JEI обновлён до `19.76.1.484` + `mezz_config 0.7.1` (без него JEI не запускался).
- `create_flight_control` обновлён `0.8.3 → 0.8.5` (в 0.8.3 был сломан миксин).
- Убран дубликат `drivebysable-r2.0.4` (осталась рабочая r2.1.0).

**Удалено (несовместимо с выделенным сервером)**
- `sable_sa_compat 1.0.4` — ссылался на старый пакет `net.mcreator.createstuffadditions`.
- `tracks_in_bogs 1.1.0` — регистрирует сетевой канал только на клиенте, из-за чего
  сервер отказывал в подключении.
- `createxaerosworldmaptraintracker 1.0.2` — та же проблема с сетевым каналом.
- `journeymap` — убран с клиента, потому что дублировал мини-карту Xaero
  (на сервере остался для веб-карты). В клиенте остались Xaero Minimap + World Map.

**Параметры**
- NeoForge `21.1.268`, Minecraft `1.21.1`, Java 21.
- Память клиента в `instance.cfg`: `MaxMemAlloc=12288` (12 ГБ).
- Порт сервера `3218`, RCON `3219`.

## Шаблон для будущих записей

```
## vX.Y — ДД.ММ.ГГГГ
Добавлено: ...
Обновлено: ...
Удалено: ...
Примечания: ...
```
