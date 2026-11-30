#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LIFETIME ENERGY (GRAM) — mining GRAM gratis, klaim tiap 4 jam, 1 akun.
1 PERINTAH: python3 lifetime_umum.py [--auto]
Menu: [1] Jalankan daily  [2] Cek saldo  [3] Keluar. Cron: --auto.

Platform: Mini Empire (app.miniempire.app, tenant tid=5).
Alur: /start @LUMETRAS_BOT dulu (syarat membership) -> /start
@lifetime_energy_bot -> klik "Verify Membership" -> buka Mini App
-> /auth -> klaim welcome bonus 100 WATTS (sekali) -> /claim
(sinkron hash) -> /start-production kalau sesi 4 jam sudah habis.

PERINGATAN JUJUR (hasil probe 30 Nov 2026):
- Rate SANGAT kecil: 100 WATTS = 2 hash/hari. Min swap 500 hash
  (= 0,0072 GRAM). Dari bonus 100 WATTS saja butuh ~250 hari ke
  min swap tanpa referral/tugas tambahan.
- Referral valid: +3.000 WATTS per referral.
- Platform Mini Empire punya ANTICHEAT MULTIAKUN eksplisit
  (device fingerprint + error "multiaccount_blocked" saat WD).
  JANGAN jalankan banyak akun dari 1 perangkat/IP untuk garapan
  ini — skrip ini memang 1 AKUN SAJA.
- Channel resminya sendiri menulis: "Use it only for free and
  Never Deposit". JANGAN deposit (shop mulai 0,085 TON).
- Payout BELUM TERBUKTI untuk tenant ini (feed WD platform
  719 GRAM / 5.754 WD belum diverifikasi on-chain).

GRATIS saja: tanpa top-up, tanpa deposit, tanpa withdraw otomatis.
Output JSON: ./logs/lifetime_daily_YYYYMMDD_HHMM.json
"""
import argparse, asyncio, json, os, sys, urllib.request, urllib.error
from datetime import datetime
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (tanpa .session)
REF_UID = ""          # <-- isi: Telegram user ID akun UTAMA kamu (angka),
                      #     dipakai untuk link referral kamu sendiri.
                      #     Kosongkan kalau tidak mau pakai referral.
# =============================================================================
BOT = "lifetime_energy_bot"
GATE_BOT = "LUMETRAS_BOT"
WEBVIEW_URL = "https://app.miniempire.app/miniapp/index.html?tid=5&lang=en"
BASE = "https://app.miniempire.app/miniapp"
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")


def post(path, initdata, body=None):
    h = {"User-Agent": UA, "Accept": "application/json", "Content-Type": "application/json"}
    data = json.dumps({"initData": initdata, "tid": 5, **(body or {})}).encode()
    req = urllib.request.Request(BASE + path, data=data, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {"raw": e.read()[:300].decode(errors="ignore")}
    except Exception as e:
        return None, {"error": repr(e)[:300]}


async def get_initdata():
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG (https://my.telegram.org/apps)")
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestWebViewRequest
    import urllib.parse as up
    client = TelegramClient(SESSION_NAME, int(API_ID), str(API_HASH))
    await client.connect()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username)
        # Syarat membership: mulai dulu bot gate-nya.
        gate = await client.get_entity(GATE_BOT)
        await client.send_message(gate, "/start")
        await asyncio.sleep(3)
        bot = await client.get_entity(BOT)
        await client.send_message(bot, "/start")
        await asyncio.sleep(8)
        # Klik "Verify Membership" kalau masih muncul.
        for _ in range(3):
            msgs = [m async for m in client.iter_messages(bot, limit=3)]
            clicked = False
            for m in msgs:
                if not m.reply_markup:
                    continue
                for ri, row in enumerate(m.reply_markup.rows):
                    for bi, b in enumerate(row.buttons):
                        if "Verify" in (b.text or ""):
                            await m.click(ri, bi)
                            clicked = True
                            print("Klik Verify Membership.")
            if not clicked:
                break
            await asyncio.sleep(8)
        wv = await client(RequestWebViewRequest(
            peer=bot, bot=bot, platform="android", from_bot_menu=False, url=WEBVIEW_URL))
        frag = up.urlparse(wv.url).fragment
        return up.parse_qs(frag).get("tgWebAppData", [None])[0]
    finally:
        await client.disconnect()


async def run_all():
    res = {"ts": datetime.now().strftime("%Y-%m-%d %H:%M")}
    initdata = await get_initdata()
    res["initdata_ok"] = bool(initdata)
    if not initdata:
        res["error"] = "no initdata"
        print("GAGAL: tidak dapat initData")
        return res
    st, j = post("/auth?tid=5", initdata)
    user = j.get("user", {}) if isinstance(j, dict) else {}
    if not user:
        res["error"] = "auth gagal: " + json.dumps(j)[:300]
        print("GAGAL /auth")
        return res
    res["power_before"] = user.get("power")
    res["hashes_before"] = user.get("hashes")
    print("Power:", res["power_before"], "WATTS | Hash:", res["hashes_before"])
    if REF_UID:
        print("Link referral kamu: https://t.me/lifetime_energy_bot?start=" + str(REF_UID))
    if not user.get("welcome_bonus_claimed"):
        st2, j2 = post("/claim-welcome-bonus?tid=5", initdata)
        res["welcome_bonus"] = {"http": st2, "body": j2}
        print("Welcome bonus:", json.dumps(j2)[:200])
    st, j = post("/claim?tid=5", initdata)
    res["claim"] = {"http": st, "body": j}
    st, j = post("/auth?tid=5", initdata)
    user = j.get("user", {}) if isinstance(j, dict) else {}
    res["power"] = user.get("power")
    res["hashes"] = user.get("hashes")
    res["prod_ends_at"] = user.get("hashes_production_ends_at")
    import time as _t
    now = int(_t.time())
    ends = user.get("hashes_production_ends_at") or 0
    if ends <= now:
        st2, j2 = post("/start-production?tid=5", initdata)
        res["start_production"] = {"http": st2, "body": j2}
        print("Produksi dimulai (sesi 4 jam).")
    else:
        res["start_production"] = "sesi-masih-jalan"
        print("Produksi masih jalan sampai:", ends)
    print("Power akhir:", res["power"], "WATTS | Hash:", res["hashes"])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true")
    args = ap.parse_args()
    if args.auto:
        res = asyncio.run(run_all())
        os.makedirs("./logs", exist_ok=True)
        out = "./logs/lifetime_daily_%s.json" % datetime.now().strftime("%Y%m%d_%H%M")
        json.dump(res, open(out, "w"), ensure_ascii=False, indent=2)
        print("JSON:", out)
        return
    while True:
        print("\n=== LIFETIME ENERGY DAILY (1 akun) ===")
        print("[1] Jalankan daily")
        print("[2] Cek saldo")
        print("[3] Keluar")
        c = input("➤ PILIH MENU » ").strip()
        if c == "1":
            print(json.dumps(asyncio.run(run_all()), ensure_ascii=False, indent=2))
        elif c == "2":
            res = asyncio.run(run_all())
            print("POWER:", res.get("power"), "| HASH:", res.get("hashes"))
        elif c == "3":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
