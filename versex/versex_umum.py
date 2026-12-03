#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VERSEX MINNER / EGG EMPIRE - runner harian 1 AKUN (sanitized, untuk dibagikan).
Mini App: Egg Empire (Mini Empire tid=3) via @egg_empire_gram_bot.
SATU perintah: python3 versex_umum.py [--auto] (menu bernomor kalau tanpa argumen).
--auto: klaim EGGS + dadu harian + start-production (sesi 6 jam); coba WD otomatis
kalau saldo >= 500.000 EGGS (min swap = 0,05 GRAM) ke WALLET_TON kamu.
Tanpa deposit/top-up. Isi dulu API_ID, API_HASH, SESSION_NAME, WALLET_TON.
Daftar manual dulu di Telegram: /start ke @egg_empire_gram_bot (pakai link ref
temanmu kalau ada), join 2 channel, start bot gate yang tertera di pesan,
klik Verify sampai muncul 'Your farm is waiting for you', baru buka aplikasinya.
"""
import asyncio, json, sys, time, urllib.parse, urllib.request
from pathlib import Path

# ---- ISI SENDIRI ----
API_ID = 0  # int, dari https://my.telegram.org
API_HASH = ""  # dari https://my.telegram.org
SESSION_NAME = "nama_sesi_kamu"  # file sesi Telethon (tanpa .session)
WALLET_TON = ""  # alamat TON kamu (EQ.../UQ...), untuk WD
# ---- AKHIR ISI SENDIRI ----

BASE = "https://app.miniempire.app/miniapp"
TID = 3
EGG_APP = "https://app.miniempire.app/miniapp/index.html?tid=3&lang=en"
MIN_SWAP = 500000
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
INIT_FILE = Path(__file__).with_name("versex_initdata.txt")


def api(path, body):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": UA}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return {"status": r.status, "body": json.load(r)}
    except Exception as e:
        return {"status": getattr(e, "code", None), "error": "%s: %s" % (type(e).__name__, str(e)[:200])}


def refresh_initdata():
    """Minta initData segar via Telethon webview (butuh API_ID/API_HASH + sesi login)."""
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestWebViewRequest

    async def _get():
        client = TelegramClient(SESSION_NAME, int(API_ID), str(API_HASH))
        await client.connect()
        try:
            egg = await client.get_entity("egg_empire_gram_bot")
            wv = await client(RequestWebViewRequest(peer=egg, bot=egg, platform="android", url=EGG_APP))
            frag = urllib.parse.urlparse(wv.url).fragment
            return urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
        finally:
            await client.disconnect()
    init = asyncio.run(_get())
    if init:
        INIT_FILE.write_text(init)
    return init


def load_init():
    if INIT_FILE.exists():
        return INIT_FILE.read_text().strip()
    return refresh_initdata()


def auth(init):
    r = api("/auth?tid=3", {"initData": init, "tid": TID})
    body = r.get("body") or {}
    if r.get("status") == 200 and body.get("ok"):
        return body.get("user", {}), None
    return None, r


def run_once():
    init = load_init()
    user, err = auth(init)
    if user is None:
        init = refresh_initdata()
        user, err = auth(init)
    if user is None:
        print("Auth gagal:", json.dumps(err)[:300])
        return
    print("Power: %s | EGGS: %s | Saldo: %s | Refs: %s valid %s" % (
        user.get("power"), user.get("hashes"), user.get("balance"),
        user.get("referral_count"), user.get("valid_refs")))
    c = api("/claim?tid=3", {"initData": init, "tid": TID})
    print("Klaim:", json.dumps(c.get("body") or c)[:200])
    for ep in ("/tasks/ad-roll", "/tasks/ad-roll2"):
        d = api(ep + "?tid=3", {"initData": init, "tid": TID})
        print("Dadu %s:" % ep, json.dumps(d.get("body") or d)[:200])
    s = api("/start-production?tid=3", {"initData": init, "tid": TID})
    print("Produksi:", json.dumps(s.get("body") or s)[:200])
    user2, _ = auth(init)
    if user2:
        print("Sesudah: power=%s EGGS=%s" % (user2.get("power"), user2.get("hashes")))
        if (user2.get("hashes") or 0) >= MIN_SWAP and WALLET_TON:
            w = api("/withdraw?tid=3", {"initData": init, "tid": TID,
                                        "wallet_address": WALLET_TON, "memo": ""})
            print("WD:", json.dumps(w.get("body") or w)[:300])
        elif (user2.get("hashes") or 0) < MIN_SWAP:
            print("WD: belum sampai min %d EGGS" % MIN_SWAP)


def status():
    init = load_init()
    user, err = auth(init)
    if user is None:
        init = refresh_initdata()
        user, err = auth(init)
    if user is None:
        print("Auth gagal:", json.dumps(err)[:300])
        return
    print("Power=%s EGGS=%s Saldo=%s Refs=%s Valid=%s Invalid=%s PowerRefs=%s ProdEnds=%s" % (
        user.get("power"), user.get("hashes"), user.get("balance"), user.get("referral_count"),
        user.get("valid_refs"), user.get("invalid_refs"), user.get("power_from_refs"),
        user.get("hashes_production_ends_at")))


def menu():
    while True:
        print("\n=== VERSEX / EGG EMPIRE (tid 3) ===")
        print("1. Klaim + dadu + produksi")
        print("2. Status")
        print("0. Keluar")
        p = input("Pilih: ").strip()
        if p == "1":
            run_once()
        elif p == "2":
            status()
        elif p == "0":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    if not API_ID or not API_HASH or not WALLET_TON:
        print("ISI DULU API_ID, API_HASH, WALLET_TON di bagian atas skrip.")
    if "--auto" in sys.argv:
        run_once()
    elif len(sys.argv) > 1 and sys.argv[1] == "status":
        status()
    else:
        menu()
