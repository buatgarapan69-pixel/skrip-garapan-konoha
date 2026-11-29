#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FROSTZONE (@FrostZone_app) fleet — akun pakai reff akun utama kamu.
Alur client Mini App (frostzone-app.vercel.app, API POST /api {initData, action}):
- Telethon via SOCKS5 AeonProxy sesi sendiri per akun (sid-fz<akun>-time-1800),
  device model acak deterministik per nama akun.
- /start ref_<ID_KAMU> + buka webview short_name 'ref' start_param ref_<ID_KAMU>.
- Join 3 channel (Official, Pay, Chat).
- Registrasi/claim via HTTP proxy sesi sendiri per akun (sid-fzh<akun>-time-1800):
  action state (daftar, invitedBy tercatat), collect (klaim mining), daily (check-in).
- Tiap request API: fakerandom UA Android/Chrome 118-131 (seed per akun) + X-Device-Id UUID5 unik.
- Sesuaikan daftar ACCOUNTS dengan nama file .session kamu di ./sessions/.
- TIDAK ADA field IP di state/config server (tidak ada security.ip); ada field
  multiCheckedAt tapi tanpa bukti IP-compare — fleet jalan, dicatat di laporan.
- GRATIS saja: tanpa top-up, tanpa wallet, tanpa klik withdraw (min WD 10000 FROST,
  fee 5%, umur akun min 7 hari — WD masih ~33 hari lagi di L1 300/hari).
Sumber: @musharof789 msg 16787, 29 Nov 2026 10:44 WIB.
Output JSON: ./logs/frostzone_fleet.json
Pakai: python3 frostzone_fleet.py [--pilot <NAMA>] [--only A,B,C]
"""
import argparse, asyncio, json, os, random, re, shutil, sys, time, urllib.request, urllib.error, uuid
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps

def cred_resolve(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser
from python_socks import ProxyType
import urllib.parse as up
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)


BOT = "FrostZone_app"
REF_UID = "ISI_ID_TELEGRAM_KAMU"  # <-- ISI ID Telegram akun utama kamu (angka saja)
REF_PARAM = "ref_" + REF_UID
OUT = os.path.join(LOG_DIR, "frostzone_fleet.json")
API_URL = "https://frostzone-app.vercel.app/api"
SEM = 5
PROXY_TIME = 1800
CHANNELS = ["@FrostZoneOfficial", "@FrostZonePay", "@FrostZoneChat"]

ACCOUNTS = ["Asuma", "Choji", "Gaara", "Hashirama", "Hinata", "Hiruzen", "Ino",
            "Itachi", "Jiraiya", "Kakashi", "Kankuro", "Kiba", "Kurenai", "Kushina",
            "Madara", "Marila", "Minato", "Neji", "Obito", "Orochimaru", "Rock",
            "Sakura", "Sasuke", "Shikamaru", "Shino", "Temari", "Tenten",
            "Tobirama", "Tsunade"]

DEVICES = [
    ("Samsung SM-A546B", "Android 14", "11.2.1"),
    ("Samsung SM-S918B", "Android 14", "11.2.1"),
    ("Xiaomi 23049PCD8G", "Android 13", "11.1.0"),
    ("Google Pixel 7", "Android 14", "11.2.1"),
    ("Google Pixel 8", "Android 14", "11.2.1"),
    ("OPPO CPH2451", "Android 13", "11.1.0"),
    ("vivo V2230", "Android 13", "11.1.0"),
    ("Realme RMX3741", "Android 14", "11.2.1"),
    ("Samsung SM-A346E", "Android 13", "11.0.0"),
    ("Xiaomi 2210132G", "Android 12", "11.0.0"),
]
ANDROID_MODELS = ["SM-A546B", "SM-S918B", "Pixel 7", "Pixel 8", "23049PCD8G",
                  "CPH2451", "V2230", "RMX3741", "SM-A346E", "2210132G", "Pixel 7a", "SM-A536B"]


def load_proxy():
    """Baca proxy dari proxy.txt (opsional). Format per baris:
    http://user:pass@gate.aeonproxy.com:7000
    Kalau file tidak ada / tidak ketemu -> (None, None) = jalan DIRECT."""
    try:
        for l in open(os.path.join(BASE_DIR, "proxy.txt")):
            m = re.search(r"http://([^:\s]+):(\S+)@gate\.aeonproxy\.com:7000", l)
            if m:
                return m.group(1).split("-sid-")[0], m.group(2)
    except Exception:
        pass
    return None, None


def make_ua(acct):
    rng = random.Random("frostzone-ua-" + acct)
    model = rng.choice(ANDROID_MODELS)
    aver = rng.choice(["13", "13", "14", "14", "12"])
    chrome = rng.randint(118, 131)
    return (f"Mozilla/5.0 (Linux; Android {aver}; {model}) AppleWebKit/537.36 "
            f"(KHTML, like Gecko) Chrome/{chrome}.0.0.0 Mobile Safari/537.36")


def make_device_id(acct):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "frostzone:" + acct.lower()))


class Api:
    def __init__(self, acct, proxy_user, proxy_pw, proxy_base):
        self.ua = make_ua(acct)
        self.dev = make_device_id(acct)
        if proxy_base and proxy_pw:
            px_user = f"{proxy_base}-sid-fzh{acct.lower()}-time-{PROXY_TIME}"
            px = f"http://{px_user}:{proxy_pw}@gate.aeonproxy.com:7000"
            self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": px, "https": px}))
        else:
            self.opener = urllib.request.build_opener()

    def call(self, initdata, action, extra=None, timeout=25):
        body = {"initData": initdata, "action": action}
        if extra:
            body.update(extra)
        req = urllib.request.Request(API_URL, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "User-Agent": self.ua,
                     "X-Device-Id": self.dev, "Origin": "https://frostzone-app.vercel.app",
                     "Referer": "https://frostzone-app.vercel.app/"},
            method="POST")
        try:
            with self.opener.open(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read().decode())
            except Exception:
                return e.code, {"raw_error": repr(e)[:200]}
        except Exception as e:
            return None, {"error": repr(e)[:300]}


async def run_account(acct, sem, proxy_base, proxy_pw):
    res = {"account": acct, "ua": make_ua(acct), "device_id": make_device_id(acct)}
    src = os.path.join(SESSION_DIR, acct + ".session")
    tmp = f"/tmp/fz_fl_{acct.lower()}.session"
    async with sem:
        initdata = None
        uid = None
        try:
            shutil.copy(src, tmp)
            api_id, api_hash = cred_resolve(acct)
            rng = random.Random(acct)
            model, sysver, appver = rng.choice(DEVICES)
            kw = dict(device_model=model, system_version=sysver, app_version=appver)
            proxy_user = None
            if proxy_base and proxy_pw:
                sid = "fz" + acct.lower()
                proxy_user = f"{proxy_base}-sid-{sid}-time-{PROXY_TIME}"
                kw["proxy"] = (ProxyType.SOCKS5, "gate.aeonproxy.com", 7001,
                               True, proxy_user, proxy_pw)
            client = TelegramClient(tmp, int(api_id), str(api_hash), **kw)
            await client.connect()
            try:
                me = await client.get_me()
                uid = str(me.id)
                res["tg_id"] = me.id
                res["tg_name"] = " ".join(x for x in [me.first_name, me.last_name] if x) or "User"
                bot = await client.get_entity(BOT)
                await client.send_message(bot, "/start " + REF_PARAM)
                res["start_sent"] = True
                await asyncio.sleep(3)
                try:
                    wv = await client(RequestAppWebViewRequest(
                        peer=InputPeerUser(bot.id, bot.access_hash),
                        app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="ref"),
                        platform="android", start_param=REF_PARAM))
                    frag = up.urlparse(wv.url).fragment
                    initdata = up.parse_qs(frag).get("tgWebAppData", [None])[0]
                    res["webview_ok"] = bool(initdata)
                    res["webview_start_param"] = (REF_PARAM in (initdata or "")) if initdata else False
                except Exception as e:
                    res["webview_ok"] = False
                    res["webview_error"] = repr(e)[:150]
                joins = {}
                for ch in CHANNELS:
                    try:
                        ent = await client.get_entity(ch)
                        await client(JoinChannelRequest(ent))
                        joins[ch] = "joined"
                    except Exception as e:
                        joins[ch] = "ERR:" + repr(e)[:120]
                    await asyncio.sleep(1.5)
                res["joins"] = joins
                res["joins_ok"] = sum(1 for v in joins.values() if v == "joined")
            finally:
                await client.disconnect()
        except Exception as e:
            res["telethon_error"] = repr(e)[:300]
        # ---- API via proxy akun (blocking -> thread) ----
        if initdata:
            def api_work():
                api = Api(acct, proxy_user, proxy_pw, proxy_base)
                out = {}
                st, j = api.call(initdata, "state")
                out["state_http"] = st
                out["state"] = j
                if isinstance(j, dict) and "player" in j:
                    p = j["player"]
                    out["invitedBy"] = p.get("invitedBy")
                    out["ref_ok"] = str(p.get("invitedBy")) == REF_UID
                    out["mined"] = p.get("mined")
                    out["banned"] = p.get("banned")
                    out["userNo"] = p.get("userNo")
                st2, j2 = api.call(initdata, "collect")
                out["collect"] = {"http": st2, "body": j2}
                st3, j3 = api.call(initdata, "daily")
                out["daily"] = {"http": st3, "body": j3}
                return out
            try:
                res["api"] = await asyncio.to_thread(api_work)
            except Exception as e:
                res["api_error"] = repr(e)[:300]
        else:
            res["api"] = None
        for suf in ("", "-journal"):
            try:
                os.remove(tmp + suf)
            except Exception:
                pass
        print(json.dumps({k: v for k, v in res.items() if k not in ("ua",)}, ensure_ascii=False)[:1200], flush=True)
        return res


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", default=None)
    ap.add_argument("--only", default=None)
    args = ap.parse_args()
    accts = ACCOUNTS
    if args.pilot:
        accts = [args.pilot]
    if args.only:
        accts = [a.strip() for a in args.only.split(",") if a.strip()]
    proxy_base, proxy_pw = load_proxy()
    if proxy_base and proxy_pw:
        print("PROXY OK base:", proxy_base, "| accounts:", len(accts), flush=True)
    else:
        print("PROXY TIDAK ADA — DIRECT (risiko flag lebih tinggi) | accounts:", len(accts), flush=True)
    sem = asyncio.Semaphore(SEM)
    results = await asyncio.gather(*[run_account(a, sem, proxy_base, proxy_pw) for a in accts])
    ok = [r for r in results if (r.get("api") or {}).get("ref_ok")]
    print("REF_OK:", len(ok), "/", len(results), flush=True)
    print("GAGAL:", [r["account"] for r in results if not (r.get("api") or {}).get("ref_ok")], flush=True)
    json.dump({"accounts": results, "ref_ok_count": len(ok),
               "ref_ok": [r["account"] for r in ok]}, open(OUT, "w"), ensure_ascii=False, indent=2)
    print("JSON:", OUT, flush=True)


asyncio.run(main())
