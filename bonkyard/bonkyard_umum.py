#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BONKYARD MINER BOT — skrip umum (untuk dipakai orang lain, 1 akun).
Gali BONK gratis di Telegram Mini App: bonus daftar 15.000 BONK, mining
1.000 BONK/jam (sesi 8 jam), check-in harian, iklan 100 BONK, referral
10.000 BONK/teman. Min WD 50.000 BONK (~$0,10) ke wallet Solana, fee 0.
Tanpa deposit, tanpa wallet berisi dana, tanpa WD otomatis.

CARA PAKAI (Termux / VPS / PC):
  1. pip install telethon requests
  2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
  3. Isi bagian KONFIG di bawah (API_ID, API_HASH, REF_CODE = kode referral
     pengundang, mis. ref_xxxx — boleh kosong, kalau kosong daftar tanpa ref;
     SOL_WALLET = alamat Solana kamu untuk WD)
  4. Jalankan:  python3 bonkyard_umum.py
     - login pakai nomor HP Telegram kamu + kode yang dikirim Telegram
     - skrip /start bot, join 2 channel, daftar di Mini App, check-in,
       tonton 1 iklan contoh, lalu tampilkan saldo + link referral kamu
  5. Ulangi tiap 8 jam untuk klaim mining (collect) + check-in + iklan.

YANG DIDAPAT (hasil probe 1 Des 2026):
  - Daftar gratis, tanpa HP/OTP/deposit; welcome 15.000 BONK
  - Mining 1.000 BONK/jam, sesi 8 jam = 8.000 BONK per klaim
  - Check-in: 1.000 BONK hari ke-1, naik 1.000/hari s.d. 7.000
  - Iklan TBC: 100 BONK per tonton, limit 100x/hari
  - Referral: 10.000 BONK instan per teman + komisi 10%
  - Min WD live 50.000 BONK, fee 0, syarat: tonton 10 iklan + wallet
    Solana + approval admin

CATATAN JUJUR — BACA DULU:
  - PAYOUT BELUM TERBUKTI (1 Des 2026): WD pertama belum diajukan
    (saldo belum sampai min WD). WD butuh approval admin — belum tahu
    berapa lama dan apakah benar dibayar. Jangan harap uang cepat.
  - SATU AKUN PER JARINGAN: server menolak akun ke-2 dari IP/jaringan
    yang sama ("Only one account per phone and network is allowed",
    akun ke-2 kena "banned" di aplikasi). JANGAN multi-akun dari
    1 WiFi/IP yang sama — akun pertamamu aman, akun ke-2 diblokir.
  - Skrip ini TIDAK PERNAH deposit/top-up. JANGAN kirim dana ke siapa pun.
  - File sesi (bonkyard_umum.session) JANGAN dibagikan ke siapa pun.
  - Skrip ini TIDAK memakai referral siapa pun kecuali REF_CODE yang kamu isi.
"""

import asyncio
import json
import random
import time
import urllib.parse
import uuid

import requests
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0          # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""       # <-- isi: string dari https://my.telegram.org/apps
REF_CODE = ""       # <-- opsional: kode referral pengundang (mis. ref_xxxx)
SOL_WALLET = ""     # <-- isi: alamat wallet Solana kamu (untuk WD nanti)
# =============================================================================

BOT = "bonkyard_miner_bot"
BASE = "https://bonkyard-api.sultankhandoker357.workers.dev"
GATE = ("bonkyard_community", "bonkyard_miner_bot_payment")
SESSION = "bonkyard_umum.session"

MODELS = ["SM-A546B", "SM-S918B", "Pixel 7", "Pixel 8", "23049PCD8G",
          "CPH2451", "V2230", "RMX3741", "SM-A346E", "2210132G", "Pixel 7a"]


def make_ua():
    model = random.choice(MODELS)
    chrome = random.randint(118, 131)
    aver = random.choice(["13", "13", "14", "14", "12"])
    return ("Mozilla/5.0 (Linux; Android %s; %s) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/%d.0.0.0 Mobile Safari/537.36"
            % (aver, model, chrome))


class Api:
    def __init__(self, initdata):
        self.s = requests.Session()
        self.h = {"User-Agent": make_ua(),
                  "X-Device-Id": str(uuid.uuid4()),
                  "Content-Type": "application/json",
                  "Accept": "application/json",
                  "Origin": BASE, "Referer": BASE + "/",
                  "x-init-data": initdata, "x-tz-offset": "420"}

    def call(self, action, body=None):
        try:
            r = self.s.post(BASE + "/", headers=self.h,
                            json={"action": action, "device": str(uuid.uuid4()),
                                  **(body or {})}, timeout=30)
            try:
                return {"status": r.status_code, "body": r.json()}
            except Exception:
                return {"status": r.status_code, "body": r.text[:300]}
        except Exception as e:
            return {"status": None, "error": repr(e)[:200]}

    @staticmethod
    def data(resp):
        b = resp.get("body") or {}
        return b.get("data") or b

    def watch_ad(self):
        st = self.call("tbc.start")
        d = self.data(st)
        sid, link = d.get("session_id"), d.get("ad_link")
        if not link:
            return {"ok": False, "start": st}
        try:
            self.s.get(link, headers={"User-Agent": self.h["User-Agent"]},
                       timeout=25, allow_redirects=True)
        except Exception:
            pass
        for w in (5, 5, 8, 10, 10, 15, 15, 20, 30):
            time.sleep(w)
            dd = self.call("ad.status", {"session_id": sid})
            if self.data(dd).get("claimed"):
                return {"ok": True, "reward": (self.data(dd).get("reward") or {}).get("value")}
        return {"ok": False}


async def main():
    assert API_ID and API_HASH, "Isi dulu API_ID + API_HASH di bagian KONFIG"
    client = TelegramClient(SESSION, API_ID, API_HASH)
    await client.start()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username, flush=True)
        bot = await client.get_entity(BOT)
        for ch in GATE:
            try:
                await client(JoinChannelRequest(ch))
                print("Join:", ch, flush=True)
            except Exception as e:
                print("Join gagal", ch, repr(e)[:120], flush=True)
            await asyncio.sleep(2)
        start = "/start " + REF_CODE if REF_CODE else "/start"
        await client.send_message(bot, start)
        print("Terkirim:", start, flush=True)
        await asyncio.sleep(3)
        wv = await client(RequestAppWebViewRequest(
            peer=InputPeerUser(bot.id, bot.access_hash),
            app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash),
                                     short_name="app"),
            platform="android",
            start_param=REF_CODE if REF_CODE else None))
        frag = urllib.parse.urlparse(wv.url).fragment
        initdata = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
        assert initdata, "initData kosong — WebView gagal"
        api = Api(initdata)
        init = api.call("init")
        u = api.data(init).get("user") or {}
        print("Saldo:", u.get("balance"), "| Ref kamu:",
              u.get("ref_code"), "| Mining/jam:",
              (api.data(init).get("mining") or {}).get("rate_per_hour"), flush=True)
        if not u:
            print("INIT GAGAL:", json.dumps(init, ensure_ascii=False)[:500], flush=True)
            return
        print("Link referral kamu: https://t.me/%s?start=ref_%s"
              % (BOT, u.get("ref_code")), flush=True)
        ck = api.call("checkin")
        print("Check-in:", json.dumps(ck, ensure_ascii=False)[:300], flush=True)
        ad = api.watch_ad()
        print("Iklan 1x:", ad, flush=True)
        st = api.call("state")
        m = api.data(st).get("mining") or {}
        print("Mining: bisa klaim =", m.get("can_collect"),
              "| terkumpul =", m.get("amount"), "BONK", flush=True)
        if m.get("can_collect"):
            print("Collect:", json.dumps(api.call("collect"), ensure_ascii=False)[:300], flush=True)
        if SOL_WALLET:
            print("Set wallet:", json.dumps(
                api.call("wallet.set", {"address": SOL_WALLET}),
                ensure_ascii=False)[:300], flush=True)
        fin = api.call("state")
        print("Saldo akhir:", (api.data(fin).get("user") or {}).get("balance"), "BONK", flush=True)
        print("SELESAI. WD manual dari Mini App kalau saldo >= 50.000 BONK.", flush=True)
    finally:
        await client.disconnect()

asyncio.run(main())
