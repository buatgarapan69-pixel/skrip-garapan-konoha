#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TREASURE HUNT (@treasure_hunt12_bot) — skrip umum 1 akun.
Mining TREASURE Coins tiap 2 jam + check-in harian + misi gratis.
1.000 koin = ~$0,03 USDT (rate live dari API: 0,00003 USDT/koin).

CARA PAKAI:
  1. pip install telethon
  2. Isi API_ID & API_HASH di bawah (dari https://my.telegram.org, akun kamu sendiri)
  3. python3 treasurehunt_umum.py  ->  pilih menu di dalam skrip
  4. Saat pertama jalan, Telethon minta nomor HP + kode OTP Telegram kamu
     (login sekali saja, session tersimpan di file treasurehunt_umum.session).

YANG DILAKUKAN SKRIP (gratis, tanpa kirim dana):
  - /start bot + buka Mini App "Play" (initData Telegram kamu sendiri)
  - GET /api/user -> check-in harian (5 koin hari 1)
  - klaim mining /api/collect (80 koin tiap 2 jam di Lv.1 Starter)
  - klaim misi gratis /api/tasks (10 koin/misi; 2 misi butuh join
    channel @AMMM4444 dan @item_zone dulu — skrip TIDAK auto-join)

YANG TIDAK DILAKUKAN SKRIP (dan jangan dilakukan sembarangan):
  - TIDAK menghubungkan wallet, TIDAK membaca private key,
    TIDAK mengirim dana apa pun, TIDAK withdraw.
  - WD butuh saldo app minimal 1.000 koin DAN alamat wallet TON
    (USDT di jaringan TON). Alamat wallet TERKUNCI PERMANEN saat WD
    pertama — pastikan alamatnya benar sebelum WD.
  - Ada verifikasi identitas kode 4 digit via bot (dikirim ke chat bot).
  - Min WD 1.000 koin = sekitar 2 hari grind di Lv.1 (mining 80 koin/2 jam
    + check-in + misi; bonus daftar 50 koin).

PERINGATAN:
  - JANGAN pakai banyak akun dari 1 IP — 1 akun = 1 IP, atau proxy
    residensial beda per akun. Skrip ini untuk 1 akun saja.
  - Referral: tiap teman baru kasih 100 koin, tapi teman baru dihitung
    AKTIF cuma kalau sudah nonton 30 iklan.
  - Payout BELUM TERBUKTI saat skrip ini ditulis (30 Nov 2026).
"""
import asyncio, json, sys, urllib.request, urllib.error, urllib.parse

API_ID = 0          # <-- ISI: api_id kamu dari https://my.telegram.org
API_HASH = ""       # <-- ISI: api_hash kamu dari https://my.telegram.org
SESSION_NAME = "treasurehunt_umum"   # file session Telethon (dibuat otomatis)

BOT = "treasure_hunt12_bot"
BASE = "https://treasuremine.fun"
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
DEVICE_ID = "treasurehunt-umum-device"   # ganti bebas, unik per perangkat


def api_call(initdata, ep, body=None, method=None):
    url = BASE + ep
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": UA, "Accept": "application/json",
               "X-Telegram-Init-Data": initdata, "X-Device-Id": DEVICE_ID}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method=method or ("POST" if data is not None else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {"error": "HTTP %s" % e.code}
    except Exception as e:
        return None, {"error": repr(e)[:200]}


async def get_initdata():
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestAppWebViewRequest
    from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username)
        bot = await client.get_entity(BOT)
        await client.send_message(bot, "/start")
        await asyncio.sleep(3)
        wv = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="Play"),
            platform="android"))
        frag = urllib.parse.urlparse(wv.url).fragment
        return urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
    finally:
        await client.disconnect()


async def daily():
    initdata = await get_initdata()
    if not initdata:
        print("GAGAL: initData tidak didapat.")
        return
    st, j = api_call(initdata, "/api/user")
    if not isinstance(j, dict) or "telegramId" not in j:
        print("Gagal load user:", st, j)
        return
    print("Saldo awal:", j.get("balance"), "koin | mining siap:", j.get("mineReady"),
          "| check-in:", j.get("dailyStatusNow"), "| rekrut:", j.get("recruitsCount"))
    print("Link ref kamu: https://t.me/%s/Play?startapp=ref_%s" % (BOT, j.get("telegramId")))
    toks = j.get("actionTokens", {}) or {}
    if j.get("dailyStatusNow") == "ready" and toks.get("checkin"):
        st2, j2 = api_call(initdata, "/api/checkin", body={"actionToken": toks["checkin"]})
        print("Check-in:", j2.get("reward") if st2 == 200 else j2)
    if j.get("mineReady") and toks.get("mine"):
        st2, j2 = api_call(initdata, "/api/collect", body={"actionToken": toks["mine"]})
        print("Klaim mining:", j2.get("reward") if st2 == 200 else j2)
    st2, tj = api_call(initdata, "/api/tasks")
    if isinstance(tj, dict):
        for t in tj.get("tasks", []):
            if t.get("isCompleted"):
                continue
            if not toks.get("complete_task"):
                _st, uj = api_call(initdata, "/api/user")
                toks = (uj.get("actionTokens", {}) or {}) if isinstance(uj, dict) else {}
            st3, cj = api_call(initdata, "/api/tasks", body={"action": "claim", "taskId": t["id"],
                                                             "actionToken": toks.get("complete_task", "")})
            print("Misi", (t.get("title") or "")[:40], ":", cj.get("reward") if st3 == 200 else cj)
            await asyncio.sleep(0.5)
    st, j = api_call(initdata, "/api/user")
    print("Saldo akhir:", j.get("balance"), "koin | rekrut:", j.get("recruitsCount"))


async def check_only():
    initdata = await get_initdata()
    if not initdata:
        print("GAGAL: initData tidak didapat.")
        return
    st, j = api_call(initdata, "/api/user")
    if not isinstance(j, dict) or "telegramId" not in j:
        print("Gagal load user:", st, j)
        return
    print("Saldo:", j.get("balance"), "koin | mining siap:", j.get("mineReady"),
          "| check-in:", j.get("dailyStatusNow"))
    print("Rekrut:", j.get("recruitsCount"), "aktif:", j.get("activeRecruitsCount"),
          "| komisi ref:", j.get("refEarnings"), "koin")
    print("Link ref kamu: https://t.me/%s/Play?startapp=ref_%s" % (BOT, j.get("telegramId")))


def menu():
    print("=" * 40)
    print("  TREASURE HUNT — SKRIP UMUM (1 AKUN)")
    print("=" * 40)
    print("[1] Jalankan daily (check-in + klaim mining + misi gratis)")
    print("[2] Cek saldo + referral saja")
    print("[3] Keluar")
    try:
        p = input("PILIH MENU >> ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nBatal.")
        return
    if p == "1":
        asyncio.run(daily())
    elif p == "2":
        asyncio.run(check_only())
    else:
        print("Keluar.")


if __name__ == "__main__":
    if not API_ID or not API_HASH:
        print("ISI DULU API_ID & API_HASH di dalam skrip (dari https://my.telegram.org).")
        sys.exit(1)
    menu()
