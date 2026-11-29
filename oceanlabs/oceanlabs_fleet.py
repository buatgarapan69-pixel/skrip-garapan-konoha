#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OCEANLABSAI fleet — banyak akun sekaligus, klaim starter + WD instan.
Jalankan: python3 oceanlabs_fleet.py
Semua session Telethon di ./sessions/ (kecuali akun utama) ikut fleet.
Per akun: /start ref_UID, WebView initData, join @OceanLabs_EN, bootstrap,
channel/confirm, starter-deal/claim (~0.021-0.024 USDT), captcha slider, WD
ke BEP20. GRATIS saja: tanpa top-up/deposit. WD = 1x per akun (starter
cuma sekali klaim, tidak ada klaim harian).
Proxy opsional: isi AEONPROXY_USER + AEONPROXY_PASS (env) — tiap akun pakai
sesi proxy sendiri (-sid-<akun>). Kosong = direct.
Fakerandom UA + device ID UUID5 per akun di semua request API.

Payout TERBUKTI (30 Nov 2026): WD 0.024 USDT landing on-chain (BSC),
tx 0x2073e1d7...48ade, block 136473727; fleet 27/27 WD sukses, ~$0,65.
Output JSON: ./logs/oceanlabs_fleet_YYYYMMDD_HHMM.json
"""
import asyncio, json, os, random, re, shutil, sys, time, urllib.request, urllib.error, uuid, http.cookiejar
import urllib.parse as up
from datetime import datetime

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
REF_UID = "123456789"   # <-- isi: Telegram user ID akun UTAMA kamu (angka)
WALLET_BEP20 = ""       # <-- isi: alamat BEP20 (0x...) kamu untuk terima USDT
# Proxy opsional (env; kosong = direct):
PROXY_USER = os.environ.get("AEONPROXY_USER", "")
PROXY_PASS = os.environ.get("AEONPROXY_PASS", "")
PROXY_TIME = 1800
SEM = 3               # akun paralel
SLEEP = 10            # jeda antar langkah API (detik)
SESSION_DIR = "sessions"  # folder berisi *.session (nama file = nama akun)
# ==============================================================================

BOT = "OceanLabsAI_bot"
BASE = "https://oceanlabs.biz"
CHANNEL = "OceanLabs_EN"
LOGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(LOGDIR, exist_ok=True)

ANDROID_MODELS = ["SM-A546B", "SM-S918B", "Pixel 7", "Pixel 8", "23049PCD8G",
                  "CPH2451", "V2230", "RMX3741", "SM-A346E", "2210132G", "Pixel 7a", "SM-A536B"]
DEVICES = [("Samsung SM-A546B", "Android 14", "11.2.1"), ("Samsung SM-S918B", "Android 14", "11.2.1"),
           ("Xiaomi 23049PCD8G", "Android 13", "11.1.0"), ("Google Pixel 7", "Android 14", "11.2.1"),
           ("Google Pixel 8", "Android 14", "11.2.1"), ("OPPO CPH2451", "Android 13", "11.1.0"),
           ("vivo V2230", "Android 13", "11.1.0"), ("Realme RMX3741", "Android 14", "11.2.1"),
           ("Samsung SM-A346E", "Android 13", "11.1.0"), ("Xiaomi 2210132G", "Android 12", "11.0.0")]


def make_ua(acct):
    rng = random.Random("oceanlabs-ua-" + acct)
    model = rng.choice(ANDROID_MODELS)
    aver = rng.choice(["13", "13", "14", "14", "12"])
    chrome = rng.randint(118, 131)
    return ("Mozilla/5.0 (Linux; Android %s; %s) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/%s.0.0.0 Mobile Safari/537.36" % (aver, model, chrome))


def make_device_id(acct):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "oceanlabs:" + acct.lower()))


class Api:
    def __init__(self, acct, proxy_sid=None):
        self.ua = make_ua(acct)
        self.dev = make_device_id(acct)
        handlers = []
        if PROXY_USER and PROXY_PASS and proxy_sid:
            px = "http://%s-sid-%s-time-%s:%s@gate.aeonproxy.com:7000" % (
                PROXY_USER, proxy_sid, PROXY_TIME, PROXY_PASS)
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
                         "X-Device-Id": self.dev, "Origin": BASE, "Referer": BASE + "/"},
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


async def run_account(acct, sem):
    from telethon import TelegramClient
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.tl.functions.messages import RequestWebViewRequest
    res = {"account": acct}
    src = os.path.join(SESSION_DIR, acct + ".session")
    tmp = "/tmp/ol_fl_%s.session" % acct.lower()
    async with sem:
        try:
            shutil.copy(src, tmp)
            rng = random.Random(acct)
            model, sysver, appver = rng.choice(DEVICES)
            kwargs = {"device_model": model, "system_version": sysver, "app_version": appver}
            if PROXY_USER and PROXY_PASS:
                from python_socks import ProxyType
                proxy_user = "%s-sid-ol%s-time-%s" % (PROXY_USER, acct.lower(), PROXY_TIME)
                kwargs["proxy"] = (ProxyType.SOCKS5, "gate.aeonproxy.com", 7001, True, proxy_user, PROXY_PASS)
            client = TelegramClient(tmp, int(API_ID), str(API_HASH), **kwargs)
            await client.connect()
            initdata = None
            try:
                me = await client.get_me()
                res["tg_id"] = me.id
                bot = await client.get_entity(BOT)
                await client.send_message(bot, "/start ref_%s" % REF_UID)
                await asyncio.sleep(3)
                wv = await client(RequestWebViewRequest(
                    peer=bot, bot=bot, platform="android", from_bot_menu=False,
                    url="https://oceanlabs.biz/"))
                frag = up.urlparse(wv.url).fragment
                initdata = up.parse_qs(frag).get("tgWebAppData", [None])[0]
                res["webview_ok"] = bool(initdata)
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
            if not initdata:
                res["error"] = "no initdata"
                print(acct, "FAIL no initdata", flush=True)
                return res
            api = Api(acct, "olh%s" % acct.lower())
            boot = {"initData": initdata, "platform": "android", "referrer": "ref_%s" % REF_UID,
                    "timezone_offset_minutes": -420, "language_code": "en",
                    "device_data": {"user_agent": api.ua, "language": "en", "platform": "Android",
                                    "screen_width": 1080, "screen_height": 2400,
                                    "timezone": "Asia/Jakarta", "tg_platform": "android", "chat_instance": ""},
                    "registration_duration_ms": 1500 + random.randint(0, 2500)}
            st, j = api.call("/api/bootstrap", boot)
            u = (j.get("user") or {}) if isinstance(j, dict) else {}
            res["bootstrap"] = {"http": st, "referrer": u.get("referrer_telegram_id"),
                                "banned": u.get("is_banned")}
            print(acct, "bootstrap", st, "ref:", u.get("referrer_telegram_id"), "banned:", u.get("is_banned"), flush=True)
            time.sleep(SLEEP)
            st, j = api.call("/api/channel/confirm", method="GET")
            res["channel_confirm"] = {"http": st, "body": j}
            time.sleep(SLEEP)
            st, j = api.call("/api/starter-deal/claim", {"initData": initdata})
            res["starter_claim"] = {"http": st, "body": j}
            print(acct, "starter_claim", st, json.dumps(j, ensure_ascii=False)[:200], flush=True)
            time.sleep(SLEEP)
            st, j = api.call("/api/mining/state", method="GET")
            u = (j.get("user") or {}) if isinstance(j, dict) else {}
            res["state"] = {"http": st, "withdrawable": u.get("withdrawable_usdt"),
                            "banned": u.get("is_banned"), "locked": u.get("is_withdraw_locked")}
            wd_amount = u.get("withdrawable_usdt") or 0
            if wd_amount and wd_amount > 0:
                time.sleep(SLEEP)
                st, cap = api.call("/api/withdraws/captcha", {}, "POST")
                if st == 200 and cap.get("token"):
                    target = float(cap.get("target") or 40)
                    samples = make_samples(target)
                    time.sleep(1)
                    body = {"amount": wd_amount, "wallet": WALLET_BEP20, "network": "bep20",
                            "captcha_token": cap["token"], "offset": target, "samples": samples}
                    st, j = api.call("/api/withdraws/usdt/create", body, "POST")
                    w = (j.get("withdraw") or {}) if isinstance(j, dict) else {}
                    res["withdraw"] = {"http": st, "status": w.get("status"), "amount": w.get("amount"),
                                       "txid": w.get("txid"), "order_id": w.get("order_id"),
                                       "error": (j.get("code") or j.get("message")) if st != 200 else None}
                    print(acct, "WD", st, w.get("status"), w.get("txid"), flush=True)
                else:
                    res["withdraw"] = {"http": st, "error": "captcha fail: " + json.dumps(cap)[:200]}
                    print(acct, "WD captcha FAIL", st, flush=True)
            res["ok"] = bool((res.get("withdraw") or {}).get("status") == "completed")
            print(acct, "OK" if res["ok"] else "PARTIAL/FAIL", flush=True)
        except Exception as e:
            res["error"] = repr(e)[:400]
            print(acct, "ERROR", repr(e)[:300], flush=True)
    return res


async def main():
    if not API_ID or not API_HASH or not WALLET_BEP20 or REF_UID == "123456789":
        print("ISI DULU API_ID + API_HASH + REF_UID + WALLET_BEP20 di dalam skrip.")
        return
    accounts = sorted(f[:-len(".session")] for f in os.listdir(SESSION_DIR) if f.endswith(".session"))
    print("akun fleet:", len(accounts), accounts)
    sem = asyncio.Semaphore(SEM)
    results = await asyncio.gather(*[run_account(a, sem) for a in accounts])
    wd_ok = [r for r in results if (r.get("withdraw") or {}).get("status") == "completed"]
    total_wd = sum((r.get("withdraw") or {}).get("amount") or 0 for r in wd_ok)
    summary = {"total": len(results), "wd_completed": len(wd_ok), "total_wd_usdt": round(total_wd, 6),
               "claimed": sum(1 for r in results if (r.get("starter_claim") or {}).get("body", {}).get("claimed")),
               "failed": [r["account"] for r in results if not r.get("ok")]}
    print("SUMMARY:", json.dumps(summary, ensure_ascii=False), flush=True)
    fn = os.path.join(LOGDIR, "oceanlabs_fleet_%s.json" % datetime.now().strftime("%Y%m%d_%H%M"))
    json.dump({"summary": summary, "results": results}, open(fn, "w"), ensure_ascii=False, indent=2)
    print("JSON:", fn)


if __name__ == "__main__":
    asyncio.run(main())
