#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""METON MINING (@MetonMiningBot) — skrip umum 1 akun.
Mining MTN + box + check-in harian, gratis. Token MTN (TON) sudah listing.

CARA PAKAI:
  1. pip install telethon requests
  2. Isi API_ID & API_HASH di bawah (dari https://my.telegram.org, akun kamu sendiri)
  3. python3 meton_umum.py  ->  pilih menu di dalam skrip
  4. Saat pertama jalan, Telethon minta nomor HP + kode OTP Telegram kamu
     (login sekali saja, session tersimpan di file meton_umum.session).

YANG DILAKUKAN SKRIP (gratis, tanpa kirim dana):
  - /start bot + buka Mini App (initData Telegram kamu sendiri)
  - login API, check-in harian, main box (1x per jalan, cooldown 3 jam),
    klaim 2 tugas join channel, coba start mining, coba klaim kode promo.
  - Mining & WD BUTUH wallet TON dihubungkan dulu di Mini App (dari HP kamu,
    lewat Tonkeeper — skrip ini TIDAK menghubungkan wallet, TIDAK membaca
    private key, TIDAK mengirim dana apa pun).

PERINGATAN:
  - JANGAN pakai banyak akun dari 1 IP — 1 akun = 1 IP, atau proxy
    residensial beda per akun. Skrip ini untuk 1 akun saja.
  - Min WD 500 MTN (~$5). WD butuh wallet + verifikasi 0,07 TON.
    JANGAN bayar verifikasi sebelum ada bukti payout dari orang lain.
  - Payout BELUM TERBUKTI saat skrip ini ditulis (29 Nov 2026).
"""
import asyncio, json, sys, urllib.request, urllib.error, urllib.parse

API_ID = 0          # <-- ISI: api_id kamu dari https://my.telegram.org
API_HASH = ""       # <-- ISI: api_hash kamu dari https://my.telegram.org
SESSION_NAME = "meton_umum"   # file session Telethon (dibuat otomatis)

BOT = "MetonMiningBot"
BASE = "https://meton-project.vercel.app"
PROMO_CODE = "MTNCOMUNITY"   # kode 30 MTN dari @metonnews (masa berlaku 12 jam, bisa jadi sudah expired)
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"


def api_call(initdata, ep, body=None):
    req = urllib.request.Request(
        BASE + "/api/app/" + ep,
        data=json.dumps(body or {}).encode(),
        headers={"X-Telegram-Init-Data": initdata, "Content-Type": "application/json",
                 "User-Agent": UA, "Origin": BASE, "Referer": BASE + "/"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {"ok": False, "error": "HTTP %s" % e.code}
    except Exception as e:
        return {"ok": False, "error": repr(e)[:200]}


async def get_initdata():
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestWebViewRequest
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username)
        bot = await client.get_entity(BOT)
        await client.send_message(bot, "/start")
        await asyncio.sleep(3)
        wv = await client(RequestWebViewRequest(
            peer=bot, bot=bot, platform="android", from_bot_menu=False,
            url="https://t.me/%s/app" % BOT))
        frag = urllib.parse.urlparse(wv.url).fragment
        return urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
    finally:
        await client.disconnect()


async def daily():
    initdata = await get_initdata()
    if not initdata:
        print("GAGAL: initData tidak didapat.")
        return
    j = api_call(initdata, "login")
    u = j.get("user") or {}
    print("Saldo awal:", u.get("balance"), "MTN | level:", u.get("level"),
          "| wallet:", u.get("wallet") or "-")
    j = api_call(initdata, "signin_claim")
    print("Check-in:", j.get("reward") if j.get("ok") else j.get("error"))
    j = api_call(initdata, "game_play", {"choice": 1, "mode": "regular"})
    print("Box:", j.get("reward") if j.get("ok") else j.get("error"))
    for tid in (13, 14):
        j = api_call(initdata, "task_claim", {"task_id": tid})
        print("Tugas", tid, ":", j.get("reward") if j.get("ok") else j.get("error"))
    j = api_call(initdata, "mining_claim")
    print("Klaim mining:", j.get("reward") if j.get("ok") else j.get("error"))
    j = api_call(initdata, "mining_start")
    print("Start mining:", "jalan" if j.get("ok") else j.get("error"),
          "(butuh wallet terhubung)")
    j = api_call(initdata, "promo_claim", {"code": PROMO_CODE})
    print("Kode promo:", j.get("reward") if j.get("ok") else j.get("error"))
    j = api_call(initdata, "login")
    print("Saldo akhir:", (j.get("user") or {}).get("balance"), "MTN")


async def check_only():
    initdata = await get_initdata()
    if not initdata:
        print("GAGAL: initData tidak didapat.")
        return
    j = api_call(initdata, "login")
    u = j.get("user") or {}
    print("Saldo:", u.get("balance"), "MTN | total earned:", u.get("total_earned"),
          "| level:", u.get("level"), "| wallet:", u.get("wallet") or "-",
          "| verified:", u.get("verified"))
    j = api_call(initdata, "referrals")
    print("Referral:", j.get("total"), "orang | pending:", j.get("pending"),
          "MTN | earned:", j.get("earned"), "MTN")


def menu():
    print("=" * 40)
    print("  METON MINING — SKRIP UMUM (1 AKUN)")
    print("=" * 40)
    print("[1] Jalankan daily (check-in + box + tugas)")
    print("[2] Cek saldo saja")
    print("[3] Keluar")
    try:
        p = input("➤ PILIH MENU » ").strip()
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
