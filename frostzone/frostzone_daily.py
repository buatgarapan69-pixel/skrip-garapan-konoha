#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FROSTZONE (@FrostZone_app) — klaim harian Naruto + fleet 29 akun.
1 PERINTAH: python3 frostzone_daily.py [--auto]
Menu bernomor di dalam skrip. Cron: --auto (tanpa menu, klaim semua).
Gaya: MARKAS TIM KONOHA CYBER EDITION (merah/kuning/hijau/biru).
API: POST https://frostzone-app.vercel.app/api {initData, action}
- initData dibuat ulang tiap akun via Telethon webview (short 'ref').
- Proxy opsional (proxy.txt, sesi sendiri per akun; kalau mati/tidak ada -> DIRECT + catat).
- UA fakerandom + device ID UUID5 per akun di semua request API.
Min WD 10000 FROST, fee 5%, umur akun min 7 hari. WD ke wallet TON.
Output JSON: ./logs/frostzone_daily_YYYYMMDD_HHMM.json
"""
import argparse, asyncio, json, os, random, re, shutil, sys, time, urllib.request, urllib.error, uuid
from datetime import datetime
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps

def cred_resolve(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH
from telethon import TelegramClient
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser
from python_socks import ProxyType
import urllib.parse as up
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)


# ================= MARKAS CYBER EDITION =================
R = "\033[91m"; RED = "\033[38;5;196m"; DRED = "\033[38;5;124m"
W = "\033[97m"; G = "\033[92m"; Y = "\033[93m"; C = "\033[96m"
M = "\033[95m"; GRAY = "\033[90m"; BOLD = "\033[1m"; RESET = "\033[0m"
import shutil as _sh
WIDTH = min(_sh.get_terminal_size((80, 24)).columns, 85)

def clear():
    os.system("clear")

def line(char="━", color=RED):
    print(color + char * WIDTH + RESET)

def center(text, color=R):
    print(color + text.center(WIDTH) + RESET)

def slow(text, color=W, delay=0.015):
    for ch in text:
        print(color + ch + RESET, end="", flush=True)
        time.sleep(delay)
    print()

def loading(text, duration=1.2):
    print(R + "\n  [*] " + W + text + RESET)
    frames = ["[■□□□□□□□□□]", "[■■□□□□□□□□]", "[■■■□□□□□□□]",
              "[■■■■□□□□□□]", "[■■■■■□□□□□]", "[■■■■■■□□□□]",
              "[■■■■■■■□□□]", "[■■■■■■■■□□]", "[■■■■■■■■■□]", "[■■■■■■■■■■]"]
    for frame in frames:
        print("\r  " + RED + frame + RESET, end="", flush=True)
        time.sleep(duration / len(frames))
    print(G + "  DONE ✓" + RESET)

def banner():
    clear()
    art = [
        "███████╗██████╗  ██████╗ ███████╗████████╗",
        "██╔════╝██╔══██╗██╔═══██╗██╔════╝╚══██╔══╝",
        "█████╗  ██████╔╝██║   ██║███████╗   ██║   ",
        "██╔══╝  ██╔══██╗██║   ██║╚════██║   ██║   ",
        "██║     ██║  ██║╚██████╔╝███████║   ██║   ",
        "╚═╝     ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   ",
    ]
    print()
    for row in art:
        center(row, RED)
        time.sleep(0.05)
    print()
    center("☠  MARKAS TIM KONOHA  ☠", W)
    center("FROSTZONE — DAILY CLAIM", C)
    center("[ DARK CYBER NETWORK ]", GRAY)
    print()
    line()

# ================= FROSTZONE =================
BOT = "FrostZone_app"
REF_UID = "ISI_ID_TELEGRAM_KAMU"  # <-- ISI ID Telegram akun utama kamu (angka saja)
REF_PARAM = "ref_" + REF_UID
API_URL = "https://frostzone-app.vercel.app/api"
MIN_WD = 10000
ACCOUNTS = ["Naruto", "Asuma", "Choji", "Gaara", "Hashirama", "Hinata", "Hiruzen", "Ino",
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

PROXY_FILE = os.path.join(BASE_DIR, "proxy.txt")  # opsional, format: http://user:pass@gate.aeonproxy.com:7000


def load_proxy():
    try:
        for l in open(PROXY_FILE):
            m = re.search(r"http://([^:\s]+):(\S+)@gate\.aeonproxy\.com:7000", l)
            if m:
                return m.group(1).split("-sid-")[0], m.group(2)
    except Exception:
        pass
    return None, None


def proxy_alive(base, pw):
    try:
        px = f"http://{base}-sid-fzping-time-120:{pw}@gate.aeonproxy.com:7000"
        op = urllib.request.build_opener(urllib.request.ProxyHandler({"https": px}))
        with op.open("https://api.ipify.org", timeout=15) as r:
            return bool(r.read().decode().strip())
    except Exception:
        return False


def make_ua(acct):
    rng = random.Random("frostzone-ua-" + acct)
    model = rng.choice(ANDROID_MODELS)
    aver = rng.choice(["13", "13", "14", "14", "12"])
    chrome = rng.randint(118, 131)
    return (f"Mozilla/5.0 (Linux; Android {aver}; {model}) AppleWebKit/537.36 "
            f"(KHTML, like Gecko) Chrome/{chrome}.0.0.0 Mobile Safari/537.36")


def make_device_id(acct):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "frostzone:" + acct.lower()))


def api_call(opener, ua, dev, initdata, action, timeout=25):
    body = {"initData": initdata, "action": action}
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": ua,
                 "X-Device-Id": dev, "Origin": "https://frostzone-app.vercel.app",
                 "Referer": "https://frostzone-app.vercel.app/"},
        method="POST")
    try:
        with opener.open(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw_error": repr(e)[:200]}
    except Exception as e:
        return None, {"error": repr(e)[:300]}


async def run_account(acct, sem, proxy_base, proxy_pw, use_proxy):
    res = {"account": acct}
    src = os.path.join(SESSION_DIR, acct + ".session")
    tmp = f"/tmp/fz_dl_{acct.lower()}.session"
    async with sem:
        initdata = None
        try:
            shutil.copy(src, tmp)
            api_id, api_hash = cred_resolve(acct)
            rng = random.Random(acct)
            model, sysver, appver = rng.choice(DEVICES)
            kw = dict(device_model=model, system_version=sysver, app_version=appver)
            if use_proxy:
                sid = "fz" + acct.lower()
                kw["proxy"] = (ProxyType.SOCKS5, "gate.aeonproxy.com", 7001, True,
                               f"{proxy_base}-sid-{sid}-time-1800", proxy_pw)
            client = TelegramClient(tmp, int(api_id), str(api_hash), **kw)
            await client.connect()
            try:
                me = await client.get_me()
                res["tg_id"] = me.id
                bot = await client.get_entity(BOT)
                wv = await client(RequestAppWebViewRequest(
                    peer=InputPeerUser(bot.id, bot.access_hash),
                    app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="ref"),
                    platform="android", start_param=REF_PARAM))
                frag = up.urlparse(wv.url).fragment
                initdata = up.parse_qs(frag).get("tgWebAppData", [None])[0]
                res["webview_ok"] = bool(initdata)
            finally:
                await client.disconnect()
        except Exception as e:
            res["telethon_error"] = repr(e)[:250]
        if initdata:
            def api_work():
                ua, dev = make_ua(acct), make_device_id(acct)
                if use_proxy:
                    px = f"http://{proxy_base}-sid-fzh{acct.lower()}-time-1800:{proxy_pw}@gate.aeonproxy.com:7000"
                    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": px, "https": px}))
                else:
                    opener = urllib.request.build_opener()
                out = {}
                st, j = api_call(opener, ua, dev, initdata, "state")
                out["state_http"] = st
                if isinstance(j, dict) and "player" in j:
                    p = j["player"]
                    out["mined_before"] = p.get("mined")
                    out["banned"] = p.get("banned")
                    out["refs"] = len(p.get("referrals") or [])
                st2, j2 = api_call(opener, ua, dev, initdata, "collect")
                out["collect"] = {"http": st2, "added": (j2 or {}).get("added")}
                st3, j3 = api_call(opener, ua, dev, initdata, "daily")
                out["daily"] = {"http": st3, "body": j3}
                st4, j4 = api_call(opener, ua, dev, initdata, "state")
                if isinstance(j4, dict) and "player" in j4:
                    out["mined_after"] = j4["player"].get("mined")
                return out
            try:
                res["api"] = await asyncio.to_thread(api_work)
            except Exception as e:
                res["api_error"] = repr(e)[:250]
        for suf in ("", "-journal"):
            try:
                os.remove(tmp + suf)
            except Exception:
                pass
        return res


async def claim_all():
    base, pw = load_proxy()
    use_proxy = bool(base and pw and proxy_alive(base, pw))
    print(f"  {Y}PROXY: {'AKTIF (Aeon, sesi per akun)' if use_proxy else 'MATI — DIRECT (risiko flag lebih tinggi)'}{RESET}")
    sem = asyncio.Semaphore(5)
    results = await asyncio.gather(*[run_account(a, sem, base, pw, use_proxy) for a in ACCOUNTS])
    ok = [r for r in results if (r.get("api") or {}).get("state_http") == 200]
    nar = next((r for r in results if r["account"] == "Naruto"), {})
    nar_mined = (nar.get("api") or {}).get("mined_after")
    total_added = sum(((r.get("api") or {}).get("collect") or {}).get("added") or 0 for r in results)
    print(f"\n  {G}SELESAI: {len(ok)}/{len(results)} akun OK{RESET}")
    print(f"  {W}Naruto mined: {nar_mined} / min WD {MIN_WD}{RESET}")
    if nar_mined:
        print(f"  {W}Progress WD Naruto: {nar_mined / MIN_WD * 100:.2f}% (~{(MIN_WD - nar_mined) / 300:.0f} hari lagi di L1){RESET}")
    print(f"  {W}Total mining diklaim hari ini: {round(total_added, 2)} FROST{RESET}")
    failed = [r["account"] for r in results if (r.get("api") or {}).get("state_http") != 200]
    if failed:
        print(f"  {R}GAGAL: {', '.join(failed)}{RESET}")
    out = os.path.join(LOG_DIR, "frostzone_daily_%s.json" % datetime.now().strftime("%Y%m%d_%H%M"))
    json.dump({"proxy": use_proxy, "ok": len(ok), "naruto_mined": nar_mined,
               "total_added": round(total_added, 4), "failed": failed,
               "accounts": results}, open(out, "w"), ensure_ascii=False, indent=2)
    print(f"  {GRAY}JSON: {out}{RESET}")
    return results


async def check_naruto():
    base, pw = load_proxy()
    use_proxy = bool(base and pw and proxy_alive(base, pw))
    sem = asyncio.Semaphore(1)
    r = await run_account("Naruto", sem, base, pw, use_proxy)
    api = r.get("api") or {}
    print(f"\n  {W}Naruto mined: {api.get('mined_after')} / {MIN_WD} ({(api.get('mined_after') or 0) / MIN_WD * 100:.2f}%){RESET}")
    print(f"  {W}Referral: {api.get('refs')} | Banned: {api.get('banned')}{RESET}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true")
    args = ap.parse_args()
    if args.auto:
        asyncio.run(claim_all())
        return
    banner()
    loading("INITIALIZING FROSTZONE TERMINAL")
    while True:
        banner()
        now = datetime.now()
        print(f"  {G}SYSTEM: ONLINE{RESET}   {W}TIME: {now.strftime('%H:%M:%S')}{RESET}")
        print(f"  {GRAY}MIN WD: 10000 FROST   DATE: {now.strftime('%d-%m-%Y')}{RESET}")
        line()
        center("FROSTZONE MENU", RED)
        print()
        menu = [
            ("01", "KLAIM HARIAN SEMUA AKUN (Naruto + fleet)"),
            ("02", "CEK SALDO & PROGRESS WD NARUTO"),
            ("03", "KELUAR"),
        ]
        for number, name in menu:
            print(f"  {RED}[{number}]{RESET}  {W}{name}{RESET}")
            time.sleep(0.06)
        print()
        line()
        choice = input(f"\n  {G}➤ PILIH MENU {RED}» {W}").strip()
        if choice in ("1", "01"):
            asyncio.run(claim_all())
            input("\n  Tekan ENTER untuk kembali...")
        elif choice in ("2", "02"):
            asyncio.run(check_naruto())
            input("\n  Tekan ENTER untuk kembali...")
        elif choice in ("3", "03"):
            banner()
            loading("SHUTTING DOWN TERMINAL")
            slow("\n  GOODBYE, MEMBER KONOHA ☠", RED)
            print()
            sys.exit(0)
        else:
            slow("\n  [!] MENU TIDAK DIKENALI!", R)
            time.sleep(1)


try:
    main()
except KeyboardInterrupt:
    print(RESET + "\n\n  [!] TERMINAL DIHENTIKAN." + R)
    print("  HACKER BY ADMIN KONOHA ☠" + RESET)
