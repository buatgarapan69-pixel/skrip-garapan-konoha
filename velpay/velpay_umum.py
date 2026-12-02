#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VELPAY (@VelPayBot) - skrip umum 1 akun (SANITIZED, buat dibagikan).
Earn USDT gratis: tugas channel Telegram + nonton iklan + referral.
Min WD live $1.00 (BEP20, fee 30%), WD kebuka setelah 5 tugas selesai.
Payout TERBUKTI: WD user lain terverifikasi landing on-chain (BSC).

CARA PAKAI:
1. pip install telethon
2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
3. Isi KONFIG di bawah (API_ID, API_HASH, REF_CODE, WD_ADDR)
4. Jalankan: python3 velpay_umum.py klaim   (sekali sehari, mis. cron 07:00)
   atau: python3 velpay_umum.py            (menu interaktif)
   atau: python3 velpay_umum.py status     (cek saldo saja)

REF_CODE = kode referral KAMU SENDIRI (bukan punya orang lain).
  Buka bot @VelPayBot, buka Mini App, menu Friends - salin invite link kamu,
  ambil bagian setelah "startapp=" (contoh: ref0000000000).
  Kalau belum punya ref sendiri, kosongkan ("") - tetap bisa earn, cuma
  tanpa bonus referral.
WD_ADDR = alamat BEP20 KAMU (wallet USDT BSC kamu sendiri).
  JANGAN pakai alamat orang lain. WD TIDAK BISA dibatalkan.

GRATIS saja: tanpa deposit/top-up. Jangan bayar apa-apa ke bot ini.
Iklan: server rate-limit kalau terlalu cepat - skrip sudah pakai jeda 6 detik
+ retry 60 detik kalau kena 429. Jangan dipercepat.
"""
import asyncio
import json
import os
import sys
import urllib.parse
import urllib.request

from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ================= KONFIG - ISI PUNYA KAMU SENDIRI =================
API_ID = 0          # contoh: 12345678  (dari my.telegram.org/apps)
API_HASH = ""       # contoh: "abcdef1234567890abcdef1234567890"
REF_CODE = ""       # contoh: "ref0000000000" (startapp dari invite link kamu)
WD_ADDR = ""        # contoh: "0x0000000000000000000000000000000000000000"
SESSION_NAME = "velpay"   # nama file sesi lokal (velpay.session)
# ===================================================================

BOT = "VelPayBot"
BASE = "https://vel.naquinoxnowda.name.ng/"
OUT = "velpay_daily.json"


def api(method, path, body=None, token="", csrf=""):
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "X-Token": token,
    }
    if method != "GET":
        headers["X-CSRF"] = csrf
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": str(e)[:200]}
    except Exception as e:
        return 0, {"error": repr(e)[:300]}


def max_amt(micro):
    return (int(micro // 10000)) / 100.0


async def run(do_work):
    if not API_ID or not API_HASH:
        print("ISI DULU API_ID + API_HASH di bagian KONFIG (my.telegram.org/apps).")
        return
    if do_work and not WD_ADDR:
        print("ISI DULU WD_ADDR (alamat BEP20 kamu) kalau mau WD otomatis jalan.")
        print("Lanjut klaim tanpa WD dulu? (saldo tetap tersimpan di akun VelPay kamu)")
    client = TelegramClient(SESSION_NAME, int(API_ID), str(API_HASH))
    await client.connect()
    res = {}
    try:
        me = await client.get_me()
        print("Login sebagai:", me.username or me.id, flush=True)
        bot = await client.get_entity(BOT)
        r = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash),
                                     short_name="earn"),
            platform="android", start_param=REF_CODE))
        frag = urllib.parse.urlparse(r.url).fragment
        initdata = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
        if not initdata:
            print("Gagal ambil initData dari WebView.")
            return
        st, auth = api("POST", "api/auth.php", {"initData": initdata})
        if not auth.get("ok"):
            print("Auth gagal:", json.dumps(auth)[:200])
            return
        token, csrf = auth.get("token", ""), auth.get("csrf", "")
        st, m = api("GET", "api/me.php", token=token, csrf=csrf)
        u = m.get("user", {}) if isinstance(m, dict) else {}
        print("Saldo awal: main", u.get("main"), "| ads", u.get("ads"),
              "| tugas", u.get("tasks_done"), "| ref", u.get("referrals"),
              "| min WD", u.get("withdraw_min"), "| fee", u.get("withdraw_fee_pct"), "%", flush=True)
        res["before"] = {"main": u.get("main"), "ads": u.get("ads"),
                         "tasks_done": u.get("tasks_done"), "referrals": u.get("referrals")}
        if not do_work:
            return
        # tugas channel baru
        st, t = api("GET", "api/tasks.php", token=token, csrf=csrf)
        tasks = t.get("tasks", []) if isinstance(t, dict) else []
        ndone, nearn = 0, 0.0
        for task in tasks:
            if task.get("verify_type") != "channel" or task.get("status") == "done":
                continue
            url = task.get("url") or ""
            uname = url.rstrip("/").split("/")[-1].lstrip("@") if "t.me/" in url else None
            if uname:
                try:
                    ent = await client.get_entity(uname)
                    await client(JoinChannelRequest(ent))
                except Exception as e:
                    print("  join gagal", uname, repr(e)[:100])
            api("POST", "api/task-start.php", {"task_id": task["id"]}, token, csrf)
            await asyncio.sleep(16)
            st, c = api("POST", "api/task-check.php", {"task_id": task["id"]}, token, csrf)
            print("  tugas", task["id"], task.get("title"), "->", json.dumps(c)[:120], flush=True)
            if c.get("ok") and c.get("status") == "done":
                ndone += 1
                try:
                    nearn += float(str(c.get("reward", "$0")).replace("$", ""))
                except Exception:
                    pass
            await asyncio.sleep(1)
        res["tasks_new"] = ndone
        res["tasks_earned"] = round(nearn, 3)
        # iklan sampai cap harian (50 x $0.005 = $0.25/hari)
        ads_ok = 0
        for _ in range(50):
            ok_this = False
            for _attempt in range(4):
                st, a = api("POST", "api/ads-watch.php", {}, token, csrf)
                if a.get("ok"):
                    ads_ok += 1
                    ok_this = True
                    break
                if "Too many requests" in json.dumps(a):
                    print("  rate-limit iklan, tunggu 60 dtk...", flush=True)
                    await asyncio.sleep(60)
                    continue
                break
            if not ok_this:
                print("  stop iklan:", json.dumps(a)[:200], flush=True)
                break
            await asyncio.sleep(6)
        res["ads_ok"] = ads_ok
        print("Iklan hari ini:", ads_ok, "x $0.005", flush=True)
        # WD otomatis kalau memenuhi syarat
        st, m2 = api("GET", "api/me.php", token=token, csrf=csrf)
        u2 = m2.get("user", {}) if isinstance(m2, dict) else {}
        res["after"] = {"main": u2.get("main"), "ads": u2.get("ads"),
                        "tasks_done": u2.get("tasks_done")}
        print("Saldo akhir: main", u2.get("main"), "| ads", u2.get("ads"), flush=True)
        if not WD_ADDR:
            print("WD dilewati (WD_ADDR kosong).")
        else:
            try:
                min_wd = float(str(u2.get("withdraw_min", "$1.00")).replace("$", ""))
            except Exception:
                min_wd = 1.0
            try:
                min_tasks = int(u2.get("withdraw_min_tasks", 5))
            except Exception:
                min_tasks = 5
            wds = {}
            if (u2.get("tasks_done") or 0) >= min_tasks:
                for wallet, micro in (("main", u2.get("main_micro", 0)),
                                     ("ads", u2.get("ads_micro", 0))):
                    amt = max_amt(micro or 0)
                    if amt >= min_wd:
                        st, w = api("POST", "api/withdraw.php",
                                    {"wallet": wallet, "amount": "%.2f" % amt,
                                     "network": "BEP20", "address": WD_ADDR},
                                    token, csrf)
                        print("WD", wallet, amt, "->", json.dumps(w)[:200], flush=True)
                        wds[wallet] = {"status": st, "data": w}
            res["wd"] = wds
    finally:
        await client.disconnect()
    with open(OUT, "w") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print("JSON:", OUT)


def menu():
    print("VELPAY - runner harian (menu)")
    print("1. Klaim harian (tugas baru + iklan 50 + WD otomatis)")
    print("2. Status saldo saja")
    print("0. Keluar")
    p = input("Pilih [0-2]: ").strip()
    if p == "1":
        asyncio.run(run(True))
    elif p == "2":
        asyncio.run(run(False))
    else:
        print("Batal.")


if __name__ == "__main__":
    arg = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
    if arg == "klaim":
        asyncio.run(run(True))
    elif arg == "status":
        asyncio.run(run(False))
    else:
        menu()
