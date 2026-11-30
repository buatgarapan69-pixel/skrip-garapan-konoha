#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EARNIGRAM — daily runner (1 perintah + menu). GRATIS, SOLO.
Daftar dulu lewat bot @Earnigram_Bot, lalu isi CONFIG di atas.
Menu: [1] Klaim daily + cek saldo  [2] Cek saldo saja  [3] Keluar
Cron: --auto (DIRECT tanpa proxy; proxy Aeon trial #3 MATI 30 Nov 12:54 WIB).
Alur: initData fresh via Telethon WebView app -> POST /user/save_user_details
-> cek is_claimed_today -> POST /dailyclaim/claimtoday kalau belum -> saldo.
PENTING — SOLO SAJA: server Earnigram mendeteksi multi-akun
(403 "Multiple accounts detected") — JANGAN jalankan skrip ini
untuk banyak akun dari 1 IP, akun bisa kena flag. Tugas PTC
butuh captcha Turnstile, jadi daily claim saja yang otomatis.
Min WD $0,20 TON/USDT (2.000 unit; 10.000 unit = $1).
WD OTOMATIS TIDAK AKTIF — kalau saldo >= 2.000, skrip hanya
mencetak "WD DUE", WD dieksekusi manual setelah alamat wallet
TON terverifikasi. Tanpa deposit/top-up. Payout BELUM TERBUKTI.
Output JSON: earnig_daily_YYYYMMDD_HHMM.json (di folder yang sama)
"""
import asyncio, json, os, shutil, sys, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from telethon import TelegramClient
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ===== ISI CONFIG KAMU =====
API_ID = 123456  # isi dari https://my.telegram.org
API_HASH = "ISI_API_HASH_KAMU"  # isi dari https://my.telegram.org
SESSION_PATH = "ISI_PATH_SESI_KAMU"  # path file .session Telethon, TANPA ".session"
# Contoh: SESSION_PATH = "/home/user/earnig/sesi_telegram"
# ============================
BOT = "Earnigram_Bot"
BASE = "https://api.earnigram.com"
WIB = timezone(timedelta(hours=7))
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
MIN_WD_UNITS = 2000

async def get_initdata():
    src = SESSION_PATH + ".session"
    d = "/tmp/earnig_daily"
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, "sesi_copy.session")
    shutil.copyfile(src, dst)
    client = TelegramClient(dst, API_ID, API_HASH)
    await client.connect()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username, flush=True)
        bot = await client.get_entity(BOT)
        r = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="app"),
            platform="android"))
        frag = urllib.parse.urlparse(r.url).fragment
        initdata = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
        assert initdata, "initData kosong"
        return initdata
    finally:
        await client.disconnect()
        for suf in ("", "-journal"):
            try:
                os.remove(dst + suf)
            except Exception:
                pass

def call(initdata, method, path, data=None):
    body = json.dumps(data).encode() if data is not None else None
    h = {"User-Agent": UA, "Accept": "application/json",
         "Content-Type": "application/json", "telegram-auth": initdata,
         "Origin": "https://tgapp.earnigram.com",
         "Referer": "https://tgapp.earnigram.com/"}
    req = urllib.request.Request(BASE + path, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            try:
                return r.status, json.loads(r.read())
            except Exception:
                return r.status, {"_raw": "non-json"}
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"_raw": raw[:300].decode(errors="ignore")}
    except Exception as e:
        return None, {"error": repr(e)}

def run_daily():
    initdata = asyncio.run(get_initdata())
    print("INITDATA OK", flush=True)
    out = {"ts_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB"), "calls": {}}
    st, j = call(initdata, "POST", "/user/save_user_details", {"ref_user": "", "data": initdata})
    out["calls"]["save_user"] = {"http": st, "body": j}
    print("save_user ->", st, json.dumps(j, ensure_ascii=False)[:200], flush=True)
    st, j = call(initdata, "GET", "/dailyclaim/is_claimed_today")
    out["calls"]["is_claimed"] = {"http": st, "body": j}
    print("is_claimed ->", st, json.dumps(j, ensure_ascii=False)[:200], flush=True)
    if isinstance(j, dict) and j.get("is_claimed") is False:
        st, j = call(initdata, "POST", "/dailyclaim/claimtoday", {})
        out["calls"]["claim"] = {"http": st, "body": j}
        print("claim ->", st, json.dumps(j, ensure_ascii=False)[:300], flush=True)
    else:
        out["calls"]["claim"] = {"skipped": "sudah klaim hari ini"}
        print("claim SKIPPED (sudah klaim)", flush=True)
    st, j = call(initdata, "GET", "/balance/get_balance")
    out["calls"]["balance"] = {"http": st, "body": j}
    print("balance ->", st, json.dumps(j, ensure_ascii=False)[:300], flush=True)
    if isinstance(j, dict) and j.get("available_to_withdraw", 0) >= MIN_WD_UNITS:
        print("!!! WD DUE: saldo >= 2.000 unit — WD manual setelah verifikasi alamat TON !!!", flush=True)
        out["wd_due"] = True
    fn = "earnig_daily_%s.json" % datetime.now(WIB).strftime("%Y%m%d_%H%M")
    json.dump(out, open(fn, "w"), ensure_ascii=False, indent=2)
    print("JSON:", fn, flush=True)
    return out

def main():
    if "--auto" in sys.argv:
        run_daily()
        return
    while True:
        print("\n=== EARNIGRAM DAILY (solo) ===")
        print("[1] Klaim daily + cek saldo")
        print("[2] Cek saldo saja")
        print("[3] Keluar")
        p = input("Pilih: ").strip()
        if p == "1":
            run_daily()
        elif p == "2":
            initdata = asyncio.run(get_initdata())
            st, j = call(initdata, "POST", "/user/save_user_details", {"ref_user": "", "data": initdata})
            st, j = call(initdata, "GET", "/balance/get_balance")
            print("balance ->", st, json.dumps(j, ensure_ascii=False)[:300], flush=True)
        elif p == "3":
            break
        else:
            print("Pilihan tidak dikenal.")

if __name__ == "__main__":
    main()
