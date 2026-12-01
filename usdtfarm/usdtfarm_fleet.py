#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""USDT FARM (@usdtfarm_app_bot) — versi MULTI-AKUN (fleet).
Logika sama dengan usdtfarm_umum.py, dijalankan untuk banyak akun sekaligus.

CARA PAKAI (1 perintah, menu di dalam skrip):
  1. pip install telethon requests
  2. Isi API_ID & API_HASH di bawah (dari https://my.telegram.org, 1 pasang
     kredensial aplikasi — dipakai semua akun, tiap akun punya session sendiri)
  3. Buat file akun.txt di folder yang sama, 1 nama akun per baris, contoh:
         AkunUtama
         AkunKedua
         AkunKetiga
     (baris kosong dan baris diawali # diabaikan)
  4. python3 usdtfarm_fleet.py  ->  pilih menu di dalam skrip
  5. Saat pertama jalan untuk satu akun, Telethon minta nomor HP + kode OTP
     akun itu (login sekali saja, session tersimpan di folder sesi/
     sebagai <nama>.session). JANGAN pernah membagikan file .session ke siapa pun.

PER AKUN (otomatis, sesuai aturan fleet):
  - /start pakai REF_CODE kamu sendiri (isi di bawah; kosong = tanpa referral)
  - Buka Mini App "farm", GET /me, POST /daily, POST /harvest,
    join @usdtfarmofficial + klaim tugas channel (id 1) kalau masih todo,
    klaim milestone referral yang reached (khusus akun utama saja tidak —
    semua akun dicek, yang reached diklaim).
  - User-Agent acak per akun (pool Android/Chrome) + X-Device-Id unik per akun.

PROXY (OPSIONAL, default DIRECT):
  - Default jalan DIRECT tanpa proxy. Kalau kamu punya proxy sendiri, isi
    environment variable USDTFARM_PROXY sebelum jalan, contoh:
        export USDTFARM_PROXY="http://user:pass@host:port"
    Jangan pernah menaruh password proxy di dalam file skrip ini.
    Untuk multi-akun, idealnya tiap akun keluar dari IP berbeda — kalau
    cuma punya 1 proxy, risikonya ditanggung sendiri; jalan DIRECT saja
    kalau tidak punya proxy per akun.

KEAMANAN & BATASAN:
  - Akun dijalankan SATU PER SATU (berurutan, bukan paralel) — satu sesi
    Telethon TIDAK BOLEH dipakai 2 proses/worker bersamaan, itu bisa
    mematikan sesi permanen (AuthKeyDuplicatedError).
  - JANGAN jalankan skrip ini bersamaan dengan usdtfarm_umum.py atau
    runner lain yang memakai session yang sama.
  - GRATIS saja: tanpa deposit / top-up / upgrade berbayar / withdraw.
    Skrip ini TIDAK WD (min WD 5 USDT, lihat README).
  - Payout BELUM TERBUKTI saat skrip ini ditulis (30 Nov 2026).
"""
import asyncio
import json
import os
import random
import sys
import urllib.parse
import uuid
from datetime import datetime, timezone
from pathlib import Path

import requests

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- ISI: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- ISI: string dari https://my.telegram.org/apps
REF_CODE = ""         # <-- OPSIONAL: kode referral akun UTAMA kamu, contoh "ref_123456789"
                      #     Kosong = /start tanpa referral. Akun fleet daftar
                      #     pakai kode ini supaya bonus referral masuk ke akun utama.
# ==============================================================================

BASE_DIR = Path(__file__).resolve().parent
SESSION_DIR = BASE_DIR / "sesi"
AKUN_FILE = BASE_DIR / "akun.txt"
OUT_JSON = BASE_DIR / "usdtfarm_fleet_hasil.json"
BOT_USERNAME = "usdtfarm_app_bot"
CHANNEL = "usdtfarmofficial"
BASE = "https://whitesunucu.tail401ea1.ts.net"

UA_POOL = [
    "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; Redmi Note 11) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Pixel 6a) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; OnePlus 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; SM-A546B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Pixel 7a) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; Redmi Note 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36",
]


def check_config():
    if not API_ID or not API_HASH:
        print("ISI DULU API_ID dan API_HASH di bagian KONFIG atas skrip ini.")
        print("Ambil dari https://my.telegram.org/apps (akun Telegram kamu sendiri).")
        sys.exit(1)


def load_accounts():
    if not AKUN_FILE.exists():
        print("File akun.txt tidak ditemukan. Buat dulu di folder skrip ini,")
        print("1 nama akun per baris (lihat contoh di header skrip / README).")
        sys.exit(1)
    names = []
    for line in AKUN_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        names.append(line)
    if not names:
        print("akun.txt kosong (cuma komentar). Isi dulu 1 nama akun per baris.")
        sys.exit(1)
    return names


def get_proxies():
    """Proxy opsional via env USDTFARM_PROXY saja. Kosong = DIRECT."""
    p = os.environ.get("USDTFARM_PROXY", "").strip()
    if p:
        print("Proxy: AKTIF (dari env USDTFARM_PROXY) untuk semua akun.")
        return {"http": p, "https": p}
    print("Proxy: tidak dipakai, jalan DIRECT.")
    return None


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


async def run_account(acct, prox, do_claims):
    """Satu akun, berurutan. Return dict ringkas (tanpa initData)."""
    from telethon import TelegramClient
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.tl.functions.messages import RequestAppWebViewRequest
    from telethon.tl.types import InputBotAppShortName, InputPeerUser

    res = {"account": acct}
    rng = random.Random("usdtfarm-" + acct)
    ua = rng.choice(UA_POOL)
    device_id = str(uuid.uuid5(uuid.NAMESPACE_URL, "usdtfarm-%s" % acct))
    SESSION_DIR.mkdir(exist_ok=True)
    session_path = str(SESSION_DIR / acct)
    try:
        client = TelegramClient(session_path, API_ID, API_HASH)
        await client.start()
        try:
            me = await client.get_me()
            res["tg_id"] = me.id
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
            initdata = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
            if not initdata:
                res["ok"] = False
                res["error"] = "no tgWebAppData"
                return res
            if do_claims:
                try:
                    ch = await client.get_entity(CHANNEL)
                    await client(JoinChannelRequest(ch))
                    res["joined_channel"] = True
                except Exception as e:
                    res["joined_channel"] = False
                    res["join_error"] = repr(e)[:150]
        finally:
            await client.disconnect()
    except Exception as e:
        res["ok"] = False
        res["error"] = repr(e)[:300]
        print("[%s] GAGAL login/initData: %s" % (acct, res["error"]))
        return res

    headers = {"User-Agent": ua, "Content-Type": "application/json",
               "Authorization": "tma " + initdata, "X-Lang": "id",
               "X-Device-Id": device_id}
    me1 = call(prox, headers, "GET", "/me")
    if me1.get("status") == 200:
        res["balance_before"] = me1["body"].get("balance")
        res["withdrawable_before"] = me1["body"].get("withdrawable")
    if do_claims:
        res["daily"] = call(prox, headers, "POST", "/daily", {}).get("status")
        res["harvest"] = call(prox, headers, "POST", "/harvest", {})
        tasks = call(prox, headers, "GET", "/tasks")
        for t in (tasks.get("body") or []):
            if isinstance(t, dict) and t.get("id") == 1 and t.get("status") == "todo":
                res["task1_claim"] = call(prox, headers, "POST", "/tasks/1/claim", {})
        fr = call(prox, headers, "GET", "/friends")
        for ms in (fr.get("body") or {}).get("milestones", []):
            if ms.get("reached") and not ms.get("claimed"):
                res.setdefault("milestones", {})[ms["count"]] = call(
                    prox, headers, "POST",
                    "/friends/milestone/%s" % ms["count"], {}).get("status")
        res["friends"] = (fr.get("body") or {}).get("count")
    me2 = call(prox, headers, "GET", "/me")
    if me2.get("status") == 200:
        res["balance"] = me2["body"].get("balance")
        res["withdrawable"] = me2["body"].get("withdrawable")
    res["ok"] = True
    print("[%s] ok saldo=%s bisa_ditarik=%s" % (acct, res.get("balance"), res.get("withdrawable")))
    return res


def menu():
    print()
    print("===== USDT FARM — MULTI-AKUN (daftar dari akun.txt) =====")
    print("[1] Jalankan semua akun (daily + harvest + tugas + milestone)")
    print("[2] Cek saldo semua akun saja (tanpa klaim)")
    print("[0] Keluar")
    return input("Pilih menu > ").strip()


async def main():
    check_config()
    accounts = load_accounts()
    print("Akun di akun.txt:", len(accounts), accounts)
    prox = get_proxies()
    pilih = menu()
    if pilih == "0":
        print("Selesai.")
        return
    if pilih not in ("1", "2"):
        print("Pilihan tidak dikenal.")
        return
    do_claims = (pilih == "1")
    results = []
    for acct in accounts:  # berurutan — JANGAN paralel, 1 sesi 1 worker
        results.append(await run_account(acct, prox, do_claims))
    ok = [r for r in results if r.get("ok")]
    summary = {"updated_utc": datetime.now(timezone.utc).isoformat(),
               "ok": "%d/%d" % (len(ok), len(results)),
               "failed": [r["account"] for r in results if not r.get("ok")],
               "accounts": {r["account"]: r for r in results}}
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print("OK %d/%d — hasil disimpan di %s" % (len(ok), len(results), OUT_JSON))


if __name__ == "__main__":
    asyncio.run(main())
