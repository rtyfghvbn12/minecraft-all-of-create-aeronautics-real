# -*- coding: utf-8 -*-
"""Сборка ZIP-инстанса для Prism/MultiMC.

Использование (Windows):
    python tools/build_pack.py --server <папка сервера> --client <game> --out pack.zip

По умолчанию подставляет пути этого ПК. ZIP содержит instance.cfg, mmc-pack.json,
README.txt, .minecraft/mods, .minecraft/config (сервер + клиентские файлы),
.minecraft/kubejs, defaultconfigs, configureddefaults, fancymenu_data, shaderpacks
и servers.dat с адресом сервера.
"""
import argparse
import os
import struct
import time
import zipfile

SERVER_IP = '46.188.109.48:3218'

INSTANCE_CFG = """InstanceType=OneSix
name=Create: Full Assembly — Aironaftik
iconKey=default
OverrideMemory=true
MaxMemAlloc=12288
MinMemAlloc=2048
OverrideJavaVersion=false
JoinServerOnLaunch=false
"""

MMC_PACK = """{
    "formatVersion": 1,
    "components": [
        {"uid": "net.minecraft", "version": "1.21.1", "important": true},
        {"uid": "net.neoforged", "version": "21.1.268", "important": true}
    ]
}
"""

README = """CREATE: FULL ASSEMBLY — AIRONAFTIK 3218
=======================================

Сервер:  %s

1. Установи Prism Launcher: https://prismlauncher.org/download/
2. Prism -> Add Instance -> Import -> выбери этот ZIP.
3. Edit -> Settings -> Memory: 12288 MB (12 GB), Java 21.
4. Play. Первый запуск 5-20 минут (скачиваются Minecraft и NeoForge).

Сервер уже добавлен в список. Если нет: Multiplayer -> Add Server -> %s
""" % (SERVER_IP, SERVER_IP)


def nbt_string(name, value):
    n, v = name.encode(), value.encode()
    return b'\x08' + struct.pack('>H', len(n)) + n + struct.pack('>H', len(v)) + v


def servers_dat():
    payload = (b'\x0a' + struct.pack('>H', 0)
               + nbt_string('name', 'Aironaftik 3218')
               + nbt_string('ip', SERVER_IP)
               + b'\x01' + struct.pack('>H', 11) + b'hideAddress\x00'
               + b'\x00')
    servers = b'\x09' + struct.pack('>H', 7) + b'servers' + b'\x0a' + struct.pack('>I', 1) + payload
    return b'\x0a' + struct.pack('>H', 0) + servers + b'\x00'


def build(server, client, out):
    entries = []

    def add_text(arc, text):
        entries.append((arc, ('__text__', text), False))

    def add_file(arc, path):
        entries.append((arc, path, path.lower().endswith(('.jar', '.zip', '.png', '.ogg', '.nbt'))))

    add_text('instance.cfg', INSTANCE_CFG)
    add_text('mmc-pack.json', MMC_PACK)
    add_text('README.txt', README)

    mods_dir = os.path.join(client, 'mods')
    for f in sorted(os.listdir(mods_dir)):
        if f.lower().endswith('.jar'):
            add_file('.minecraft/mods/' + f, os.path.join(mods_dir, f))

    # config: серверные файлы имеют приоритет, клиентские добавляются поверх
    seen = set()
    sconf = os.path.join(server, 'config')
    for root, dirs, files in os.walk(sconf):
        dirs[:] = [d for d in dirs if d != '.cache']
        rel = os.path.relpath(root, sconf)
        for f in files:
            r = os.path.normpath(os.path.join(rel, f)) if rel != '.' else f
            seen.add(r.lower())
            add_file('.minecraft/config/' + r.replace(os.sep, '/'), os.path.join(root, f))
    for root, dirs, files in os.walk(os.path.join(client, 'config')):
        dirs[:] = [d for d in dirs if d != '.cache']
        rel = os.path.relpath(root, os.path.join(client, 'config'))
        for f in files:
            r = os.path.normpath(os.path.join(rel, f)) if rel != '.' else f
            if r.lower() in seen or r.lower().endswith(('.bak', '.old', '.tmp')):
                continue
            add_file('.minecraft/config/' + r.replace(os.sep, '/'), os.path.join(root, f))

    for root, dirs, files in os.walk(os.path.join(server, 'kubejs')):
        dirs[:] = [d for d in dirs if d != '.cache']
        rel = os.path.relpath(root, server)
        for f in files:
            add_file('.minecraft/' + os.path.join(rel, f).replace(os.sep, '/'), os.path.join(root, f))

    for d in ('defaultconfigs', 'configureddefaults'):
        base = os.path.join(server, d)
        for root, dirs, files in os.walk(base):
            rel = os.path.relpath(root, server)
            for f in files:
                add_file('.minecraft/' + os.path.join(rel, f).replace(os.sep, '/'), os.path.join(root, f))

    for d in ('fancymenu_data', 'shaderpacks', 'resourcepacks'):
        base = os.path.join(client, d)
        if os.path.isdir(base):
            for root, dirs, files in os.walk(base):
                rel = os.path.relpath(root, client)
                for f in files:
                    add_file('.minecraft/' + os.path.join(rel, f).replace(os.sep, '/'), os.path.join(root, f))

    entries.append(('.minecraft/servers.dat', ('__bytes__', servers_dat()), True))

    with zipfile.ZipFile(out, 'w', allowZip64=True) as zf:
        for i, (arc, src, stored) in enumerate(entries, 1):
            if isinstance(src, tuple):
                data = src[1].encode('utf-8') if isinstance(src[1], str) else src[1]
                zf.writestr(zipfile.ZipInfo(arc, time.localtime()[:6]), data,
                            compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
            else:
                zf.write(src, arc, compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
            if i % 500 == 0:
                print('  %d/%d' % (i, len(entries)), flush=True)
    print('DONE', out, '%.2f GB' % (os.path.getsize(out) / 1024 ** 3))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--server', default=r'C:\Users\asov1\Desktop\minecraft\servers\aironaftik_3218')
    ap.add_argument('--client', default=r'C:\Users\asov1\AppData\Roaming\.tlauncher\legacy\aeroserver\game')
    ap.add_argument('--out', default=r'C:\Users\asov1\Desktop\minecraft\packs\CreateFullAssembly-Aironaftik.zip')
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    build(a.server, a.client, a.out)
