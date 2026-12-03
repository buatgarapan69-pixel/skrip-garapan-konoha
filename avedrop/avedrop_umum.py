#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AVEDROP (@AveDrop_Bot) — klaim harian, 1 akun.
Mini App di bigod.adveralink.online.
Per run: initData fresh via Telethon -> /checkin -> /spin ->
/vault/collect (profit stake harian) -> /me (saldo AVE + USDT) -> /vault.
Alur awal (sekali saja, dari menu): klaim welcome bonus 90,91 AVE
(POST /welcome/claim), lalu stake 18,2 AVE Starter (POST /vault/stake)
dapat 0,02 USDT/hari, lock 30 hari.
AVE HANYA bisa di-swap setelah stake selesai (lock 30 hari) — BUKAN instan.
USDT min WD 1 USDT (fee 5%), terverifikasi live dari API.
Payout BELUM TERBUKTI (per 4 Des 2026): belum ada WD yang landing.
Listing Desember (Solana + TON), tanggal belum ada.
SATU perintah: python3 avedrop_umum.py [--auto] (menu bernomor kalau tanpa argumen).
Cron saran: 1x/hari. Output JSON: avedrop_daily.json (di folder yang sama).
JANGAN hubungkan wallet berisi dana; jangan deposit/top-up apa pun.
"""
import asyncio, json, os, sys, urllib.parse as up, uuid
import requests
from telethon import TelegramClient
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ================= KONFIG — ISI DULU =================
API_ID = 0              # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""           # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (tanpa .session)
MY_TG_ID = 0            # <-- isi: Telegram user ID kamu (angka)
REF = ""                # <-- kode referral pengundang (contoh: r123456789), boleh kosong
# =====================================================

BOT = "AveDrop_Bot"
BASE = "https://bigod.adveralink.online"
OUT = "avedrop_daily.json"
STAKE_AMOUNT = "18.2"   # AVE Starter — lock 30 hari, 0,02 USDT/hari
UA = ("Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")


def device_id():
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "avedrop-" + SESSION_NAME))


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
            platform="android", start_param=REF or None))
        frag = up.urlparse(wv.url).fragment
        return me.id, up.parse_qs(frag).get("tgWebAppData", [None])[0]
    finally:
        await client.disconnect()


class Api:
    def __init__(self, initdata):
        self.initdata = initdata
        self.sess = requests.Session()

    def call(self, method, path, data=None):
        h = {"User-Agent": UA, "X-Device-Id": device_id(),
             "x-init-data": self.initdata, "Origin": BASE, "Referer": BASE + "/",
             "Accept": "application/json"}
        try:
            r = self.sess.request(method, BASE + "/api" + path, headers=h,
                                  json=data if data is not None else None, timeout=30)
            try:
                j = r.json()
            except Exception:
                j = r.text[:300]
            return {"status": r.status_code, "body": j}
        except Exception as e:
            return {"status": None, "error": "%s: %s" % (type(e).__name__, str(e)[:150])}


def run_once():
    try:
        tg_id, initdata = asyncio.run(get_initdata())
    except Exception as e:
        print("Gagal dapat initData:", repr(e)[:200])
        return
    if not initdata:
        print("initData kosong, berhenti.")
        return
    api = Api(initdata)
    res = {"tg_id": tg_id}
    res["checkin"] = api.call("POST", "/checkin", {})
    res["spin"] = api.call("POST", "/spin", {})
    res["collect"] = api.call("POST", "/vault/collect", {})
    me = api.call("GET", "/me")
    try:
        u = me["body"]["user"]
        res["balance_ave"] = u.get("balance")
        res["welcomeClaimed"] = u.get("welcomeClaimed")
    except Exception:
        res["me"] = me
    va = api.call("GET", "/vault")
    try:
        res["stake_position"] = va["body"].get("position")
    except Exception:
        res["vault"] = va
    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=2)
    print("DAILY DONE bal_ave=%s stake=%s" % (res.get("balance_ave"), res.get("stake_position")))
    print("SAVED", OUT)


def welcome_claim():
    try:
        tg_id, initdata = asyncio.run(get_initdata())
    except Exception as e:
        print("Gagal dapat initData:", repr(e)[:200])
        return
    if not initdata:
        print("initData kosong, berhenti.")
        return
    api = Api(initdata)
    r = api.call("POST", "/welcome/claim", {})
    print("WELCOME:", r)
    print("Kalau gagal, selesaikan dulu tugas awal di aplikasi "
          "(join channel @Avedropchannel + buka website), lalu coba lagi.")


def stake():
    print("Stake %s AVE Starter = 0,02 USDT/hari, LOCK 30 HARI." % STAKE_AMOUNT)
    print("AVE baru bisa di-swap setelah lock selesai. Lanjut? (y/n)")
    if input("> ").strip().lower() != "y":
        print("Batal.")
        return
    try:
        tg_id, initdata = asyncio.run(get_initdata())
    except Exception as e:
        print("Gagal dapat initData:", repr(e)[:200])
        return
    if not initdata:
        print("initData kosong, berhenti.")
        return
    api = Api(initdata)
    r = api.call("POST", "/vault/stake", {"amount": STAKE_AMOUNT})
    print("STAKE:", r)


def status():
    try:
        tg_id, initdata = asyncio.run(get_initdata())
    except Exception as e:
        print("Gagal dapat initData:", repr(e)[:200])
        return
    if not initdata:
        print("initData kosong, berhenti.")
        return
    api = Api(initdata)
    me = api.call("GET", "/me")
    va = api.call("GET", "/vault")
    print("ME:", me)
    print("VAULT:", va)


def menu():
    while True:
        print("\n=== AVEDROP — runner 1 akun ===")
        print("1. Klaim harian (check-in + spin + collect)")
        print("2. Klaim welcome bonus 90,91 AVE (sekali saja)")
        print("3. Stake 18,2 AVE Starter (lock 30 hari)")
        print("4. Status saldo")
        print("0. Keluar")
        p = input("Pilih: ").strip()
        if p == "1":
            run_once()
        elif p == "2":
            welcome_claim()
        elif p == "3":
            stake()
        elif p == "4":
            status()
        elif p == "0":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    if "--auto" in sys.argv:
        run_once()
    else:
        menu()
