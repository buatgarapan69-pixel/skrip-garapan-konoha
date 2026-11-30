#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LUMETRA (LMTR) — mining LMTR gratis di TON, 1 akun.
1 PERINTAH: python3 lumetra_umum.py [--auto]
Menu: [1] Jalankan daily  [2] Cek saldo  [3] Keluar. Cron: --auto.

Alur: /start @LUMETRAS_BOT -> ambil initData Mini App -> login API
-> klaim daily check-in (5 LMTR) + tugas visit gratis -> coba
mining/start -> baca saldo pool.

PERINGATAN JUJUR (hasil probe 30 Nov 2026):
- Mining & WD BUTUH verifikasi wallet 0,05 TON (server: 422
  "Verify your account before mining"). Skrip ini TIDAK membayar
  apa pun — kalau belum verifikasi, mining/start gagal dan itu
  dicatat, bukan error skrip.
- Min WD 500 LMTR (~$0,10), fee 70 LMTR. Harga live ~$0,000206.
- Token LMTR terverifikasi di Toncenter (jetton 9 desimal), tapi
  token ini sempat berlabel "Scam/Unverified" di wallet.
- Payout BELUM TERBUKTI. Grind gratis: check-in 5 LMTR/hari +
  tugas sosmed sekali klaim (~110 LMTR). Min WD butuh ~77 hari
  dari nol tanpa verifikasi.
- JANGAN bayar verifikasi sebelum ada bukti WD landing.

GRATIS saja: tanpa top-up, tanpa deposit, tanpa withdraw otomatis.
Output JSON: ./logs/lumetra_daily_YYYYMMDD_HHMM.json
"""
import argparse, asyncio, json, os, shutil, sys, urllib.request, urllib.error
from datetime import datetime
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (tanpa .session)
REF_UID = ""          # <-- isi: Telegram user ID akun UTAMA kamu (angka),
                      #     dipakai untuk link referral kamu sendiri.
                      #     Kosongkan kalau tidak mau pakai referral.
# =============================================================================
BOT = "LUMETRAS_BOT"
BASE = "https://api.lumetramine.com"
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")


def api(path, token=None, body=None, method=None):
    h = {"User-Agent": UA, "Accept": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    data = json.dumps(body).encode() if body is not None else None
    if data is not None:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=h,
                                 method=method or ("POST" if data is not None else "GET"))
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
    from telethon.tl.functions.messages import RequestAppWebViewRequest
    from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser
    import urllib.parse as up
    client = TelegramClient(SESSION_NAME, int(API_ID), str(API_HASH))
    await client.connect()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username)
        bot = await client.get_entity(BOT)
        await client.send_message(bot, "/start")
        await asyncio.sleep(5)
        r = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="app"),
            platform="android"))
        frag = up.urlparse(r.url).fragment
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
    st, j = api("/api/login", body={"init_data": initdata})
    token = j.get("data", {}).get("token") if isinstance(j, dict) else None
    res["login_http"] = st
    if not token:
        res["error"] = "no token: " + json.dumps(j)[:200]
        print("GAGAL login API")
        return res
    st, j = api("/api/bootstrap", token=token)
    data = j.get("data", {}) if isinstance(j, dict) else {}
    user = data.get("user", {})
    res["pool_before"] = user.get("pool_balance")
    res["verified"] = user.get("verified")
    print("Pool awal:", res["pool_before"], "LMTR | terverifikasi:", res["verified"])
    if REF_UID:
        print("Link referral kamu: https://t.me/LUMETRAS_BOT/App?startapp=ref_" + str(REF_UID))
    done = {}
    for t in data.get("tasks", []):
        if t.get("completed"):
            continue
        tid = t["id"]
        if t.get("type") == "holding":
            done[tid] = "skip-holding (butuh hold LMTR on-chain)"
            continue
        if t.get("validation") == "channel":
            api("/api/tasks/open", token=token, body={"task_id": tid})
            st2, j2 = api("/api/tasks/verify", token=token, body={"task_id": tid})
            if not (isinstance(j2, dict) and j2.get("data", {}).get("verified")):
                done[tid] = "verify-gagal (join channel dulu)"
                continue
        else:
            api("/api/tasks/open", token=token, body={"task_id": tid})
        st2, j2 = api("/api/tasks/claim", token=token, body={"task_id": tid})
        done[tid] = "diklaim" if (isinstance(j2, dict) and j2.get("code") == 1) else ("gagal: " + json.dumps(j2)[:120])
    res["tasks"] = done
    st, j = api("/api/mining/start", token=token, body={})
    res["mining_start"] = {"http": st, "body": j}
    if st == 422:
        print("Mining BLOKIR: butuh verifikasi wallet 0,05 TON (tidak dibayar skrip ini).")
    st, j = api("/api/bootstrap", token=token)
    user = j.get("data", {}).get("user", {}) if isinstance(j, dict) else {}
    res["pool_after"] = user.get("pool_balance")
    print("Pool akhir:", res["pool_after"], "LMTR | tugas:", json.dumps(done, ensure_ascii=False))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true")
    args = ap.parse_args()
    if args.auto:
        res = asyncio.run(run_all())
        os.makedirs("./logs", exist_ok=True)
        out = "./logs/lumetra_daily_%s.json" % datetime.now().strftime("%Y%m%d_%H%M")
        json.dump(res, open(out, "w"), ensure_ascii=False, indent=2)
        print("JSON:", out)
        return
    while True:
        print("\n=== LUMETRA DAILY (1 akun) ===")
        print("[1] Jalankan daily")
        print("[2] Cek saldo")
        print("[3] Keluar")
        c = input("➤ PILIH MENU » ").strip()
        if c == "1":
            print(json.dumps(asyncio.run(run_all()), ensure_ascii=False, indent=2))
        elif c == "2":
            res = asyncio.run(run_all())
            print("POOL:", res.get("pool_after"), "LMTR")
        elif c == "3":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
