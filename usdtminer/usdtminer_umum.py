#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""USDTMiner (@usdtmrnbot) — skrip umum 1 akun (untuk orang lain).
Game mining simulasi USDT, free-to-play: tutorial -> 3 GPU starter gratis
-> mining 24/7 + tugas harian + Scrapyard -> WD ke wallet TON.

YANG HARUS DIISI DULU (di bawah):
- API_ID & API_HASH dari https://my.telegram.org (akun Telegram kamu sendiri)
- SESSION_NAME = nama file session Telethon kamu (mis. "akun_saya")
- MY_REF_CODE = kode ref kamu sendiri (opsional; kalau mau orang lain
  daftar pakai ref kamu, isi kode ref kamu — lihat di menu Friends di game.
  Kosongkan kalau tidak mau pakai ref.)

CARA PAKAI (Termux / VPS / PC):
  pip install telethon
  python3 usdtminer_umum.py

YANG DILAKUKAN SKRIP (gratis semua, tanpa deposit):
  1. /start ke @usdtmrnbot (+ ref kalau MY_REF_CODE diisi)
  2. Buka Mini App, ambil initData, gate
  3. Jalan tutorial 1-23 (dapat GPU free_1 x2 + free_3, lalu merge)
  4. Klaim tugas harian "login" (+200 Gold)
  5. Tap Scrapyard 10x (dapat Scrap -> Gold)
  6. Tampilkan saldo + laju mining

FAKTA JUJUR (probe 30 Nov 2026, dari API live):
- Min WD: 1 USDT = 1.000.000.000 gram, WD ke wallet TON, fee WD 0.
- Laju free: ~1.500 gram/hari (3 GPU starter) — SANGAT LAMBAT.
  Min WD butuh waktu SANGAT lama kalau gratisan saja.
- Room gratis hidup 90 hari, siklus mining 8 jam (klaim tiap 2 jam).
- Crate: 10.000 Gold. Gold dari tugas harian + Scrapyard (max 25.000/hari).
- Referral: komisi 3%/2%/1% + 10.000 Gold kalau teman capai level 15.
- Payout BELUM TERBUKTI (belum ada WD yang landing saat skrip ini ditulis).
- JANGAN deposit / beli room berbayar sebelum ada bukti payout.

PERINGATAN: 1 akun = 1 IP. Jangan jalankan banyak akun dari 1 IP.
Skrip ini untuk 1 akun saja.
"""
import asyncio
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# ================= ISI DULU =================
API_ID = 0  # <-- isi dari https://my.telegram.org
API_HASH = ""  # <-- isi dari https://my.telegram.org
SESSION_NAME = "akun_saya"  # <-- nama file session kamu (tanpa .session)
MY_REF_CODE = ""  # <-- kode ref kamu (opsional, lihat di menu Friends)
# =============================================

BOT = "usdtmrnbot"
APP_URL = "https://usdtminer.play4ton.com/"
BASE = "https://usdtminer.play4ton.com"
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")


class Api:
    """Client API Mini App USDTMiner (gate.php + server/api/*.php)."""

    def __init__(self, initdata):
        self.initdata = initdata
        self.session = ""

    def call(self, path, body=None):
        data = json.dumps(body if body is not None else {}).encode()
        headers = {"X-Telegram-Init-Data": self.initdata,
                   "Content-Type": "application/json",
                   "User-Agent": UA, "Origin": BASE, "Referer": BASE + "/"}
        if self.session:
            headers["X-Session"] = self.session
        req = urllib.request.Request(BASE + "/server/api/" + path, data=data,
                                     headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                j = json.load(r)
                if isinstance(j, dict) and j.get("session"):
                    self.session = j["session"]
                return r.status, j
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.load(e)
            except Exception:
                return e.code, {"raw": e.read()[:300].decode(errors="ignore")}
        except Exception as e:
            return None, {"error": repr(e)}

    def gate(self):
        return self.call("gate.php", {})

    def state(self):
        return self.call("state.php", {})

    def tutorial(self, action, frm):
        return self.call("tutorial.php", {"action": action, "from": frm})

    def tasks_claim(self, kind, tid):
        return self.call("tasks.php", {"action": "claim", "kind": kind, "id": tid})

    def scrap_tap(self, pile, n):
        return self.call("scrap.php", {"action": "tap", "pile": pile, "n": n})

    def farm_merge(self, a, b):
        return self.call("farm.php", {"action": "merge", "a": a, "b": b})

    def wallet_state(self):
        return self.call("wallet.php", {"action": "state"})


async def main():
    if not API_ID or not API_HASH:
        print("ISI DULU API_ID + API_HASH dari https://my.telegram.org "
              "(lihat bagian atas skrip).")
        sys.exit(1)
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestWebViewRequest

    client = TelegramClient(SESSION_NAME, int(API_ID), str(API_HASH))
    await client.connect()
    initdata = None
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username, flush=True)
        bot = await client.get_entity(BOT)
        start_cmd = "/start ref_" + MY_REF_CODE if MY_REF_CODE else "/start"
        await client.send_message(bot, start_cmd)
        print("Terkirim:", start_cmd, flush=True)
        await asyncio.sleep(8)
        wv = await client(RequestWebViewRequest(peer=bot, bot=bot, platform="android",
                                                from_bot_menu=False, url=APP_URL))
        frag = urllib.parse.urlparse(wv.url).fragment
        initdata = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
        print("initData:", "OK" if initdata else "GAGAL", flush=True)
    finally:
        await client.disconnect()
    if not initdata:
        print("Gagal ambil initData — coba lagi nanti.")
        sys.exit(1)

    api = Api(initdata)
    st, j = api.gate()
    print("gate:", st, j, flush=True)
    if st != 200:
        print("Gate gagal — bot mungkin sedang down.")
        sys.exit(1)
    st, j = api.state()
    p = j.get("player", {})
    print("Pemain:", p.get("name"), "| ref kamu:", p.get("ref"),
          "| gold:", p.get("gold"), "| gram:", p.get("gram"), flush=True)
    print("Link ref kamu: https://t.me/usdtmrnbot?startapp=ref_" + str(p.get("ref")),
          flush=True)

    # Tutorial 1-7, merge, lalu 9-23 (dapat 3 GPU starter gratis)
    tut_ok = 0
    for frm, act in [(1, "next"), (2, "next"), (3, "next"), (4, "gift"),
                     (5, "next"), (6, "next"), (7, "gift")]:
        st, j = api.tutorial(act, frm)
        if st == 200 and j.get("ok"):
            tut_ok += 1
        time.sleep(0.5)
    st, j = api.state()
    gpus = [g for g in j.get("farm", {}).get("rooms", {}).get("free", {}).get("g", [])
            if g]
    if len(gpus) >= 2 and gpus[0]["m"] == gpus[1]["m"]:
        st, j = api.farm_merge(gpus[0]["i"], gpus[1]["i"])
        print("merge:", st, j.get("ok"), j.get("error"), flush=True)
        time.sleep(0.5)
    for frm, act in [(9, "next"), (10, "next"), (11, "next"), (12, "next"),
                     (13, "next"), (14, "next"), (15, "next"), (16, "next"),
                     (17, "next"), (18, "next"), (19, "next"), (20, "next"),
                     (21, "next"), (22, "next"), (23, "gift")]:
        st, j = api.tutorial(act, frm)
        if st == 200 and j.get("ok"):
            tut_ok += 1
        time.sleep(0.5)
    print("Tutorial selesai:", tut_ok, "/ 23 langkah", flush=True)

    st, j = api.tasks_claim("daily", "login")
    print("Klaim login harian:", st, j.get("ok"), j.get("error"), flush=True)
    st, j = api.scrap_tap(0, 10)
    print("Scrap tap 10x:", st, j.get("ok"), j.get("error"), flush=True)

    st, j = api.state()
    p = j.get("player", {})
    room = j.get("farm", {}).get("rooms", {}).get("free", {})
    print("=== HASIL ===", flush=True)
    print("Gold:", p.get("gold"), "| Gram:", p.get("gram"), flush=True)
    print("GPU:", [(g["i"], g["m"]) for g in room.get("g", []) if g], flush=True)
    print("Laju mining:", room.get("day"), "gram/hari", flush=True)
    st, j = api.wallet_state()
    w = j.get("wallet", {})
    print("Min WD:", w.get("min"), "gram (= 1 USDT) | fee:", w.get("fee"), flush=True)
    print("Jalankan lagi besok untuk klaim harian + klaim mining (tiap 2 jam).",
          flush=True)


if __name__ == "__main__":
    asyncio.run(main())
