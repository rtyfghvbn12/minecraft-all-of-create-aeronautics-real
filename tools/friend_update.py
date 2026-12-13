#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЧАСТЬ 2 (друг) — friend_update.py

Раз в 30 секунд спрашивает у общего канала ntfy.sh текущий адрес сервера
и, если он изменился, сам правит servers.dat в лаунчерах:
  * Prism Launcher / MultiMC / PolyMC (instances/*/minecraft и instances/*/.minecraft)
  * Legacy Launcher (папка профиля legacy/*/game)
  * ванильный .minecraft

Работает на Windows 10/11, macOS и Linux. Нужен только Python 3.8+.

Запуск:
    python friend_update.py                # работает в фоне, обновляет сам
    python friend_update.py --once         # один раз проверить и обновить
    python friend_update.py --dry-run      # только показать, что изменится
    python friend_update.py --path C:\\...\\servers.dat
    python friend_update.py --list         # показать сервера в файлах

Ничего вводить не нужно, аккаунт не нужен.
"""

import argparse
import glob
import json
import os
import re
import shutil
import struct
import sys
import time
import urllib.error
import urllib.request

# ----------------------------------------------------------------------------
# ОБЩИЕ НАСТРОЙКИ (должны совпадать с первой частью!)
# ----------------------------------------------------------------------------
NTFY_BASE = "https://ntfy.sh"
TOPIC = "aero3218-k7m2q9"
SERVER_NAME = "Aironaftik 3218"
INTERVAL = 30
POLL_SINCE = "12h"          # ntfy хранит сообщения 12 часов

ADDR_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._\-]{0,80})(?::\d{1,5})?$")

# ----------------------------------------------------------------------------
# Минимальный NBT (формат servers.dat)
# ----------------------------------------------------------------------------
TAG_END, TAG_BYTE, TAG_SHORT, TAG_INT, TAG_LONG = 0, 1, 2, 3, 4
TAG_FLOAT, TAG_DOUBLE, TAG_BYTE_ARRAY, TAG_STRING = 5, 6, 7, 8
TAG_LIST, TAG_COMPOUND, TAG_INT_ARRAY, TAG_LONG_ARRAY = 9, 10, 11, 12


class NBTError(Exception):
    pass


def _rd(buf, pos, fmt):
    size = struct.calcsize(fmt)
    if pos + size > len(buf):
        raise NBTError("неожиданный конец файла")
    return struct.unpack_from(fmt, buf, pos)[0], pos + size


def _rd_str(buf, pos):
    n, pos = _rd(buf, pos, ">H")
    if pos + n > len(buf):
        raise NBTError("обрезанная строка")
    return buf[pos:pos + n].decode("utf-8", "surrogateescape"), pos + n


def _wr_str(s):
    b = s.encode("utf-8", "surrogateescape")
    return struct.pack(">H", len(b)) + b


def _read_payload(buf, pos, tid):
    if tid == TAG_BYTE:
        v, pos = _rd(buf, pos, ">b")
        return v, pos
    if tid == TAG_SHORT:
        v, pos = _rd(buf, pos, ">h")
        return v, pos
    if tid == TAG_INT:
        v, pos = _rd(buf, pos, ">i")
        return v, pos
    if tid == TAG_LONG:
        v, pos = _rd(buf, pos, ">q")
        return v, pos
    if tid == TAG_FLOAT:
        v, pos = _rd(buf, pos, ">f")
        return v, pos
    if tid == TAG_DOUBLE:
        v, pos = _rd(buf, pos, ">d")
        return v, pos
    if tid == TAG_BYTE_ARRAY:
        n, pos = _rd(buf, pos, ">i")
        if n < 0 or pos + n > len(buf):
            raise NBTError("плохой ByteArray")
        return bytes(buf[pos:pos + n]), pos + n
    if tid == TAG_STRING:
        return _rd_str(buf, pos)
    if tid == TAG_LIST:
        et, pos = _rd(buf, pos, ">B")
        n, pos = _rd(buf, pos, ">i")
        if n < 0:
            n = 0
        items = []
        for _ in range(n):
            v, pos = _read_payload(buf, pos, et)
            items.append(v)
        return (et, items), pos
    if tid == TAG_COMPOUND:
        items = []
        while True:
            t, pos = _rd(buf, pos, ">B")
            if t == TAG_END:
                break
            name, pos = _rd_str(buf, pos)
            v, pos = _read_payload(buf, pos, t)
            items.append((name, t, v))
        return items, pos
    if tid == TAG_INT_ARRAY:
        n, pos = _rd(buf, pos, ">i")
        out = []
        for _ in range(max(0, n)):
            v, pos = _rd(buf, pos, ">i")
            out.append(v)
        return out, pos
    if tid == TAG_LONG_ARRAY:
        n, pos = _rd(buf, pos, ">i")
        out = []
        for _ in range(max(0, n)):
            v, pos = _rd(buf, pos, ">q")
            out.append(v)
        return out, pos
    raise NBTError("неизвестный тип тега %d" % tid)


def _write_payload(tid, v):
    if tid == TAG_BYTE:
        return struct.pack(">b", v)
    if tid == TAG_SHORT:
        return struct.pack(">h", v)
    if tid == TAG_INT:
        return struct.pack(">i", v)
    if tid == TAG_LONG:
        return struct.pack(">q", v)
    if tid == TAG_FLOAT:
        return struct.pack(">f", v)
    if tid == TAG_DOUBLE:
        return struct.pack(">d", v)
    if tid == TAG_BYTE_ARRAY:
        return struct.pack(">i", len(v)) + v
    if tid == TAG_STRING:
        return _wr_str(v)
    if tid == TAG_LIST:
        et, items = v
        out = struct.pack(">Bi", et, len(items))
        for it in items:
            out += _write_payload(et, it)
        return out
    if tid == TAG_COMPOUND:
        out = b""
        for name, t, val in v:
            out += struct.pack(">B", t) + _wr_str(name) + _write_payload(t, val)
        return out + struct.pack(">B", TAG_END)
    if tid == TAG_INT_ARRAY:
        return struct.pack(">i", len(v)) + b"".join(struct.pack(">i", x) for x in v)
    if tid == TAG_LONG_ARRAY:
        return struct.pack(">i", len(v)) + b"".join(struct.pack(">q", x) for x in v)
    raise NBTError("неизвестный тип тега %d" % tid)


class NBT:
    """Корневой TAG_Compound с сохранением порядка и всех лишних полей."""

    def __init__(self, root=None):
        self.root = root if root is not None else []   # [(name, type, value), ...]

    @classmethod
    def loads(cls, data):
        if not data:
            raise NBTError("пустой файл")
        t, pos = _rd(data, 0, ">B")
        if t != TAG_COMPOUND:
            raise NBTError("корень не Compound (тип %d)" % t)
        name, pos = _rd_str(data, pos)
        body, pos = _read_payload(data, pos, TAG_COMPOUND)
        obj = cls(body)
        obj.root_name = name
        return obj

    def dumps(self):
        return (struct.pack(">B", TAG_COMPOUND)
                + _wr_str(getattr(self, "root_name", ""))
                + _write_payload(TAG_COMPOUND, self.root))

    # --- helpers ------------------------------------------------------------
    def get(self, key, default=None, node=None):
        for name, t, v in (node if node is not None else self.root):
            if name == key:
                return v
        return default

    def get_entry(self, key, node=None):
        for i, (name, t, v) in enumerate(node if node is not None else self.root):
            if name == key:
                return i, t, v
        return None

    @staticmethod
    def set_entry(comp, key, tid, value):
        for i, (name, t, v) in enumerate(comp):
            if name == key:
                comp[i] = (name, tid, value)
                return
        comp.append((key, tid, value))


# ----------------------------------------------------------------------------
# Поиск servers.dat
# ----------------------------------------------------------------------------
def _exists(p):
    try:
        return os.path.isfile(p)
    except OSError:
        return False


RELEVANT_WORDS = ("aero", "createfullassembly", "assembly", "aeronaut")


def relevant(paths, include_all=False):
    """По умолчанию трогаем только сборку Aironaftik (+ ванильный .minecraft),
    чтобы не лезть в чужие инстансы. --all снимает это ограничение."""
    if include_all:
        return paths
    keep = []
    for p in paths:
        low = p.lower()
        if any(w in low for w in RELEVANT_WORDS):
            keep.append(p)
        elif low.endswith(os.path.join(".minecraft", "servers.dat")):
            keep.append(p)
        elif low.endswith(os.path.join("minecraft", "servers.dat")) and "instances" not in low:
            keep.append(p)
    return keep


def candidate_paths():
    """Все вероятные servers.dat: ванильный, Legacy Launcher, Prism/MultiMC."""
    home = os.path.expanduser("~")
    appdata = os.environ.get("APPDATA") or os.path.join(home, "AppData", "Roaming")
    localapp = os.environ.get("LOCALAPPDATA") or os.path.join(home, "AppData", "Local")
    out = []

    def add(p):
        p = os.path.normpath(p)
        if p not in out and _exists(p):
            out.append(p)

    # 1) ванильный лаунчер
    add(os.path.join(appdata, ".minecraft", "servers.dat"))
    add(os.path.join(home, ".minecraft", "servers.dat"))
    add(os.path.join(home, "Library", "Application Support", "minecraft", "servers.dat"))

    # 2) Legacy Launcher (папка профилей `.tlauncher\legacy` — его собственная)
    for base in (os.path.join(appdata, ".tlauncher", "legacy"),
                 os.path.join(home, ".tlauncher", "legacy"),
                 os.path.join(localapp, ".tlauncher", "legacy")):
        if os.path.isdir(base):
            add(os.path.join(base, "game", "servers.dat"))
            for d in glob.glob(os.path.join(base, "*")):
                add(os.path.join(d, "game", "servers.dat"))

    # 3) Prism / MultiMC / PolyMC / ATLauncher-подобные
    prism_dirs = []
    if os.name == "nt":
        prism_dirs += [os.path.join(appdata, "PrismLauncher"),
                       os.path.join(appdata, "MultiMC"),
                       os.path.join(appdata, "PolyMC"),
                       os.path.join(localapp, "Programs", "PrismLauncher")]
    elif sys.platform == "darwin":
        prism_dirs += [os.path.join(home, "Library", "Application Support", "PrismLauncher"),
                       os.path.join(home, "Library", "Application Support", "MultiMC")]
    else:
        prism_dirs += [os.path.join(home, ".local", "share", "PrismLauncher"),
                       os.path.join(home, ".local", "share", "multimc"),
                       os.path.join(home, ".var", "app", "org.prismlauncher.PrismLauncher",
                                    "data", "PrismLauncher")]
    for base in prism_dirs:
        for pattern in ("instances/*/minecraft/servers.dat",
                        "instances/*/.minecraft/servers.dat"):
            for p in glob.glob(os.path.join(base, *pattern.split("/"))):
                add(p)

    # 4) прочие известные сборки (GDLauncher, CurseForge, ATLauncher)
    for root in (os.path.join(appdata, "gdlauncher_next", "instances"),
                 os.path.join(appdata, "com.modrinth.theseus", "profiles"),
                 os.path.join(home, "curseforge", "minecraft", "Instances"),
                 os.path.join(home, "Documents", "curseforge", "minecraft", "Instances")):
        if os.path.isdir(root):
            for d in glob.glob(os.path.join(root, "*")):
                add(os.path.join(d, "minecraft", "servers.dat"))
                add(os.path.join(d, "servers.dat"))

    return out


# ----------------------------------------------------------------------------
# Правка servers.dat
# ----------------------------------------------------------------------------
def _norm_addr(a):
    a = a.strip()
    if "://" in a:
        a = a.split("://", 1)[1]
    a = a.rstrip("/")
    return a


def show_servers(path):
    try:
        nbt = NBT.loads(open(path, "rb").read())
    except Exception as e:
        print("  ! не читается: %s" % e)
        return
    lst = nbt.get("servers")
    if not isinstance(lst, tuple) or lst[0] != TAG_COMPOUND:
        print("  (нет списка серверов)")
        return
    for item in lst[1]:
        name = nbt.get("name", "", node=item)
        ip = nbt.get("ip", "", node=item)
        print("  - %-28s %s" % (name, ip))


def update_file(path, addr, dry=False):
    """Обновляет/добавляет запись. Возвращает 'updated'|'added'|'same'."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        print("  ! %s: %s" % (path, e))
        return None

    try:
        nbt = NBT.loads(data)
    except Exception as e:
        print("  ! %s: файл повреждён (%s)" % (path, e))
        if len(data) > 4096:
            print("    файл большой — не трогаю, сделай бэкап и запусти снова")
            return None
        try:
            shutil.copy2(path, path + ".broken")
        except OSError:
            pass
        nbt = NBT([])
        print("    пересоздаю с нуля (старый сохранён как .broken)")

    entry = nbt.get_entry("servers")
    if entry is None:
        nbt.root.append(("servers", TAG_LIST, (TAG_COMPOUND, [])))
        entry = nbt.get_entry("servers")
    idx, t, lst = entry
    if t != TAG_LIST or not isinstance(lst, tuple) or lst[0] != TAG_COMPOUND:
        nbt.root[idx] = ("servers", TAG_LIST, (TAG_COMPOUND, []))
        idx, t, lst = nbt.get_entry("servers")

    et, items = lst
    found = None
    for i, comp in enumerate(items):
        if nbt.get("name", "", node=comp) == SERVER_NAME:
            found = i
            break

    if found is not None:
        comp = items[found]
        cur = _norm_addr(nbt.get("ip", "", node=comp))
        if cur == addr:
            return "same"
        NBT.set_entry(comp, "ip", TAG_STRING, addr)
        action = "updated"
    else:
        comp = []
        NBT.set_entry(comp, "name", TAG_STRING, SERVER_NAME)
        NBT.set_entry(comp, "ip", TAG_STRING, addr)
        NBT.set_entry(comp, "acceptTextures", TAG_BYTE, 1)
        NBT.set_entry(comp, "hideAddress", TAG_BYTE, 0)
        items.append(comp)
        action = "added"

    if dry:
        return action

    # бэкап + атомарная запись
    try:
        shutil.copy2(path, path + ".bak")
    except OSError:
        pass
    tmp = path + ".new"
    with open(tmp, "wb") as f:
        f.write(nbt.dumps())
    os.replace(tmp, path)
    return action


# ----------------------------------------------------------------------------
# ntfy
# ----------------------------------------------------------------------------
def fetch_address():
    url = "%s/%s/json?poll=1&since=%s" % (NTFY_BASE, TOPIC, POLL_SINCE)
    req = urllib.request.Request(url, headers={"User-Agent": "friend_update/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode("utf-8", "replace")
    except Exception as e:
        return None, "нет связи с ntfy: %s" % e

    best = None
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if obj.get("event") != "message":
            continue
        addr = _norm_addr(str(obj.get("message", "")))
        if ADDR_RE.match(addr):
            ts = obj.get("time", 0)
            if best is None or ts >= best[0]:
                best = (ts, addr)
    if best is None:
        return None, "в канале пока нет адреса"
    return best[1], None


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Автообновление адреса сервера в servers.dat")
    ap.add_argument("--once", action="store_true", help="проверить один раз и выйти")
    ap.add_argument("--dry-run", action="store_true", help="ничего не записывать")
    ap.add_argument("--path", action="append", default=[], help="свой путь к servers.dat")
    ap.add_argument("--all", action="store_true",
                    help="обновлять все найденные servers.dat, а не только сборку Aironaftik")
    ap.add_argument("--list", action="store_true", help="показать сервера и выйти")
    ap.add_argument("--interval", type=int, default=INTERVAL)
    args = ap.parse_args()

    if args.list:
        paths = args.path or candidate_paths()
        if not paths:
            print("servers.dat не найдены.")
            return 0
        for p in paths:
            print(p)
            show_servers(p)
        return 0

    paths = args.path or relevant(candidate_paths(), args.all)
    if not paths:
        print("Не нашёл ни одного servers.dat.")
        print("Укажи путь вручную: python friend_update.py --path \"C:\\...\\servers.dat\"")
        return 2

    print("Файлы для обновления:")
    for p in paths:
        print("  * " + p)
    print("Канал: %s/%s | запись: %s" % (NTFY_BASE, TOPIC, SERVER_NAME))
    print("-" * 60)

    last_applied = None
    while True:
        addr, err = fetch_address()
        if err:
            print(time.strftime("[%H:%M:%S] ") + err)
        elif addr != last_applied:
            print(time.strftime("[%H:%M:%S] ") + "Новый адрес: " + addr)
            for p in paths:
                action = update_file(p, addr, dry=args.dry_run)
                if action == "same":
                    print("  = %s (уже так)" % p)
                elif action:
                    print("  %s %s" % ("~" if action == "updated" else "+", p))
            if not args.dry_run:
                last_applied = addr
        else:
            print(time.strftime("[%H:%M:%S] ") + "Адрес без изменений: " + addr)

        if args.once:
            return 0 if addr else 1
        time.sleep(max(5, args.interval))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nОстановлено.")
