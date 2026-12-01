#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ADVENTGAME — skrip umum (untuk dipakai orang lain, 1 akun).
Event Tahun Baru di Telegram Mini App (adventgame.top): kerjakan tugas,
buka case harian gratis, kumpulin tiket & GRAM. Min WD live 0,5 GRAM
ke wallet TON. Tanpa deposit, tanpa wallet berisi dana.

CARA PAKAI (Termux / VPS / PC):
  1. pip install telethon requests
  2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
  3. Isi bagian KONFIG di bawah (API_ID, API_HASH, TON_WALLET = alamat
     TON kamu untuk WD)
  4. Jalankan:  python3 adventgame_umum.py
     - login pakai nomor HP Telegram kamu + kode yang dikirim Telegram
     - skrip /start bot, buka Mini App, kerjakan 5 tugas gratis
       (join channel + grup + 2 channel partner + react),
       buka case harian gratis, lalu tampilkan saldo + link referral kamu
  5. Ulangi tiap hari untuk buka case gratis.

YANG DIDAPAT (hasil probe 2 Des 2026, akun Naruto):
  - Daftar gratis, tanpa HP/OTP/deposit
  - 5 tugas gratis = 4.200 tiket (channel 1.000, grup 1.000,
    react 1.000, 2 channel partner @600)
  - Case harian gratis: hadiah acak (probe: 0,00119 GRAM; bisa juga
    gift senilai 0,2-0,85 GRAM, atau 1 tiket)
  - Referral: 15% aktivitas teman (3 level)
  - Min WD live 0,5 GRAM, ke wallet TON; min tukar tiket 10.000
  - Harga di app: 1 GRAM ~ $0,991, 1 tiket ~ $0,00002

CATATAN JUJUR — BACA DULU:
  - PAYOUT BELUM TERBUKTI (2 Des 2026): saldo probe 0,00119 GRAM +
    4.200 tiket, masih jauh dari min WD 0,5 GRAM. Klaim channel
    "instan 0,2 TON" TIDAK TERBUKTI. Ini grind harian yang lambat,
    jangan harap uang cepat.
  - CHECK-IN BAYAR 0,1 GRAM/hari — skrip ini TIDAK PERNAH check-in.
    Jangan bayar kalau saldomu belum cukup, rugi.
  - BOOST CHANNEL BUTUH TELEGRAM PREMIUM (tugas 2.500 tiket) — skrip
    ini melewatinya. Jangan beli Premium demi tugas ini.
  - TUGAS TEMAN (2.500 tiket) butuh ada orang yang daftar lewat
    link referral kamu — skrip tidak bisa memalsukannya.
  - SERVER MENCATAT IP REGISTRASI (ip_register) tiap akun — jangan
    daftarkan banyak akun dari 1 IP yang sama, rawan dianggap
    multi-akun dan diblokir. Satu akun, satu IP, satu device.
  - Kalender Advent (31 hari hadiah) di app masih kosong saat probe.
  - Skrip ini TIDAK PERNAH deposit/top-up. JANGAN kirim dana ke siapa pun.
  - File sesi (adventgame_umum.session) JANGAN dibagikan ke siapa pun.
  - Skrip ini TIDAK memakai referral siapa pun. Daftar lewat link
    di postingan kalau kamu diundang seseorang, atau tanpa ref.
"""

# ============================== KONFIG ==============================
API_ID = 0            # isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # isi: string dari https://my.telegram.org/apps
TON_WALLET = ""       # isi: alamat TON kamu (EQ.../UQ...) untuk WD
# ====================================================================

import asyncio
import json
import time
import urllib.parse as up

import requests
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import (
    ImportChatInviteRequest,
    RequestWebViewRequest,
    SendReactionRequest,
)
from telethon.tl.types import ReactionEmoji

BOT = "AdventGame"
BASE = "https://adventgame.top"
MIN_WD = 0.5
# taskId API -> (label, aksi telegram)
TASKS = [
    (1, "channel", "join", "AdventDay"),
    (2, "chat", "join", "AdventRoom"),
    (5, "partner1", "invite", "jHAydBNU6hk1ZmFi"),
    (6, "partner2", "invite", "f47wmbD6o8M5YmVi"),
    (7, "reactions", "react", "AdventDay"),
]
# 3 = boost (butuh Telegram Premium) dan 4 = teman pertama: dilewat.


def api_post(initdata, token, path, body=None):
    headers = {
        "User-Agent": ("Mozilla/5.0 (Linux; Android 13; Pixel 7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Mobile Safari/537.36"),
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Origin": BASE,
        "Referer": BASE + "/",
        "Authorization": "tma " + initdata,
    }
    if token:
        headers["x-token-auth"] = token
    try:
        r = requests.post(BASE + path, headers=headers,
                          json=(body if body is not None else {}), timeout=30)
        try:
            return {"status": r.status_code, "body": r.json()}
        except Exception:
            return {"status": r.status_code, "body": r.text[:500]}
    except Exception as e:
        return {"status": None, "error": "%s: %s" % (type(e).__name__, str(e)[:200])}


async def telegram_tasks(client):
    """Join channel/grup/partner + react (syarat tugas gratis)."""
    out = {}
    for tid, label, kind, target in TASKS:
        try:
            if kind == "join":
                await client(JoinChannelRequest(target))
            elif kind == "invite":
                await client(ImportChatInviteRequest(target))
            elif kind == "react":
                ch = await client.get_entity(target)
                msgs = [m async for m in client.iter_messages(ch, limit=5)
                        if m.message]
                await client(SendReactionRequest(
                    peer=ch, msg_id=msgs[0].id,
                    reaction=[ReactionEmoji(emoticon="❤️")]))
                # tugas react minta jeda 10 detik setelah buka channel
                time.sleep(12)
            out[label] = "OK"
        except Exception as e:
            out[label] = "ERR: %s" % str(e)[:120]
        time.sleep(3)
    return out


async def main():
    assert API_ID and API_HASH, "Isi dulu API_ID + API_HASH di KONFIG"
    client = TelegramClient("adventgame_umum", API_ID, API_HASH)
    await client.start()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username, flush=True)
        bot = await client.get_entity(BOT)
        await client.send_message(bot, "/start")
        await asyncio.sleep(8)
        done = await telegram_tasks(client)
        print("Tugas telegram:", json.dumps(done, ensure_ascii=False), flush=True)
        wv = await client(RequestWebViewRequest(
            peer=bot, bot=bot, platform="android",
            from_bot_menu=False, url=BASE + "/"))
        frag = up.urlparse(wv.url).fragment
        initdata = up.parse_qs(frag).get("tgWebAppData", [None])[0]
        assert initdata, "gagal ambil initdata WebView"
    finally:
        await client.disconnect()

    auth = api_post(initdata, None, "/api/auth/check", {"startParam": None})
    token = (auth.get("body") or {}).get("auth_token")
    assert token, "gagal auth: %s" % auth

    for tid, label, _, _ in TASKS:
        r = api_post(initdata, token, "/api/checkTasks", {"taskId": tid})
        print("check %s:" % label, json.dumps(r.get("body"), ensure_ascii=False), flush=True)
        time.sleep(2)

    case = api_post(initdata, token, "/api/openFreeCase", {})
    print("Case harian gratis:", json.dumps(case.get("body"), ensure_ascii=False)[:400], flush=True)

    u = api_post(initdata, token, "/api/getUser", {})
    b = u.get("body") or {}
    print("SALDO: %s GRAM + %s tiket | tugas selesai: %s | ref L1: %s" % (
        b.get("balance_gram"), b.get("balance_ticket"),
        b.get("completed_tasks_count"), b.get("referral_count_level1")), flush=True)
    print("Link referral kamu: https://t.me/AdventGame?startapp=%s" % me.id, flush=True)
    try:
        bal = float(b.get("balance_gram") or 0)
    except Exception:
        bal = 0
    if bal >= MIN_WD:
        if not TON_WALLET:
            print("Saldo %.5f GRAM sudah >= min WD, tapi TON_WALLET kosong — isi KONFIG lalu jalankan lagi." % bal, flush=True)
        else:
            w = api_post(initdata, token, "/api/withdrawal",
                         {"token_id": 1, "wallet": TON_WALLET, "amount": str(bal)})
            print("WD:", json.dumps(w.get("body"), ensure_ascii=False)[:500], flush=True)
    else:
        print("Belum bisa WD: saldo %.5f GRAM < min %.1f GRAM. Ulangi besok (case gratis)." % (bal, MIN_WD), flush=True)


asyncio.run(main())
