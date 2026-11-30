#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MINER XREALM (GRAM) — mining GRAM gratis, klaim tiap jam, 1 akun.
1 PERINTAH: python3 xrealm_umum.py [--auto]
Menu: [1] Jalankan daily  [2] Cek saldo  [3] Keluar. Cron: --auto.

Alur: /start @MinerXRealmBot -> ambil initData Mini App
(webview startapp=ref_...) -> /api/user -> mine/claim (kalau siklus
1 jam selesai) else mine/start -> game harian (streak/spin/chest/
dice/plinko/giftpick/checkin) -> baca saldo akhir.

PERINGATAN JUJUR (hasil probe 30 Nov 2026):
- Game harian BISA diklaim via API tanpa nonton iklan.
- Min WD 0,1 GRAM (fee 5%), 1.000 koin = 0,01 GRAM.
- WD BUTUH 1 referral AKTIF + 20 iklan ditonton/hari.
  Referral aktif = referral yang nonton 10 iklan + join channel.
  Iklan TIDAK bisa ditonton via API (butuh SDK iklan beneran),
  jadi WD masih TERKENDALA sampai iklan ditonton manual.
- Milestone referral (10 ref = 3.000 koin) juga butuh ref AKTIF.
- Payout BELUM TERBUKTI. Jangan deposit (min deposit 2 GRAM,
  tidak dibutuhkan untuk mining gratis).

GRATIS saja: tanpa top-up, tanpa deposit, tanpa withdraw otomatis.
Output JSON: ./logs/xrealm_daily_YYYYMMDD_HHMM.json
"""
import argparse, asyncio, json, os, random, sys, urllib.request, urllib.error, uuid
from datetime import datetime
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (tanpa .session)
REF_UID = ""          # <-- isi: Telegram user ID akun UTAMA kamu (angka),
                      #     dipakai untuk link referral kamu sendiri.
                      #     Kosongkan kalau tidak mau pakai referral.
# =============================================================================
BOT = "MinerXRealmBot"
BASE = "https://minerxrealm.zekobusiness0.workers.dev"
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
GAMES = [
    ("streak", "/api/streak/claim", {}),
    ("spin", "/api/spin/claim", {}),
    ("chest", "/api/chest/claim", {}),
    ("dice", "/api/dice/claim", {}),
    ("plinko", "/api/plinko/claim", {}),
    ("giftpick", "/api/giftpick/claim", {}),
    ("checkin2", "/api/checkin/claim", {"task": 2}),
]


def make_device_id():
    # Device ID acak per instalasi (UUID) — server melacak device_id.
    # Jangan pakai device_id yang sama untuk banyak akun.
    return str(uuid.uuid4())


def api(path, initdata, device_id, extra=None):
    h = {"User-Agent": UA, "Accept": "application/json",
         "Content-Type": "application/json", "X-Device-Id": device_id}
    body = {"initData": initdata}
    if extra:
        body.update(extra)
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                 headers=h, method="POST")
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
        bot = await client.get_entity(BOT)
        startapp = "ref_" + str(REF_UID) if REF_UID else "ref_0"
        await client.send_message(bot, "/start")
        await asyncio.sleep(5)
        wv = await client(RequestWebViewRequest(
            peer=bot, bot=bot, platform="android", from_bot_menu=False,
            url="https://t.me/%s/app?startapp=%s" % (BOT, startapp)))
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
    device_id = make_device_id()
    st, j = api("/api/user", initdata, device_id)
    user = j.get("user", {}) if isinstance(j, dict) else {}
    if not user:
        res["error"] = "user kosong: " + json.dumps(j)[:200]
        print("GAGAL baca /api/user")
        return res
    res["coins_before"] = user.get("coins")
    res["gram_before"] = user.get("gram")
    print("Saldo awal:", res["coins_before"], "koin,", res["gram_before"], "GRAM")
    st, j = api("/api/mine/claim", initdata, device_id)
    res["mine_claim"] = {"http": st, "body": j}
    if isinstance(j, dict) and j.get("error") == "cycle_not_finished":
        st, j = api("/api/mine/start", initdata, device_id)
        res["mine_start"] = {"http": st, "body": j}
        print("Mining dimulai (siklus 1 jam).")
    elif isinstance(j, dict) and not j.get("error"):
        print("Mining diklaim:", json.dumps(j)[:200])
        st, j2 = api("/api/mine/start", initdata, device_id)
        res["mine_start"] = {"http": st, "body": j2}
    games = {}
    for name, path, extra in GAMES:
        st2, j2 = api(path, initdata, device_id, extra)
        games[name] = {"http": st2, "body": j2}
    res["games"] = games
    st, j = api("/api/user", initdata, device_id)
    user = j.get("user", {}) if isinstance(j, dict) else {}
    res["coins"] = user.get("coins")
    res["gram"] = user.get("gram")
    res["invites"] = user.get("invites_count")
    res["active_refs"] = user.get("active_referrals_count")
    print("Saldo akhir:", res["coins"], "koin,", res["gram"], "GRAM | referral:",
          res["invites"], "aktif:", res["active_refs"])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true")
    args = ap.parse_args()
    if args.auto:
        res = asyncio.run(run_all())
        os.makedirs("./logs", exist_ok=True)
        out = "./logs/xrealm_daily_%s.json" % datetime.now().strftime("%Y%m%d_%H%M")
        json.dump(res, open(out, "w"), ensure_ascii=False, indent=2)
        print("JSON:", out)
        return
    while True:
        print("\n=== MINER XREALM DAILY (1 akun) ===")
        print("[1] Jalankan daily")
        print("[2] Cek saldo")
        print("[3] Keluar")
        c = input("➤ PILIH MENU » ").strip()
        if c == "1":
            print(json.dumps(asyncio.run(run_all()), ensure_ascii=False, indent=2))
        elif c == "2":
            res = asyncio.run(run_all())
            print("KOiN:", res.get("coins"), "| GRAM:", res.get("gram"))
        elif c == "3":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
