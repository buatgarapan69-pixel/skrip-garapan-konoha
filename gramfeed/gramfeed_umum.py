#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GRAMFEED / FeedCat (@gramfeed_bot) — runner 1 AKUN (versi publik / sanitized).
GRATIS: daftar, join 5 channel, klaim bonus login harian, kerjakan 18 tugas
gratis (visit+claim). Min WD terverifikasi live: 0,1 USDT = 13.000 koin
(1.300 koin = 0,01 USDT), via TON, dana tiba 1 detik–24 jam.
Referral: 20% dari penghasilan IKLAN teman (bukan dari tugas/login).
Payout BELUM TERBUKTI (belum ada WD yang landing saat skrip ini dibuat).

JUJUR SOAL LAJU: kasih makan kucing (feed) butuh nonton iklan sungguhan
di WebView — skrip ini TIDAK bisa nonton iklan headless. Yang jalan
headless: bonus login (20–150 koin/hari, naik per streak) + tugas
sekali jalan (~445 koin) + klaim daily. Jadi min WD 13.000 koin
butuh WAKTU LAMA kalau cuma headless — buka aplikasinya dari HP
dan tonton iklan kalau mau cepat (40 iklan/hari, fullness penuh
= ~600 koin/hari dari feed).

YANG TIDAK USAH DIBELI:
- Extra VPN trial berbayar (tugas 1.000 koin, bayar Rp10) — SKIP.

CARA PAKAI (Termux / VPS):
  1. pip install telethon requests
  2. Isi SESSION, API_ID, API_HASH (dari https://my.telegram.org) di bawah.
  3. Isi REF dengan kode referral pengundang (boleh kosong).
  4. python3 gramfeed_umum.py  -> pilih menu (1 = klaim harian)

Alur: /start <REF> -> WebView feedcat -> register referral (kalau REF
diisi) -> login-reward claim -> 18 tugas gratis -> klaim daily.
Tanpa deposit, tanpa top-up, tanpa withdraw otomatis (WD butuh
connect wallet TON dari HP — TonConnect, tidak bisa headless).
"""
import asyncio, json, os, shutil, sys, time, urllib.parse as up
import requests
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ============ ISI DENGAN DATA KAMU ============
SESSION = "gramfeed.session"      # file sesi Telethon kamu (buat via Telethon)
API_ID = 0                        # api_id dari https://my.telegram.org
API_HASH = ""                     # api_hash dari https://my.telegram.org
REF = ""                          # kode referral pengundang (boleh kosong)
# ==============================================
BOT = "gramfeed_bot"
BASE = "https://fastpaygram.com"
MIN_WD_COINS = 13000             # = 0,1 USDT
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
CHANNELS = ["feedcatchannel", "kryptofarmgg", "crytpptomannia", "kryptomishka", "cryptoboomch"]
FREE_TASKS = ["official-channel-feedcat", "partner-digify-network-20261108",
              "birdcoin-pinned", "lootify_pinned_second", "vaultify_pinned_second",
              "task_0c92a2096025", "task_67bb73deb712", "task_de38bb88153a",
              "task_ce4088c7fcac", "youtube_landmoney4", "task_b69b49992fda",
              "task_fde93c720cb7", "task_e2371260fafa", "task_03f90f467b4e",
              "task_92c4b1e4ec42", "partner-nova-network-20261122",
              "task_b81d7d672c0b", "task_49621807d3bd"]

async def get_initdata():
    tmp = "/tmp/gf_pub.session"
    shutil.copy(SESSION, tmp)
    client = TelegramClient(tmp, int(API_ID), str(API_HASH))
    await client.connect()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username, flush=True)
        for ch in CHANNELS:
            try:
                ent = await client.get_entity(ch)
                await client(JoinChannelRequest(ent))
                print("Join channel:", ch, flush=True)
            except Exception as e:
                print("Join gagal:", ch, str(e)[:100], flush=True)
        bot = await client.get_entity(BOT)
        if REF:
            await client.send_message(bot, "/start " + REF)
            await asyncio.sleep(5)
        wv = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="feedcat"),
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
        h = {"User-Agent": UA, "x-telegram-init-data": initdata,
             "X-App-Language": "en", "Origin": BASE, "Referer": BASE + "/"}
        try:
            r = s.request(method, BASE + path, headers=h, json=data, timeout=30)
            return r.status_code, r.json()
        except Exception as e:
            return None, {"error": str(e)[:150]}
    st, j = call("GET", "/api/state")
    print("STATE:", st, "koin:", j.get("coins"), "referral:", j.get("referrals"))
    if REF:
        print("REGISTER REF:", call("POST", "/api/referrals/register", {"code": REF})[0])
    print("LOGIN:", call("POST", "/api/login-reward/claim", {})[0])
    done = j.get("completedTasks") or []
    new = 0
    for tid in FREE_TASKS:
        if tid in done:
            continue
        call("POST", "/api/tasks/visit", {"taskId": tid})
        sc, _ = call("POST", "/api/tasks/claim", {"taskId": tid})
        if sc == 200:
            new += 1
        time.sleep(0.5)
    print("TUGAS BARU SELESAI:", new)
    for did in ("feed", "task", "friend"):
        print("DAILY", did, ":", call("POST", "/api/daily/claim", {"dailyId": did})[0])
    st, j = call("GET", "/api/state")
    print("SALDO AKHIR: %s koin (min WD %s koin = 0,1 USDT)" % (j.get("coins"), MIN_WD_COINS))
    print("CATATAN: WD butuh connect wallet TON dari HP (TonConnect).")

def menu():
    while True:
        print("\n=== GRAMFEED — runner 1 akun ===")
        print("1. Klaim harian (login + tugas + daily)")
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
