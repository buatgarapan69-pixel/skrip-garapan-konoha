#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PYRAMID OF GODS (@Pyramids_and_Gods_bot) — klaim tugas gratis, 1 akun.
Mini App di crys-ton.com.
Per run: initData fresh via Telethon -> auth JWT -> GET /tasks ->
klaim tugas yg sudah lewat masa cek (~12 jam) -> POST /tasks/claim ->
POST /pyramid/claim/tasks + /pyramid/claim/pyramid (kalau ada) ->
cek /wallet/balance + /pyramid/home + progress.
TIDAK auto-withdraw, TIDAK deposit, TIDAK beli referral/freedom/protection.
Video-code (butuh kode livestream) + nonton-iklan TIDAK dikerjakan runner.
Min WD: 0,1 GRAM. Syarat WD: (1) progres tugas 100%,
(2) saldo >= 0,1 GRAM, (3) connect wallet GRAM via TonConnect (manual dari HP).
Payout BELUM TERBUKTI (per 4 Des 2026): belum ada WD yang landing.
SATU perintah: python3 pyramid_umum.py [--auto] (menu bernomor kalau tanpa argumen).
Cron saran: 2x/hari (08:00 + 20:00 WIB) — klaim tugas setelah cek 12 jam.
Output JSON: pyramid_daily.json (di folder yang sama).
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

BOT = "Pyramids_and_Gods_bot"
BASE = "https://crys-ton.com"
OUT = "pyramid_daily.json"
MIN_WD = 0.1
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
    token = [None]

    def call(method, path, data=None):
        h = {"User-Agent": UA, "X-Device-Id": DEVICE_ID,
             "Origin": BASE, "Referer": BASE + "/", "Accept": "application/json"}
        if token[0]:
            h["Authorization"] = "Bearer " + token[0]
        try:
            r = sess.request(method, BASE + "/api" + path, headers=h,
                             json=data if data is not None else None, timeout=30)
            try:
                j = r.json()
            except Exception:
                j = r.text[:300]
            return {"status": r.status_code, "body": j}
        except Exception as e:
            return {"status": None, "error": "%s: %s" % (type(e).__name__, str(e)[:150])}

    try:
        a = call("POST", "/auth/telegram", {"init_data": initdata})
        try:
            token[0] = a["body"].get("access_token")
        except Exception:
            token[0] = None
        res["auth_ok"] = bool(token[0])
        if not token[0]:
            res["ok"] = False
            res["auth"] = a
            return res
        tasks = call("GET", "/tasks")
        items = []
        try:
            items = tasks["body"]["items"]
        except Exception:
            res["tasks"] = tasks
        claimed = {}
        if do_claim:
            for t in items:
                tid, st = t.get("id"), t.get("user_status")
                if st == "checking":
                    c = call("POST", "/tasks/%s/claim" % tid, {})
                    b = c.get("body", {})
                    claimed[tid[:8]] = {"status": c.get("status"),
                                         "claimed": isinstance(b, dict) and "claimed_amount" in b,
                                         "detail": str(b.get("detail", ""))[:80] if isinstance(b, dict) else ""}
                elif st == "available" and t.get("type") not in ("video", "invite_n_friends", "watch_ads"):
                    s = call("POST", "/tasks/%s/start" % tid, {})
                    claimed[tid[:8]] = {"status": s.get("status"), "started": s.get("status") == 200}
            res["claim_all"] = call("POST", "/tasks/claim", {})
            res["pyramid_claim_tasks"] = call("POST", "/pyramid/claim/tasks", {})
            res["pyramid_claim_pyramid"] = call("POST", "/pyramid/claim/pyramid", {})
        res["claims"] = claimed
        w = call("GET", "/wallet/balance")
        try:
            wb = w["body"]
            res["internal_balance"] = wb.get("internal_balance")
            res["accumulated_energy"] = wb.get("accumulated_energy")
            res["pyramid_income"] = wb.get("pyramid_income")
        except Exception:
            res["wallet"] = w
        ph = call("GET", "/pyramid/home")
        try:
            res["tasks_balance"] = ph["body"].get("tasks_balance")
            res["can_withdraw"] = ph["body"].get("can_withdraw")
        except Exception:
            res["pyramid_home"] = ph
        pr = call("GET", "/tasks/progress")
        try:
            res["progress_percent"] = pr["body"].get("percent")
            res["progress_checking"] = pr["body"].get("checking")
        except Exception:
            res["progress"] = pr
        ri = call("GET", "/tasks/refferal_info")
        try:
            res["total_referrals"] = ri["body"].get("total_referrals")
            res["earned_from_referrals"] = ri["body"].get("total_earned_from_referrals")
        except Exception:
            res["referral_info"] = ri
        bal = res.get("internal_balance") or 0
        try:
            bal = float(bal)
        except Exception:
            bal = 0
        res["wd_ready"] = bool(res.get("can_withdraw")) and bal >= MIN_WD
        res["ok"] = res["auth_ok"]
        print("DAILY Saya ok=%s bal=%s tasks_bal=%s progress=%s wd_ready=%s" % (
            res["ok"], res.get("internal_balance"), res.get("tasks_balance"),
            res.get("progress_percent"), res.get("wd_ready")), flush=True)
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
    print("=== PYRAMID OF GODS runner ===")
    print("1. Jalankan klaim harian (klaim tugas + pyramid)")
    print("2. Cek saldo/progres saja (tanpa klaim)")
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
