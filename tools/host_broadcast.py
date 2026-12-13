#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЧАСТЬ 1 (хост) — host_broadcast.py

Раз в 30 секунд публикует текущий адрес сервера в общий канал ntfy.sh.
Скрипт №2 (friend_update.py) у друзей сам читает этот канал и обновляет
servers.dat в их лаунчерах. Друзьям ничего вводить не нужно.

Запуск:
    python host_broadcast.py --address 127.0.0.1:3218
    python host_broadcast.py --address-file address.txt
    python host_broadcast.py --address 127.0.0.1:3218 --once

Зависимости: только стандартная библиотека Python 3.8+.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

# ----------------------------------------------------------------------------
# ОБЩИЕ НАСТРОЙКИ (должны совпадать во второй части!)
# ----------------------------------------------------------------------------
NTFY_BASE = "https://ntfy.sh"
TOPIC = "aero3218-k7m2q9"
SERVER_NAME = "Aironaftik 3218"
INTERVAL = 30

ADDR_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._\-]{0,80})(?::\d{1,5})?$")


def log(msg):
    print(time.strftime("[%d.%m.%Y %H:%M:%S] ") + msg, flush=True)


def read_address(args):
    """Адрес берём из --address, иначе из файла (перечитываем каждый раз)."""
    if args.address_file:
        try:
            with open(args.address_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        return line
        except FileNotFoundError:
            log("Нет файла %s" % args.address_file)
        except OSError as e:
            log("Ошибка чтения %s: %s" % (args.address_file, e))
    return (args.address or "").strip()


def publish(addr):
    """Публикуем адрес в канал. Возвращаем True при успехе."""
    req = urllib.request.Request(
        NTFY_BASE + "/" + TOPIC,
        data=addr.encode("utf-8"),
        method="POST",
        headers={
            "Title": SERVER_NAME,
            "Priority": "default",
            "Tags": "magnet,video_game",
            "Cache": "yes",
            # защита от кэширования прокси
            "Content-Type": "text/plain; charset=utf-8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            r.read()
        return True
    except urllib.error.HTTPError as e:
        log("HTTP %s: %s" % (e.code, e.read()[:200]))
    except Exception as e:
        log("Не удалось отправить: %s" % e)
    return False


def main():
    ap = argparse.ArgumentParser(description="Публикация адреса сервера в ntfy")
    ap.add_argument("--address", help="адрес host:port, например 127.0.0.1:3218")
    ap.add_argument("--address-file", help="файл, из которого читать адрес")
    ap.add_argument("--interval", type=int, default=INTERVAL,
                    help="период публикации в секундах (по умолчанию 30)")
    ap.add_argument("--once", action="store_true", help="отправить один раз и выйти")
    args = ap.parse_args()

    if not args.address and not args.address_file:
        ap.error("нужен --address или --address-file")

    if args.address and not ADDR_RE.match(args.address.strip()):
        ap.error("адрес выглядит странно: %r" % args.address)

    log("Канал ntfy: %s/%s" % (NTFY_BASE, TOPIC))
    log("Имя в списке серверов у друзей: %s" % SERVER_NAME)

    last_ok = None
    while True:
        addr = read_address(args)
        if addr:
            if not ADDR_RE.match(addr):
                log("Пропускаю некорректный адрес: %r" % addr)
            else:
                ok = publish(addr)
                if ok:
                    last_ok = addr
                    log("Отправлено: %s" % addr)
                else:
                    log("Повторю через %d с (последний удачный: %s)" % (args.interval, last_ok or "-"))
        else:
            log("Адрес пока не задан — ждём %d с" % args.interval)

        if args.once:
            return 0 if last_ok else 1
        time.sleep(max(5, args.interval))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        log("Остановлено.")
