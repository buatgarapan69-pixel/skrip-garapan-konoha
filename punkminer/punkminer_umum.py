#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PUNK MINER — skrip umum (untuk dipakai orang lain, 1 akun).
Mining PUNK gratis di Telegram Mini App: 1 PUNK/jam, sesi 4 jam
(klaim 4 PUNK), referral 5 PUNK/teman yang konek wallet. Min WD live
500 PUNK (~2,6 TON) ke wallet TON. Tanpa deposit, tanpa wallet berisi
dana, tanpa WD otomatis.

CARA PAKAI (Termux / VPS / PC):
  1. pip install telethon requests
  2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
  3. Isi bagian KONFIG di bawah (API_ID, API_HASH, REF_CODE = kode referral
     pengundang, mis. ref_123456789 — boleh kosong, kalau kosong daftar
     tanpa ref; TON_WALLET = alamat TON kamu untuk WD)
  4. Jalankan:  python3 punkminer_umum.py
     - login pakai nomor HP Telegram kamu + kode yang dikirim Telegram
     - skrip /start bot, daftar di Mini App, konek wallet TON kamu,
       mulai mining, lalu tampilkan saldo + link referral kamu
  5. Ulangi tiap 4 jam untuk klaim mining (4 PUNK) + mulai sesi baru.

YANG DIDAPAT (hasil probe 1 Des 2026):
  - Daftar gratis, tanpa HP/OTP/deposit; tanpa join channel wajib
  - Mining 1 PUNK/jam, sesi 4 jam = 4 PUNK per klaim
  - Referral: 5 PUNK per teman yang konek wallet SENDIRI
  - Min WD live 500 PUNK (~2,6 TON), ke wallet TON
  - Verifikasi 0,5 TON itu OPSIONAL (required=false) — JANGAN dibayar

CATATAN JUJUR — BACA DULU:
  - PAYOUT BELUM TERBUKTI (1 Des 2026): saldo probe masih 0, WD pertama
    baru bisa diajukan ~21 hari lagi (klaim rutin 4 jam). Belum ada bukti
    WD landing on-chain. Jangan harap uang cepat.
  - SATU WALLET UNTUK SATU TEMAN: aturan server (r3) — satu alamat wallet
    hanya dihitung untuk satu teman referral. Kalau temanmu pakai wallet
    yang sama dengan orang lain, bonusnya tidak dihitung.
  - Bot ini menyatakan diri "independent service, not affiliated with
    the Punk project" — token PUNK jetton TON, harga live di app.
  - Shop di app jual item 1-1000 TON — JANGAN dibeli, mining gratis saja.
  - Skrip ini TIDAK PERNAH deposit/top-up. JANGAN kirim dana ke siapa pun.
  - File sesi (punkminer_umum.session) JANGAN dibagikan ke siapa pun.
  - Skrip ini TIDAK memakai referral siapa pun kecuali REF_CODE yang kamu isi.
"""

import asyncio
import json
import urllib.parse as up

import requests
from telethon import TelegramClient
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0          # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""       # <-- isi: string dari https://my.telegram.org/apps
REF_CODE = ""       # <-- opsional: kode referral pengundang (mis. ref_123456789)
TON_WALLET = ""     # <-- isi: alamat TON kamu (untuk WD, mis. UQ... / EQ...)
# ==============================================================================

BOT = "PUNK_Miner_bot"
BASE = "https://punk.kozow.com"


def api(initdata, method, path, body=None):
    h = {"Content-Type": "application/json", "Accept": "application/json",
         "Origin": BASE, "Referer": BASE + "/", "x-init-data": initdata}
    r = requests.request(method, BASE + path, headers=h, json=body, timeout=30)
    try:
        return {"status": r.status_code, "body": r.json()}
    except Exception:
        return {"status": r.status_code, "body": r.text[:300]}


async def main():
    assert API_ID and API_HASH, "Isi dulu API_ID + API_HASH di bagian KONFIG"
    assert TON_WALLET, "Isi dulu TON_WALLET di bagian KONFIG (alamat TON kamu)"
    client = TelegramClient("punkminer_umum", API_ID, API_HASH)
    await client.start()
    me = await client.get_me()
    print("Login sebagai:", me.id, me.username)
    bot = await client.get_entity(BOT)
    start_arg = ("/start " + REF_CODE) if REF_CODE else "/start"
    await client.send_message(bot, start_arg)
    await asyncio.sleep(3)
    wv = await client(RequestAppWebViewRequest(
        peer=InputPeerUser(bot.id, bot.access_hash),
        app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="punk"),
        platform="android", start_param=REF_CODE or None))
    frag = up.urlparse(wv.url).fragment
    initdata = up.parse_qs(frag).get("tgWebAppData", [None])[0]
    assert initdata, "initData kosong — Mini App gagal dibuka"
    st = await asyncio.to_thread(api, initdata, "GET", "/api/state")
    assert st["status"] == 200, "state gagal: %s" % st
    s = st["body"]
    print("Link referral kamu:", s["referral"]["link"])
    print("Mining: rate", s["mining"]["rate"], "PUNK/jam, sesi",
          s["mining"]["sessionHours"], "jam, min WD", s["mining"]["minWithdraw"], "PUNK")
    w = await asyncio.to_thread(api, initdata, "POST", "/api/wallet", {"address": TON_WALLET})
    print("Wallet:", w["status"], (w["body"].get("state") or {}).get("user", {}).get("wallet", ""))
    st = await asyncio.to_thread(api, initdata, "GET", "/api/state")
    s = st["body"]
    mn = s["mining"]
    sess = mn.get("session")
    if sess and sess.get("ready"):
        cl = await asyncio.to_thread(api, initdata, "POST", "/api/mine/claim", {})
        print("Klaim:", cl["status"], "dapat", (cl["body"] or {}).get("claimed"), "PUNK")
        sess = None
    if not sess:
        ms = await asyncio.to_thread(api, initdata, "POST", "/api/mine/start", {})
        print("Mulai mining:", ms["status"])
    st = await asyncio.to_thread(api, initdata, "GET", "/api/state")
    s = st["body"]
    print("Saldo:", s["mining"]["balance"], "PUNK | Total:", s["mining"]["total"],
          "| Sudah WD:", s["mining"]["withdrawn"])
    print("Referral: diundang", s["referral"]["invited"], "| dihitung",
          s["referral"]["counted"], "| bonus", s["referral"]["earned"], "PUNK")
    print("Min WD 500 PUNK — WD dilakukan manual di tab Wallet Mini App kalau saldo cukup.")
    await client.disconnect()


asyncio.run(main())
