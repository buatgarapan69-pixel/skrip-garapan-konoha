#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JACKKEGS (@JackKegsbot) — klaim farming gratis, 1 akun.
Mini App di cryptofarminiapp.online.
Per run: initData fresh via Telethon -> auth -> home-data ->
kalau farming bisa klaim: POST /api/farming/claim/ (400 JK) ->
kalau farming tidak aktif: POST /api/farming/start/ ->
klaim bonus referral pending milik sendiri (POST /api/frens/{id}/claim/).
Farming 8 jam sekali, ~400 JK per klaim + tugas.
TIDAK auto-withdraw, TIDAK deposit, TIDAK top-up.
Min WD (per API server): 100.000 JK = 0,2 GRAM, fee 25%.
Payout BELUM TERBUKTI (per 4 Des 2026): belum ada WD yang landing.
SATU perintah: python3 jackkegs_umum.py [--auto] (menu bernomor kalau tanpa argumen).
Cron saran: 3x/hari (00:00, 08:00, 16:00 WIB).
Output JSON: jackkegs_daily.json (di folder yang sama).
"""
import argparse, asyncio, json, os, sys, urllib.parse as up, uuid
import requests
from telethon import TelegramClient
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ================= KONFIG — ISI DULU =================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (tanpa .session)
MY_TG_ID = 0          # <-- isi: Telegram user ID kamu (angka)
# =====================================================

BOT = "JackKegsbot"
BASE = "https://cryptofarminiapp.online"
OUT = "jackkegs_daily.json"
MIN_WD_JK = 100000
UA = ("Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")
DEVICE_ID = str(uuid.uuid4())


async def get_initdata():
    if not API_ID or not API_HASH or not MY_TG_ID:
        raise RuntimeError("Isi dulu API_ID, API_HASH, dan MY_TG_ID di bagian KONFIG")
    client = TelegramClient(SESSION_NAME, int(API_ID), str(API_HASH),
                            device_model="Pixel 7", system_version="Android 14",
                            app_version="11.2.1")
    await client.connect()
    try:
        me = await client.get_me()
        assert me.id == int(MY_TG_ID), "MY_TG_ID salah: sesi ini %s" % me.id
        bot = await client.get_entity(BOT)
        wv = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="app"),
            platform="android", start_param=""))
        frag = up.urlparse(wv.url).fragment
        return me.id, up.parse_qs(frag).get("tgWebAppData", [None])[0]
    finally:
        await client.disconnect()


async def run_account(do_claim=True):
    res = {"account": "Saya"}
    try:
        tg_id, initdata = await get_initdata()
    except Exception as e:
        res["ok"] = False
        res["error"] = "initdata: %s: %s" % (type(e).__name__, str(e)[:150])
        print("DAILY Saya FAIL %s" % res["error"], flush=True)
        return res
    res["tg_id"] = tg_id
    if not initdata:
        res["ok"] = False
        res["error"] = "initdata kosong"
        return res
    sess = requests.Session()

    def call(method, path, data=None):
        h = {"User-Agent": UA, "X-Device-Id": DEVICE_ID,
             "X-Telegram-Init-Data": initdata, "Origin": BASE, "Referer": BASE + "/",
             "Accept": "application/json"}
        try:
            r = sess.request(method, BASE + path, headers=h,
                             json=data if data is not None else None, timeout=30)
            try:
                j = r.json()
            except Exception:
                j = r.text[:300]
            return {"status": r.status_code, "body": j}
        except Exception as e:
            return {"status": None, "error": "%s: %s" % (type(e).__name__, str(e)[:150])}

    try:
        auth = call("POST", "/api/telegram-auth/", {"initData": initdata})
        res["auth_ok"] = isinstance(auth.get("body"), dict) and auth["body"].get("success") is True
        home = call("GET", "/api/home-data/")
        hb = home.get("body", {})
        res["balance_before"] = hb.get("balance")
        res["farming"] = hb.get("farming")
        if do_claim:
            f = hb.get("farming") or {}
            if f.get("can_claim"):
                res["farm_claim"] = call("POST", "/api/farming/claim/", {})
            elif not f.get("is_active"):
                res["farm_start"] = call("POST", "/api/farming/start/", {})
            fr = call("GET", "/api/frens/")
            n = 0
            try:
                for frd in fr["body"].get("friends", []):
                    if frd.get("claimable") and not frd.get("claimed"):
                        r = call("POST", "/api/frens/%d/claim/" % frd["id"], {})
                        if isinstance(r.get("body"), dict) and r["body"].get("success"):
                            n += 1
            except Exception:
                pass
            res["frens_claimed"] = n
        home2 = call("GET", "/api/home-data/")
        try:
            res["balance"] = home2["body"]["balance"]
        except Exception:
            res["balance"] = res.get("balance_before")
        res["wd_ready"] = isinstance(res.get("balance"), (int, float)) and res["balance"] >= MIN_WD_JK
        res["ok"] = res["auth_ok"] and isinstance(res.get("balance"), (int, float))
        print("DAILY Saya ok=%s bal=%s wd_ready=%s" % (res["ok"], res.get("balance"), res.get("wd_ready")), flush=True)
    except Exception as e:
        res["ok"] = False
        res["error"] = "%s: %s" % (type(e).__name__, str(e)[:150])
        print("DAILY Saya HTTP FAIL %s" % res["error"], flush=True)
    return res


async def run_all(do_claim=True):
    res = await run_account(do_claim)
    out = {"results": [res], "ok_count": 1 if res.get("ok") else 0, "total": 1,
           "wd_ready": ["Saya"] if res.get("wd_ready") else []}
    json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=2)
    print("DAILY DONE ok=%d/1 wd_ready=%s" % (out["ok_count"], out["wd_ready"]), flush=True)
    return out


def menu():
    print("=== JACKKEGS runner ===")
    print("1. Jalankan klaim harian (farming + bonus referral)")
    print("2. Cek saldo saja (tanpa klaim)")
    print("3. Keluar")
    try:
        p = input("Pilih [1-3]: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nBatal.")
        return
    if p == "1":
        asyncio.run(run_all(do_claim=True))
    elif p == "2":
        asyncio.run(run_all(do_claim=False))
    else:
        print("Keluar.")


if __name__ == "__main__":
    if "--auto" in sys.argv:
        asyncio.run(run_all(do_claim=True))
    else:
        menu()
