#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HYPERPROP ($HPR) (@HyperPropBot) — skrip umum 1 akun.
Mining HPR otomatis 24/7 + check-in harian + misi gratis. Token $HPR (TON)
sudah listing di STON.fi.

CARA PAKAI:
  1. pip install telethon requests
  2. Isi API_ID & API_HASH di bawah (dari https://my.telegram.org, akun kamu sendiri)
  3. python3 hyperprop_umum.py  ->  pilih menu di dalam skrip
  4. Saat pertama jalan, Telethon minta nomor HP + kode OTP Telegram kamu
     (login sekali saja, session tersimpan di file hyperprop_umum.session).

YANG DILAKUKAN SKRIP (gratis, tanpa kirim dana):
  - /start bot + buka Mini App (initData Telegram kamu sendiri)
  - auth API -> check-in harian (20 HPR hari 1, naik sampai 300 di hari 30)
  - klaim misi gratis JOIN_CHANNEL (100 HPR, butuh join @Hyper_Prop dulu)
  - coba klaim mining (TIDAK BISA sebelum wallet terverifikasi — lihat bawah)

YANG TIDAK DILAKUKAN SKRIP (dan jangan dilakukan sembarangan):
  - TIDAK menghubungkan wallet, TIDAK membaca private key,
    TIDAK mengirim dana apa pun.
  - Klaim mining + WD BUTUH verifikasi wallet: kirim 0,05 TON ke treasury
    proyek (dari HP kamu, lewat Tonkeeper). JANGAN bayar sebelum ada bukti
    payout dari orang lain.
  - WD butuh saldo app minimal 6.000 HPR DAN hold minimal 1.500 HPR
    on-chain di wallet terverifikasi (+ fee WD 0,1 TON).
  - Min WD 6.000 HPR = sekitar 21 hari grind di Lv.1 (280 HPR/hari).

PERINGATAN:
  - JANGAN pakai banyak akun dari 1 IP — 1 akun = 1 IP, atau proxy
    residensial beda per akun. Skrip ini untuk 1 akun saja.
  - Token HPR likuiditasnya tipis (~$2.444, 29 holder saat probe 30 Nov 2026),
    harga bisa jatuh saat kamu jual. Angka $92 untuk 6.000 HPR itu nominal.
  - Payout BELUM TERBUKTI saat skrip ini ditulis (30 Nov 2026).
"""
import asyncio, json, sys, urllib.request, urllib.error, urllib.parse

API_ID = 0          # <-- ISI: api_id kamu dari https://my.telegram.org
API_HASH = ""       # <-- ISI: api_hash kamu dari https://my.telegram.org
SESSION_NAME = "hyperprop_umum"   # file session Telethon (dibuat otomatis)

BOT = "HyperPropBot"
BASE = "https://hyperprop-app-production-605fecfb.up.railway.app/api"
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"


def api_call(token, ep, body=None, method=None):
    url = BASE + "/" + ep
    data = json.dumps(body if body is not None else {}).encode() if (body is not None or method == "POST") else None
    headers = {"User-Agent": UA, "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method=method or ("POST" if data is not None else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {"error": "HTTP %s" % e.code}
    except Exception as e:
        return None, {"error": repr(e)[:200]}


async def get_initdata():
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestWebViewRequest
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username)
        bot = await client.get_entity(BOT)
        await client.send_message(bot, "/start")
        await asyncio.sleep(3)
        wv = await client(RequestWebViewRequest(
            peer=bot, bot=bot, platform="android", from_bot_menu=False,
            url="https://t.me/%s/app" % BOT))
        frag = urllib.parse.urlparse(wv.url).fragment
        return urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
    finally:
        await client.disconnect()


def login(initdata):
    st, j = api_call(None, "auth", body={"initData": initdata})
    if isinstance(j, dict) and j.get("token"):
        return j["token"]
    print("Auth gagal:", st, j)
    return None


async def daily():
    initdata = await get_initdata()
    if not initdata:
        print("GAGAL: initData tidak didapat.")
        return
    token = login(initdata)
    if not token:
        return
    st, j = api_call(token, "me")
    print("Saldo awal:", j.get("appBalance"), "HPR | tier:", (j.get("tier") or {}).get("name"),
          "| unclaimed:", round(j.get("unclaimedHpr") or 0, 2), "HPR | verified:", j.get("isVerified"))
    print("Link ref kamu:", j.get("inviteLink"))
    st, j = api_call(token, "streak/check-in", body={})
    print("Check-in:", j.get("amount") if st == 200 else j)
    st, j = api_call(token, "missions")
    if isinstance(j, dict):
        for m in j.get("missions", []):
            if m.get("code") == "JOIN_CHANNEL" and not m.get("completed"):
                st2, j2 = api_call(token, "missions/" + m["id"] + "/claim", body={})
                print("Misi join channel:", j2.get("amount") if st2 == 200 else j2)
    st, j = api_call(token, "mining/claim", body={})
    if st == 200:
        print("Klaim mining:", j)
    else:
        print("Klaim mining:", st, j.get("error"), "(butuh verifikasi wallet 0,05 TON)")
    st, j = api_call(token, "me")
    print("Saldo akhir:", j.get("appBalance"), "HPR | unclaimed:", round(j.get("unclaimedHpr") or 0, 2),
          "HPR | streak:", j.get("streakDay"))


async def check_only():
    initdata = await get_initdata()
    if not initdata:
        print("GAGAL: initData tidak didapat.")
        return
    token = login(initdata)
    if not token:
        return
    st, j = api_call(token, "me")
    print("Saldo:", j.get("appBalance"), "HPR | unclaimed:", round(j.get("unclaimedHpr") or 0, 2),
          "HPR | tier: Lv.", (j.get("tier") or {}).get("level"), (j.get("tier") or {}).get("name"),
          "| verified:", j.get("isVerified"), "| streak:", j.get("streakDay"))
    st, j = api_call(token, "network")
    print("Referral:", j.get("qualifiedFriends"), "qualified /",
          (j.get("qualifiedFriends") or 0) + (j.get("pendingFriends") or 0), "total",
          "| komisi:", j.get("totalCommission"), "HPR")
    print("Link ref kamu:", j.get("inviteLink"))


def menu():
    print("=" * 40)
    print("  HYPERPROP ($HPR) — SKRIP UMUM (1 AKUN)")
    print("=" * 40)
    print("[1] Jalankan daily (check-in + misi gratis + coba klaim mining)")
    print("[2] Cek saldo + referral saja")
    print("[3] Keluar")
    try:
        p = input("➤ PILIH MENU » ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nBatal.")
        return
    if p == "1":
        asyncio.run(daily())
    elif p == "2":
        asyncio.run(check_only())
    else:
        print("Keluar.")


if __name__ == "__main__":
    if not API_ID or not API_HASH:
        print("ISI DULU API_ID & API_HASH di dalam skrip (dari https://my.telegram.org).")
        sys.exit(1)
    menu()
