#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MINER WOOLY (@WoolyOgBot) — skrip umum 1 akun (SANITIZED, buat publik).
Menu bernomor, 1 perintah:
  1 = Status | 2 = Klaim harian (OG + check-in + 3 tugas channel)
  3 = Info WD | 0 = Keluar.
Pakai: python3 wooly_umum.py          (menu interaktif)
       python3 wooly_umum.py klaim    (cron, non-interaktif)
       python3 wooly_umum.py status   (cek status saja)

CARA ISI KONFIG (di bawah):
  1. pip install telethon requests
  2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
  3. Isi API_ID, API_HASH, SESSION_FILE (nama file sesi kamu)
  4. Jalankan sekali, login Telegram kalau diminta (kode OTP dari Telegram)
  5. python3 wooly_umum.py klaim — ulang tiap hari buat klaim

YANG PERLU KAMU TAHU (jujur, dari probe 2 Des 2026):
  - Daftar gratis, tanpa HP/OTP/deposit. OG reward dari umur akun Telegram.
  - Mining 6,25 WOOL/hari PAUSED sampai kamu konek wallet TON di Mini App
    (dari HP, pakai TonConnect — wallet kamu tanda tangan bukti koneksi).
  - Min WD live 1000 WOOL (~$1,4), fee 70 WOOL, maks 10000, 1x/hari.
  - WD BUTUH verifikasi wallet 0,05 GRAM (sekali bayar, ~$0,13).
    JANGAN bayar kalau belum yakin — payout orang lain memang ada
    (3 WD di feed publik, 1 tx terverifikasi on-chain), tapi WD kami
    sendiri belum sampai min.
  - Referral 100 WOOL/teman HANYA kalau temanmu verifikasi wallet juga.
    Jangan tuyul pakai banyak akun: tiap akun verif bayar 0,05 GRAM.
  - Check-in + tugas channel ~30 WOOL/hari -> min WD ~30 hari.
  - TIDAK ADA private key / dana di skrip ini: skrip cuma baca + klaim
    gratis lewat API Mini App. JANGAN pernah isi seed phrase di mana pun.
"""
import asyncio, json, os, sys, time
import requests
import urllib.parse as up

# ============================ KONFIG — ISI PUNYAMU ============================
API_ID = 0            # <-- isi API_ID dari my.telegram.org/apps
API_HASH = ""         # <-- isi API_HASH dari my.telegram.org/apps
SESSION_FILE = "wooly"  # <-- nama file sesi (tanpa .session), bebas
# =============================================================================

from telethon import TelegramClient
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

BOT = "WoolyOgBot"
BASE = "https://app.wooly.site"
OUT = "wooly_daily.json"
CHANNEL_TASKS = (2, 4, 6)   # WoolyNews, WoolWithdrawal, BoosWooly
TASK_WAIT = {2: 2, 4: 17, 6: 2}  # timer detik (id 4 = 15 dtk)
UA = ("Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")


def api_call(initdata, method, path, body=None):
    h = {"User-Agent": UA, "Content-Type": "application/json",
         "Accept": "application/json", "Origin": BASE, "Referer": BASE + "/",
         "x-init-data": initdata}
    try:
        r = requests.request(method, BASE + "/api" + path, headers=h,
                             json=body, timeout=30)
        try:
            j = r.json()
        except Exception:
            j = r.text[:300]
        return {"status": r.status_code, "body": j}
    except Exception as e:
        return {"status": None, "error": "%s: %s" % (type(e).__name__, str(e)[:200])}


async def get_initdata():
    client = TelegramClient(SESSION_FILE, int(API_ID), str(API_HASH))
    await client.start()
    try:
        bot = await client.get_entity(BOT)
        wv = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash),
                                     short_name="app"),
            platform="android"))
        frag = up.urlparse(wv.url).fragment
        initdata = up.parse_qs(frag).get("tgWebAppData", [None])[0]
        assert initdata, "no initdata"
        return initdata
    finally:
        await client.disconnect()


async def run(mode):
    res = {"mode": mode}
    try:
        initdata = await get_initdata()
        res["initdata_ok"] = True
    except Exception as e:
        res["ok"] = False
        res["error"] = "%s: %s" % (type(e).__name__, str(e)[:200])
        print(json.dumps(res, ensure_ascii=False), flush=True)
        return res
    boot = await asyncio.to_thread(api_call, initdata, "GET", "/bootstrap")
    res["bootstrap_status"] = boot.get("status")
    b = boot.get("body") or {}
    u = b.get("user") or {}
    res["balance_before"] = u.get("balance")
    res["verified"] = u.get("verified")
    res["og_pending"] = bool(b.get("og"))
    if mode == "klaim":
        if b.get("og"):
            og = await asyncio.to_thread(api_call, initdata, "POST", "/og/claim", {})
            res["og_claim_status"] = og.get("status")
            res["og_reward"] = (og.get("body") or {}).get("reward")
            print("OG claim:", og.get("status"), res.get("og_reward"), flush=True)
        ck_pre = await asyncio.to_thread(api_call, initdata, "POST",
                                         "/quests/checkin", {"check": True})
        res["checkin_pre"] = ck_pre.get("body")
        if (ck_pre.get("body") or {}).get("needAd") is False:
            ck = await asyncio.to_thread(api_call, initdata, "POST",
                                         "/quests/checkin", {})
            res["checkin_status"] = ck.get("status")
            res["checkin_reward"] = (ck.get("body") or {}).get("reward")
            print("Check-in:", ck.get("status"), res.get("checkin_reward"), flush=True)
        tasks = await asyncio.to_thread(api_call, initdata, "GET", "/tasks")
        jobs = {j.get("id"): j for j in (tasks.get("body") or {}).get("jobs", [])}
        res["tasks"] = {}
        for tid in CHANNEL_TASKS:
            job = jobs.get(tid, {})
            if job.get("status") == "done":
                res["tasks"][tid] = "already_done"
                continue
            await asyncio.to_thread(api_call, initdata, "POST",
                                    "/tasks/%d/start" % tid, {})
            time.sleep(TASK_WAIT.get(tid, 2))
            pre = await asyncio.to_thread(api_call, initdata, "POST",
                                          "/tasks/%d/claim" % tid, {"check": True})
            if (pre.get("body") or {}).get("needAd") is False:
                cl = await asyncio.to_thread(api_call, initdata, "POST",
                                             "/tasks/%d/claim" % tid, {})
                res["tasks"][tid] = {"status": cl.get("status"),
                                     "reward": (cl.get("body") or {}).get("reward")}
            else:
                res["tasks"][tid] = {"status": pre.get("status"), "needAd": True}
            print("Task", tid, ":", res["tasks"][tid], flush=True)
    mine = await asyncio.to_thread(api_call, initdata, "GET", "/mine")
    m = (mine.get("body") or {}).get("mine") or {}
    res["balance"] = ((mine.get("body") or {}).get("user") or {}).get("balance")
    res["holding"] = m.get("holding")
    res["need_wallet"] = m.get("needWallet")
    res["daily_rate"] = m.get("daily")
    wd = await asyncio.to_thread(api_call, initdata, "GET", "/withdraw")
    w = wd.get("body") or {}
    res["wd"] = {"min": w.get("min"), "fee": w.get("feeFlat"),
                 "balance": w.get("balance"), "verified": w.get("verified"),
                 "verify_needed": w.get("verifyNeeded"),
                 "verify_amount": w.get("verifyAmount")}
    crew = await asyncio.to_thread(api_call, initdata, "GET", "/crew")
    c = crew.get("body") or {}
    res["crew"] = {"total": c.get("total"),
                   "bonus_pending": (c.get("bonus") or {}).get("pending"),
                   "ref_link": c.get("refLink")}
    res["ok"] = mine.get("status") == 200
    print("WOOLY DONE mode=%s balance=%s need_wallet=%s wd_min=%s verified=%s" % (
        mode, res.get("balance"), res.get("need_wallet"),
        res["wd"].get("min"), res["wd"].get("verified")), flush=True)
    prev = {}
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT))
        except Exception:
            prev = {}
    prev["last_run"] = {"mode": mode, "ts": time.strftime("%Y-%m-%d %H:%M:%S"), **res}
    json.dump(prev, open(OUT, "w"), indent=2, ensure_ascii=False)
    print("JSON:", OUT, flush=True)
    return res


def menu():
    print("=== MINER WOOLY — 1 perintah, pilih menu ===")
    print("1 = Status")
    print("2 = Klaim harian (OG + check-in + 3 tugas channel)")
    print("3 = Info WD (tanpa WD — butuh verif 0,05 GRAM)")
    print("0 = Keluar")
    p = input("Pilih [1/2/3/0]: ").strip()
    return {"1": "status", "2": "klaim", "3": "status"}.get(p)


if __name__ == "__main__":
    if not API_ID or not API_HASH:
        print("ISI DULU KONFIG di atas: API_ID + API_HASH dari my.telegram.org/apps")
        sys.exit(1)
    arg = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
    if arg in ("klaim", "claim"):
        mode = "klaim"
    elif arg in ("status", "cek", "wd"):
        mode = "status"
    else:
        mode = menu()
        if not mode:
            print("Batal.")
            sys.exit(0)
    asyncio.run(run(mode))
