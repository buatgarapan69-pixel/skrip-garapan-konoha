#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""USDT FARM (@usdtfarm_app_bot) — skrip umum 1 akun.
Mini App panen USDT (TRC20), gratis tanpa deposit.

CARA PAKAI (1 perintah, menu di dalam skrip):
  1. pip install telethon requests
  2. Isi API_ID & API_HASH di bawah (dari https://my.telegram.org, akun kamu sendiri)
  3. python3 usdtfarm_umum.py  ->  pilih menu di dalam skrip
  4. Saat pertama jalan, Telethon minta nomor HP + kode OTP Telegram kamu
     (login sekali saja, session tersimpan di file usdtfarm_umum.session).

YANG DILAKUKAN SKRIP (gratis, tanpa kirim dana):
  - /start bot + buka Mini App "farm" (initData Telegram kamu sendiri)
  - GET /me (cek saldo + withdrawable), GET /config (min WD, rate farm)
  - POST /daily (klaim harian), POST /harvest (panen), klaim tugas
    gabung channel @usdtfarmofficial (+0,01 USDT, sekali saja)
  - Klaim milestone referral yang sudah reached (kalau ada)

YANG TIDAK DILAKUKAN SKRIP:
  - TIDAK deposit / top-up / upgrade berbayar / beli paket apa pun.
  - TIDAK withdraw (WD butuh 5 USDT — lihat README; skrip ini TIDAK WD).
  - TIDAK menghubungkan wallet berisi dana.

PROXY (OPSIONAL, default DIRECT):
  - Skrip ini jalan DIRECT tanpa proxy. Kalau kamu punya proxy sendiri,
    isi environment variable USDTFARM_PROXY sebelum jalan, contoh:
        export USDTFARM_PROXY="http://user:pass@host:port"
    Jangan pernah menaruh password proxy di dalam file skrip ini.

PERINGATAN — BACA README DULU:
  - Payout BELUM TERBUKTI saat skrip ini ditulis (30 Nov 2026).
    Server pernah klaim 1 payout 0,3 USDT, tapi angka itu DI BAWAH min WD 5
    dan tx-nya tidak bisa diverifikasi (Tronscan 429) = ANOMALI, bukan bukti.
  - Min WD 5 USDT (TRC20, fee 1 USDT). Farm level 0 cuma 0,002 USDT/jam,
    storage 2 jam — WD 5 USDT butuh grind BERBULAN-BULAN tanpa upgrade.
  - Bonus sambutan 0,05 USDT + semua bonus referral/milestone TERKUNCI
    (cuma bisa dipakai buat upgrade, TIDAK bisa ditarik). Yang bisa ditarik
    cuma hasil panen + tugas gratis.
"""
import asyncio
import json
import os
import random
import sys
import urllib.parse
import uuid

import requests

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- ISI: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- ISI: string dari https://my.telegram.org/apps
SESSION_NAME = "usdtfarm_umum"  # file session Telethon (dibuat otomatis)
REF_CODE = ""         # <-- OPSIONAL: kode referral kamu sendiri, contoh "ref_123456789"
                      #     Kosong = /start tanpa referral. JANGAN isi kode orang
                      #     lain kalau kamu tidak mau memberi dia bonus referral.
# ==============================================================================

BOT_USERNAME = "usdtfarm_app_bot"
CHANNEL = "usdtfarmofficial"   # channel resmi, tugas gratis +0,01 USDT
BASE = "https://whitesunucu.tail401ea1.ts.net"

UA_POOL = [
    "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; Redmi Note 11) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Pixel 6a) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Mobile Safari/537.36",
]


def check_config():
    if not API_ID or not API_HASH:
        print("ISI DULU API_ID dan API_HASH di bagian KONFIG atas skrip ini.")
        print("Ambil dari https://my.telegram.org/apps (akun Telegram kamu sendiri).")
        sys.exit(1)


def proxies():
    """Proxy opsional via env USDTFARM_PROXY saja. Kosong = DIRECT."""
    p = os.environ.get("USDTFARM_PROXY", "").strip()
    if p:
        print("Proxy: AKTIF (dari env USDTFARM_PROXY).")
        return {"http": p, "https": p}
    print("Proxy: tidak dipakai, jalan DIRECT.")
    return None


def make_headers(ua, initdata, device_id):
    return {"User-Agent": ua, "Content-Type": "application/json",
            "Authorization": "tma " + initdata, "X-Lang": "id",
            "X-Device-Id": device_id}


def call(prox, headers, method, path, body=None):
    try:
        r = requests.request(method, BASE + "/api" + path, headers=headers,
                             json=body, proxies=prox, timeout=30)
        try:
            j = r.json()
        except Exception:
            j = {"_raw": r.text[:300]}
        return {"status": r.status_code, "body": j}
    except Exception as e:
        return {"error": repr(e)[:300]}


async def get_initdata():
    """Login Telethon, /start bot, buka Mini App 'farm', ambil tgWebAppData."""
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestAppWebViewRequest
    from telethon.tl.types import InputBotAppShortName, InputPeerUser

    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username)
        bot = await client.get_entity(BOT_USERNAME)
        start = "/start " + REF_CODE if REF_CODE else "/start"
        await client.send_message(bot, start)
        await asyncio.sleep(3)
        wv = await client(RequestAppWebViewRequest(
            peer=bot,
            app=InputBotAppShortName(
                bot_id=InputPeerUser(bot.id, bot.access_hash), short_name="farm"),
            platform="android", write_allowed=True,
            start_param=REF_CODE if REF_CODE else None))
        frag = urllib.parse.urlparse(wv.url).fragment
        data = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
        if not data:
            raise RuntimeError("tidak dapat tgWebAppData dari Mini App")
        return data, me.id
    finally:
        await client.disconnect()


async def join_channel():
    """Join @usdtfarmofficial (syarat tugas gratis id 1)."""
    from telethon import TelegramClient
    from telethon.tl.functions.channels import JoinChannelRequest

    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    try:
        ch = await client.get_entity(CHANNEL)
        await client(JoinChannelRequest(ch))
        print("Berhasil join @%s" % CHANNEL)
        return True
    except Exception as e:
        print("Join channel gagal (mungkin sudah join):", repr(e)[:200])
        return False
    finally:
        await client.disconnect()


def show_me(me):
    if me.get("status") != 200:
        print("GET /me gagal:", json.dumps(me, ensure_ascii=False)[:500])
        return
    b = me["body"]
    farm = b.get("farm") or {}
    wd = b.get("withdraw") or {}
    print("Saldo          :", b.get("balance"), "USDT")
    print("Bisa ditarik   :", b.get("withdrawable"), "USDT (yang ini saja yang bisa WD)")
    print("Terkunci       :", b.get("bonusLocked"), "USDT (bonus, cuma buat upgrade)")
    print("Total earned   :", b.get("totalEarned"), "| total WD:", b.get("totalWithdrawn"))
    print("Farm level     :", farm.get("level"), "| rate:", farm.get("rate"),
          "USDT/jam | stored:", farm.get("stored"), "| min panen:", farm.get("minHarvest"))
    print("Daily streak   :", (b.get("daily") or {}).get("streak"),
          "| bisa klaim:", (b.get("daily") or {}).get("canClaim"))
    print("Min WD         :", wd.get("min"), "USDT | fee:", wd.get("fee"),
          "USDT | umur akun min:", wd.get("minAccountAgeHours"), "jam")
    print("Referral teman :", (b.get("referral") or {}).get("friends"))


def menu():
    print()
    print("===== USDT FARM — 1 AKUN =====")
    print("[1] Cek saldo + status farm")
    print("[2] Klaim daily + panen (harvest) + tugas channel gratis")
    print("[3] Cek config (min WD, rate, daily reward)")
    print("[4] Klaim milestone referral yang sudah reached")
    print("[0] Keluar")
    return input("Pilih menu > ").strip()


async def main():
    check_config()
    ua = random.choice(UA_POOL)
    prox = proxies()
    print("Menghubungkan Telegram + membuka Mini App ...")
    try:
        initdata, tg_id = await get_initdata()
    except Exception as e:
        print("Gagal ambil initData:", repr(e)[:300])
        return
    device_id = str(uuid.uuid5(uuid.NAMESPACE_URL, "usdtfarm-%s" % tg_id))
    headers = make_headers(ua, initdata, device_id)

    while True:
        pilih = menu()
        if pilih == "0":
            print("Selesai.")
            return
        if pilih == "1":
            show_me(call(prox, headers, "GET", "/me"))
        elif pilih == "2":
            print("--- daily ---")
            print(json.dumps(call(prox, headers, "POST", "/daily", {}), ensure_ascii=False)[:500])
            print("--- harvest ---")
            print(json.dumps(call(prox, headers, "POST", "/harvest", {}), ensure_ascii=False)[:500])
            print("--- tugas ---")
            tasks = call(prox, headers, "GET", "/tasks")
            print(json.dumps(tasks, ensure_ascii=False)[:800])
            for t in (tasks.get("body") or []):
                if isinstance(t, dict) and t.get("id") == 1 and t.get("status") == "todo":
                    print("Tugas channel masih todo — join channel dulu ...")
                    await join_channel()
                    await asyncio.sleep(5)
                    print("Klaim tugas 1:",
                          json.dumps(call(prox, headers, "POST", "/tasks/1/claim", {}),
                                     ensure_ascii=False)[:500])
            print("--- saldo sesudah ---")
            show_me(call(prox, headers, "GET", "/me"))
        elif pilih == "3":
            cfg = call(prox, headers, "GET", "/config")
            print(json.dumps(cfg, ensure_ascii=False, indent=2)[:3000])
        elif pilih == "4":
            fr = call(prox, headers, "GET", "/friends")
            print(json.dumps(fr, ensure_ascii=False)[:1000])
            for ms in (fr.get("body") or {}).get("milestones", []):
                if ms.get("reached") and not ms.get("claimed"):
                    print("Klaim milestone", ms.get("count"), ":",
                          call(prox, headers, "POST",
                               "/friends/milestone/%s" % ms["count"], {}).get("status"))
            print("--- saldo sesudah ---")
            show_me(call(prox, headers, "GET", "/me"))
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    asyncio.run(main())
