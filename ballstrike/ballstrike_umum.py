#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BALLSTRIKE (@BallStrikeBot) — runner 1 AKUN (versi publik / sanitized).
GRATIS: daftar, join 2 channel, connect TON wallet (tanpa fee), main 5 bola/hari,
daily check-in, quest +50 BTX. Min WD terverifikasi: 1.000 BTX = 0,1 GRAM.
Konversi: 100 BTX = 0,01 GRAM. Per referral qualified: +150 BTX.
Payout TERBUKTI: WD pertama 0,1 GRAM landing 3 Des 2026.

CARA PAKAI (Termux / VPS):
  1. pip install telethon requests tonsdk
  2. Isi SESSION, API_ID, API_HASH (dari https://my.telegram.org) di bawah.
  3. Isi WALLET dengan alamat TON kamu (EQ...). Tanpa dana, cuma alamat.
  4. python3 ballstrike_umum.py  -> pilih menu (1 = klaim harian)

Alur: /start <REF> -> WebView app -> login (initData) -> verify 2 channel ->
save_wallet -> claim_daily -> bowl 5x -> quest task 1 -> auto-WD kalau >= 1.000 BTX.
"""
import asyncio, json, os, re, shutil, sys, time, urllib.parse as up
import requests
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ============ ISI DENGAN DATA KAMU ============
SESSION = "ballstrike.session"      # file sesi Telethon kamu (buat via Telethon)
API_ID = 0                          # api_id dari https://my.telegram.org
API_HASH = ""                       # api_hash dari https://my.telegram.org
WALLET = ""                         # alamat TON kamu, contoh: EQAnPX... (tanpa dana)
REF = ""                            # kode referral pengundang (ID Telegram, boleh kosong)
# ==============================================
BOT = "BallStrikeBot"
BASE = "https://ballstrike.top"
MIN_WD = 1000
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"

async def get_initdata():
    tmp = "/tmp/bs_pub.session"
    shutil.copy(SESSION, tmp)
    client = TelegramClient(tmp, int(API_ID), str(API_HASH))
    await client.connect()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username, flush=True)
        for ch in ("infinityxlegends", "Referral_Boost", "Ball_Strike"):
            try:
                ent = await client.get_entity(ch)
                await client(JoinChannelRequest(ent))
                print("Join channel:", ch, flush=True)
            except Exception as e:
                print("Join gagal:", ch, str(e)[:100], flush=True)
        bot = await client.get_entity(BOT)
        wv = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="app"),
            platform="android", start_param=REF or None))
        frag = up.urlparse(wv.url).fragment
        return up.parse_qs(frag).get("tgWebAppData", [None])[0]
    finally:
        await client.disconnect()
        for suf in ("", "-journal"):
            try: os.remove(tmp + suf)
            except Exception: pass

def run_once():
    initdata = asyncio.run(get_initdata())
    if not initdata:
        print("Gagal dapat initData, berhenti.")
        return
    s = requests.Session()
    def call(method, path, data=None):
        h = {"User-Agent": UA, "Origin": BASE, "Referer": BASE + "/home.php"}
        try:
            r = s.request(method, BASE + path, headers=h, data=data, timeout=30)
            try: return r.json()
            except Exception: return r.text[:300]
        except Exception as e:
            return {"error": str(e)[:150]}
    print("LOGIN:", call("POST", "/index.php", {"login": "true", "init_data": initdata, "ref_by": REF}))
    print("VERIFY:", call("POST", "/verify.php", {"action": "verify_channels"}))
    if WALLET:
        print("WALLET:", call("POST", "/wallet_connect.php", {"action": "save_wallet", "wallet_address": WALLET}))
    print("DAILY:", call("POST", "/pages/fish.php", {"action": "claim_daily"}))
    bal = None
    for i in range(5):
        b = call("POST", "/pages/fish.php", {"action": "bowl_ball"})
        print("BOWL %d:" % (i + 1), b)
        if isinstance(b, dict):
            bal = b.get("new_balance")
    print("QUEST:", call("POST", "/pages/tasks.php", {"action": "claim_task", "task_id": "1"}))
    try:
        balf = float(str(bal).replace(",", ""))
    except Exception:
        balf = 0.0
    print("SALDO: %s BTX" % bal)
    if balf >= MIN_WD and WALLET:
        print("WD:", call("POST", "/pages/fish.php", {"action": "submit_withdraw", "amount": str(int(balf)), "wallet_address": WALLET}))
    elif balf >= MIN_WD:
        print("Saldo >= min WD tapi WALLET kosong — isi WALLET dulu baru WD bisa jalan.")

def menu():
    while True:
        print("\n=== BALLSTRIKE — runner 1 akun ===")
        print("1. Klaim harian (daily + 5 bola + quest + WD otomatis)")
        print("0. Keluar")
        p = input("Pilih: ").strip()
        if p == "1":
            run_once()
        elif p == "0":
            break
        else:
            print("Pilihan tidak dikenal.")

if __name__ == "__main__":
    if "--auto" in sys.argv:
        run_once()
    else:
        menu()
