#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OCEANLABSAI (@OceanLabsAI_bot) — klaim starter deal gratis, WD instan USDT BEP20.
1 PERINTAH: python3 oceanlabs_umum.py
Menu bernomor di dalam skrip. Tanpa proxy = jalan direct (opsional: isi PROXY di bawah).

CARA KERJA (gratis, tanpa top-up/deposit):
- /start pakai link referral, join channel @OceanLabs_EN.
- Klaim starter deal di Mini App (oceanlabs.biz): profit ~0.021-0.024 USDT, SEKALI klaim.
- WD instan ke alamat BEP20 kamu (mode auto, tanpa fee deposit).
- TIDAK ADA klaim harian: /api/daily-deals = deals_per_day 0, claimable 0.
  Setelah starter diklaim + WD, garapan ini SELESAI buat akun itu.
- Bot menawarkan investasi ("hingga 10% profit/hari") — itu UPSELL, TIDAK
  dibutuhkan dan TIDAK dipromosikan di sini. Jangan top-up.

Payout TERBUKTI (30 Nov 2026): WD 0.024 USDT landing on-chain (BSC),
tx 0x2073e1d7...48ade, block 136473727. Fleet 27 akun: 27/27 WD sukses,
total ~$0,65. BUKTI BUKAN JANJI — tapi starter cuma sekali, jangan harap
penghasilan berulang dari garapan ini.

WD butuh captcha slider: skrip mengambil token + target dari
/api/withdraws/captcha lalu mengirim gerakan slider (samples) ke
/api/withdraws/usdt/create. Kalau captcha gagal, ulangi menu [02].

Output JSON: ./logs/oceanlabs_umum_YYYYMMDD_HHMM.json
"""
import asyncio, json, math, os, random, re, shutil, sys, time, urllib.request, urllib.error, uuid, http.cookiejar
import urllib.parse as up
from datetime import datetime

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "akun1"  # <-- isi: nama file session Telethon kamu (tanpa .session),
                        #     taruh di ./sessions/akun1.session
REF_UID = "123456789"   # <-- isi: Telegram user ID kamu (angka) — untuk link referral
WALLET_BEP20 = ""       # <-- isi: alamat BEP20 (0x...) kamu untuk terima USDT
# Proxy opsional (kosongkan = direct). Kalau pakai AeonProxy, isi user+pass
# (tanpa -sid-, skrip yang menambahkan sesi sendiri):
PROXY_USER = os.environ.get("AEONPROXY_USER", "")
PROXY_PASS = os.environ.get("AEONPROXY_PASS", "")
PROXY_TIME = 1800
# ==============================================================================

BOT = "OceanLabsAI_bot"
BASE = "https://oceanlabs.biz"
CHANNEL = "OceanLabs_EN"
LOGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(LOGDIR, exist_ok=True)

UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
DEVICE_ID = str(uuid.uuid5(uuid.NAMESPACE_URL, "oceanlabs:" + SESSION_NAME.lower()))

RED = "\033[91m"; YEL = "\033[93m"; GRN = "\033[92m"; BLU = "\033[96m"; WHT = "\033[97m"; RST = "\033[0m"


def log(msg, color=WHT):
    print(color + msg + RST, flush=True)


class Api:
    def __init__(self):
        self.ua = UA
        handlers = []
        if PROXY_USER and PROXY_PASS:
            px = "http://%s:%s@gate.aeonproxy.com:7000" % (PROXY_USER, PROXY_PASS)
            handlers.append(urllib.request.ProxyHandler({"http": px, "https": px}))
        cj = http.cookiejar.CookieJar()
        handlers.append(urllib.request.HTTPCookieProcessor(cj))
        self.opener = urllib.request.build_opener(*handlers)

    def call(self, ep, body=None, method=None, retry=4):
        data = json.dumps(body).encode() if body is not None else None
        last = (None, {"error": "no attempt"})
        for attempt in range(retry):
            req = urllib.request.Request(BASE + ep, data=data,
                headers={"Content-Type": "application/json", "User-Agent": self.ua,
                         "X-Device-Id": DEVICE_ID, "Origin": BASE, "Referer": BASE + "/"},
                method=method or ("POST" if data is not None else "GET"))
            try:
                with self.opener.open(req, timeout=30) as r:
                    return r.status, json.load(r)
            except urllib.error.HTTPError as e:
                try:
                    last = (e.code, json.load(e))
                except Exception:
                    last = (e.code, {"raw": e.read()[:300].decode(errors="ignore")})
                if e.code in (429, 403, 502, 503) and attempt < retry - 1:
                    time.sleep(15 + attempt * 10)
                    continue
                return last
            except Exception as e:
                last = (None, {"error": repr(e)[:300]})
                if attempt < retry - 1:
                    time.sleep(15)
                    continue
                return last
        return last


def make_samples(target):
    rng = random.Random()
    n = rng.randint(22, 30)
    total_ms = rng.randint(600, 900)
    t0 = int(time.time() * 1000)
    samples = []
    for i in range(n):
        p = i / (n - 1)
        ease = 1 - (1 - p) ** 2
        x = round(target * ease + rng.uniform(-0.6, 0.6), 2)
        y = round(24 + rng.uniform(-3, 3), 2)
        samples.append({"t": t0 + int(total_ms * p), "x": max(0.0, x), "y": y})
    samples[-1]["x"] = float(target)
    return samples


def save(data):
    fn = os.path.join(LOGDIR, "oceanlabs_umum_%s.json" % datetime.now().strftime("%Y%m%d_%H%M"))
    json.dump(data, open(fn, "w"), ensure_ascii=False, indent=2)
    return fn


async def get_initdata():
    """Telethon: /start ref, buka WebView, ambil initData, join channel."""
    from telethon import TelegramClient
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.tl.functions.messages import RequestWebViewRequest
    src = os.path.join("sessions", SESSION_NAME + ".session")
    if not os.path.exists(src):
        log("Session tidak ketemu: %s — taruh file .session di ./sessions/" % src, RED)
        return None
    tmp = "/tmp/ol_umum_%s.session" % SESSION_NAME.lower()
    shutil.copy(src, tmp)
    client = TelegramClient(tmp, int(API_ID), str(API_HASH))
    res = {}
    try:
        await client.connect()
        me = await client.get_me()
        res["tg_id"] = me.id
        log("Login: %s (@%s)" % (me.id, me.username), GRN)
        bot = await client.get_entity(BOT)
        await client.send_message(bot, "/start ref_%s" % REF_UID)
        await asyncio.sleep(3)
        wv = await client(RequestWebViewRequest(
            peer=bot, bot=bot, platform="android", from_bot_menu=False,
            url="https://oceanlabs.biz/"))
        frag = up.urlparse(wv.url).fragment
        initdata = up.parse_qs(frag).get("tgWebAppData", [None])[0]
        res["webview_ok"] = bool(initdata)
        res["initdata"] = initdata
        try:
            ch = await client.get_entity(CHANNEL)
            await client(JoinChannelRequest(ch))
            res["join_channel"] = "joined"
        except Exception as e:
            res["join_channel"] = "ERR:" + repr(e)[:120]
    finally:
        await client.disconnect()
        for suf in ("", "-journal"):
            try:
                os.remove(tmp + suf)
            except Exception:
                pass
    return res


def bootstrap(api, initdata):
    body = {"initData": initdata, "platform": "android", "referrer": "ref_%s" % REF_UID,
            "timezone_offset_minutes": -420, "language_code": "en",
            "device_data": {"user_agent": UA, "language": "en", "platform": "Android",
                            "screen_width": 1080, "screen_height": 2400,
                            "timezone": "Asia/Jakarta", "tg_platform": "android", "chat_instance": ""},
            "registration_duration_ms": 1500 + random.randint(0, 2500)}
    return api.call("/api/bootstrap", body)


def daftar_klaim():
    log("\n[01] Daftar + join channel + klaim starter deal ...", BLU)
    r = asyncio.run(get_initdata())
    if not r or not r.get("initdata"):
        log("GAGAL: initData tidak didapat (WebView gagal).", RED)
        return
    api = Api()
    st, j = bootstrap(api, r["initdata"])
    u = (j.get("user") or {}) if isinstance(j, dict) else {}
    log("Bootstrap: HTTP %s | referrer=%s | banned=%s" % (st, u.get("referrer_telegram_id"), u.get("is_banned")), GRN if st == 200 else YEL)
    time.sleep(5)
    st, j = api.call("/api/channel/confirm", method="GET")
    log("Channel confirm: HTTP %s | %s" % (st, json.dumps(j, ensure_ascii=False)[:200]), GRN if st == 200 else YEL)
    time.sleep(5)
    st, j = api.call("/api/starter-deal/claim", {"initData": r["initdata"]})
    log("Starter claim: HTTP %s | %s" % (st, json.dumps(j, ensure_ascii=False)[:300]), GRN if st == 200 else YEL)
    time.sleep(5)
    st, j = api.call("/api/mining/state", method="GET")
    u = (j.get("user") or {}) if isinstance(j, dict) else {}
    log("Withdrawable sekarang: %s USDT" % u.get("withdrawable_usdt"), GRN)
    fn = save({"aksi": "daftar_klaim", "join": r.get("join_channel"), "state": j})
    log("Bukti tersimpan: %s" % fn, BLU)


def withdraw():
    if not WALLET_BEP20:
        log("Isi dulu WALLET_BEP20 di dalam skrip.", RED)
        return
    log("\n[02] WD starter ke BEP20 ...", BLU)
    r = asyncio.run(get_initdata())
    if not r or not r.get("initdata"):
        log("GAGAL: initData tidak didapat.", RED)
        return
    api = Api()
    st, j = bootstrap(api, r["initdata"])
    time.sleep(5)
    st, j = api.call("/api/mining/state", method="GET")
    u = (j.get("user") or {}) if isinstance(j, dict) else {}
    amount = u.get("withdrawable_usdt") or 0
    log("Withdrawable: %s USDT" % amount, GRN)
    if not amount or amount <= 0:
        log("Belum ada saldo WD — klaim starter dulu (menu [01]).", YEL)
        return
    time.sleep(5)
    st, cap = api.call("/api/withdraws/captcha", {}, "POST")
    if st != 200 or not cap.get("token"):
        log("Captcha gagal: HTTP %s %s" % (st, json.dumps(cap)[:200]), RED)
        return
    target = float(cap.get("target") or 40)
    samples = make_samples(target)
    time.sleep(1)
    body = {"amount": amount, "wallet": WALLET_BEP20, "network": "bep20",
            "captcha_token": cap["token"], "offset": target, "samples": samples}
    st, j = api.call("/api/withdraws/usdt/create", body, "POST")
    w = (j.get("withdraw") or {}) if isinstance(j, dict) else {}
    log("WD: HTTP %s | status=%s | amount=%s | txid=%s" % (st, w.get("status"), w.get("amount"), w.get("txid")), GRN if w.get("status") == "completed" else YEL)
    if w.get("txid"):
        log("Cek di BSCScan: https://bscscan.com/tx/%s" % w["txid"], BLU)
    fn = save({"aksi": "withdraw", "withdraw": j})
    log("Bukti tersimpan: %s" % fn, BLU)


def cek_status():
    log("\n[03] Cek saldo / status ...", BLU)
    r = asyncio.run(get_initdata())
    if not r or not r.get("initdata"):
        log("GAGAL: initData tidak didapat.", RED)
        return
    api = Api()
    st, j = bootstrap(api, r["initdata"])
    time.sleep(3)
    st, j = api.call("/api/mining/state", method="GET")
    u = (j.get("user") or {}) if isinstance(j, dict) else {}
    log("Saldo USDT: %s | withdrawable: %s | banned: %s | WD locked: %s" % (
        u.get("usdt_balance"), u.get("withdrawable_usdt"), u.get("is_banned"), u.get("is_withdraw_locked")), GRN)
    st, j = api.call("/api/daily-deals", method="GET")
    log("Daily deals: %s" % json.dumps(j, ensure_ascii=False)[:300], BLU)
    log("(deals_per_day 0 = tidak ada klaim harian, starter cuma sekali)", YEL)


def menu():
    if not API_ID or not API_HASH:
        log("ISI DULU API_ID + API_HASH di dalam skrip (https://my.telegram.org/apps).", RED)
        return
    while True:
        print("")
        print(RED + "☠ OCEANLABSAI — STARTER GRATIS, WD INSTAN ☠" + RST)
        print("[01] Daftar + join channel + klaim starter deal")
        print("[02] WD starter ke BEP20 (butuh captcha slider)")
        print("[03] Cek saldo / status / daily-deals")
        print("[04] Keluar")
        p = input("➤ PILIH MENU » ").strip()
        if p in ("1", "01"):
            daftar_klaim()
        elif p in ("2", "02"):
            withdraw()
        elif p in ("3", "03"):
            cek_status()
        elif p in ("4", "04"):
            log("Keluar.", BLU)
            break
        else:
            log("Pilihan tidak dikenal.", YEL)


if __name__ == "__main__":
    menu()
