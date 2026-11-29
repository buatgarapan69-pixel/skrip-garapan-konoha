#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GRAMBITE (@GrambiteaiBot) — fleet: daftarkan banyak akun pakai 1 link referral.
1 PERINTAH: python3 grambite_fleet.py [--auto]
Sekali jalan, paralel (5 akun bersamaan). Cron: --auto sama saja (tanpa menu).
Gaya: MARKAS TIM KONOHA CYBER EDITION (merah/kuning/hijau/biru).

Per akun: /start pakai REF_UID -> join 6 channel publik -> request join
Dev Channel (invite, butuh approve admin — akun yang belum di-approve akan
tertahan di gate; jalankan lagi besok / cron harian sampai approve masuk)
-> CHECK -> iklan gate -> CHECK AGAIN -> menu -> My Profile + 1 iklan earn.

PENTING:
- 1 akun = 1 session Telethon sendiri (./sessions/NAMA.session).
- Proxy OPSIONAL (proxy.txt, 1 baris URL http://user:pass@host:port).
  Kalau proxy mati/tidak ada -> DIRECT + dicatat. Tiap akun pakai sesi
  proxy SENDIRI (sid unik per akun). PELAJARAN: sid proxy TIDAK BOLEH
  mengandung tanda dash — pakai uuid hex TANPA dash (uuid5(...).hex),
  kalau pakai uuid ber-dash proxy menolak auth (407).
- Access hash channel itu PER-SESSION (bukan global): jangan hardcode
  id+access_hash dari akun lain — tiap akun WAJIB resolve sendiri
  via get_entity() sebelum JoinChannelRequest, kalau tidak ChannelInvalid.
- Bot ini murni Bot API (PremiumBCreatorBot): backend hanya terima
  Telegram user ID, TIDAK ADA Mini App/API — IP-compare tidak mungkin
  secara arsitektur. Meski begitu, tiap akun tetap pakai proxy sendiri.
- GRATIS saja: tanpa top-up, tanpa wallet, tanpa withdraw (fleet JANGAN WD).
Output JSON: ./logs/grambite_fleet_YYYYMMDD_HHMM.json
"""
import argparse, asyncio, json, os, random, re, shutil, sys, subprocess, uuid
from datetime import datetime
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
REF_UID = ""          # <-- isi: Telegram user ID akun UTAMA kamu (angka)
SESSION_MAIN = "utama"  # <-- nama session akun utama (di-skip dari fleet)
# =============================================================================

def cred_resolve(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH

from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.contacts import UnblockRequest
from telethon.tl.functions.messages import ImportChatInviteRequest, RequestWebViewRequest
from telethon.tl.types import InputPeerUser
from telethon.errors import FloodWaitError
from python_socks import ProxyType

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

BOT = "GrambiteaiBot"
DEV_INVITE = "nG6MeUR6-YhjOGM0"
SEM = 5
ANDROID_MODELS = ["SM-A546B", "SM-S918B", "Pixel 7", "Pixel 8", "23049PCD8G",
                  "CPH2451", "V2230", "RMX3741", "SM-A346E", "2210132G", "Pixel 7a", "SM-A536B"]

# ================= MARKAS CYBER EDITION =================
R = "\033[91m"; RED = "\033[38;5;196m"; W = "\033[97m"; G = "\033[92m"
Y = "\033[93m"; C = "\033[96m"; GRAY = "\033[90m"; RESET = "\033[0m"

def load_proxy():
    """Baca proxy.txt (opsional). Return (host, port_http, port_socks, user_base, pw) atau None."""
    p = os.path.join(BASE_DIR, "proxy.txt")
    if not os.path.exists(p):
        return None
    for l in open(p):
        m = re.search(r"https?://([^:]+):(\S+)@([^:]+):(\d+)", l.strip())
        if m:
            return {"user": m.group(1), "pw": m.group(2), "host": m.group(3), "port": int(m.group(4))}
    return None

PROXY = load_proxy()

def proxy_user(acct):
    # sid TANPA dash (uuid hex) — sid ber-dash ditolak proxy (407)
    sid = uuid.uuid5(uuid.NAMESPACE_URL, "grambite:" + acct.lower()).hex
    return f"{PROXY['user']}-sid-{sid}-time-1800"

def make_ua(acct):
    rng = random.Random("grambite-ua-" + acct)
    model = rng.choice(ANDROID_MODELS)
    aver = rng.choice(["13", "13", "14", "14", "12"])
    chrome = rng.randint(118, 131)
    return (f"Mozilla/5.0 (Linux; Android {aver}; {model}) AppleWebKit/537.36 "
            f"(KHTML, like Gecko) Chrome/{chrome}.0.0.0 Mobile Safari/537.36")

def ad_curl(url, acct):
    """Buka URL iklan via proxy (dulu), fallback direct. Return dict (tanpa password)."""
    ua = make_ua(acct)
    attempts = []
    if PROXY:
        attempts.append(["--proxy", f"http://{proxy_user(acct)}:{PROXY['pw']}@{PROXY['host']}:{PROXY['port']}"])
    attempts.append([])
    last = {"method": "none", "error": "no attempt"}
    for extra in attempts:
        try:
            r = subprocess.run(["curl", "-sS", "-L", "--max-time", "25", "-A", ua] + extra +
                ["-o", os.path.join(BASE_DIR, ".tmp", f"ad_{acct}.html"), "-w", "HTTP:%{http_code}",
                 url], capture_output=True, text=True, timeout=40)
            method = "proxy" if extra else "direct"
            if r.returncode == 0 and "HTTP:200" in r.stdout:
                return {"method": method, "result": r.stdout[:200]}
            last = {"method": method, "result": (r.stdout + " " + r.stderr)[:200], "rc": r.returncode}
        except Exception as e:
            last = {"method": "proxy" if extra else "direct", "error": repr(e)[:200]}
    return last

def clean(o):
    if isinstance(o, bytes):
        return o.decode(errors="ignore")
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return o

def btn_url(b):
    bd = clean(b.to_dict())
    u = bd.get("url")
    if u:
        return u
    t = bd.get("type") or {}
    return t.get("url", "")

RESULTS = {}
LOCK = asyncio.Lock()

def discover_accounts():
    out = []
    if not os.path.isdir(SESSION_DIR):
        return out
    for f in sorted(os.listdir(SESSION_DIR)):
        if f.endswith(".session") and not f.endswith(".session-journal"):
            name = f[:-len(".session")]
            if name != SESSION_MAIN:
                out.append(name)
    return out

async def run_account(acct):
    rec = {"account": acct, "proxy_used": None, "steps": []}
    RESULTS[acct] = rec
    src = os.path.join(SESSION_DIR, acct + ".session")
    tmpdir = os.path.join(BASE_DIR, ".tmp")
    os.makedirs(tmpdir, exist_ok=True)
    dst = os.path.join(tmpdir, f"{acct}.session")
    shutil.copyfile(src, dst)
    api_id, api_hash = cred_resolve(acct)
    client = None
    try:
        proxy = None
        if PROXY:
            proxy = (ProxyType.SOCKS5, PROXY["host"], 7001, True, proxy_user(acct), PROXY["pw"])
        try:
            client = TelegramClient(dst, api_id, api_hash, proxy=proxy, connection_retries=2)
            await asyncio.wait_for(client.connect(), timeout=30)
            if not await client.is_user_authorized():
                raise Exception("not authorized via proxy")
            rec["proxy_used"] = True
        except Exception as e:
            rec["proxy_err"] = repr(e)[:200]
            try:
                if client:
                    await client.disconnect()
            except Exception:
                pass
            client = TelegramClient(dst, api_id, api_hash, connection_retries=2)
            await asyncio.wait_for(client.connect(), timeout=30)
            if not await client.is_user_authorized():
                raise Exception("not authorized direct")
            rec["proxy_used"] = False
        me = await client.get_me()
        rec["tg_id"] = me.id
        rec["tg_username"] = me.username
        bot = await client.get_entity(BOT)
        print(f"[{acct}] connected id={me.id} proxy={rec['proxy_used']}", flush=True)
        try:
            await client(UnblockRequest(id=InputPeerUser(bot.id, bot.access_hash)))
        except Exception:
            pass
        seen = set()
        async for m in client.iter_messages(bot, limit=5):
            seen.add(m.id)

        async def new_msgs(limit=10):
            out = []
            async for m in client.iter_messages(bot, limit=limit):
                if m.id not in seen:
                    seen.add(m.id)
                    out.append(m)
            return list(reversed(out))

        def dump(m):
            return {"id": m.id, "text": (m.message or "")[:1500]}

        async def read_new(tag, wait=6):
            await asyncio.sleep(wait)
            msgs = await new_msgs()
            rec["steps"].append({"tag": tag, "msgs": [dump(m) for m in msgs]})
            return msgs

        def find_url_button(msgs):
            for m in msgs:
                if m.reply_markup:
                    for row in m.reply_markup.rows:
                        for b in row.buttons:
                            u = btn_url(b)
                            if u and u.startswith("http"):
                                return u
            return None

        async def click_exact(text, limit=15):
            async for m in client.iter_messages(bot, limit=limit):
                if not m.reply_markup:
                    continue
                for ri, row in enumerate(m.reply_markup.rows):
                    for bi, b in enumerate(row.buttons):
                        if (b.text or "") == text:
                            r = await m.click(ri, bi)
                            return m, r
            return None, None

        async def click_sub(text_sub, limit=15):
            needle = text_sub.lower()
            async for m in client.iter_messages(bot, limit=limit):
                if not m.reply_markup:
                    continue
                for ri, row in enumerate(m.reply_markup.rows):
                    for bi, b in enumerate(row.buttons):
                        if needle in (b.text or "").lower():
                            r = await m.click(ri, bi)
                            return m, r
            return None, None

        async def do_ad(tag):
            m, r = await click_exact("Watch ad")
            if m is None:
                m, r = await click_exact("▶️ Watch ad")
            if m is None:
                m, r = await click_sub("watch ad")
            if m is None:
                return {"ok": False, "error": "no Watch Ad button"}
            await asyncio.sleep(3)
            msgs = await new_msgs()
            url = None
            if isinstance(r, str) and r.startswith("http"):
                url = r
            if not url:
                url = find_url_button(msgs)
            if not url:
                return {"ok": False, "error": "no ad url in replies"}
            try:
                wv = await client(RequestWebViewRequest(peer=bot, bot=bot,
                    platform="android", from_bot_menu=False, url=url))
                curl_res = await asyncio.to_thread(ad_curl, wv.url, acct)
            except Exception as e:
                return {"ok": False, "error": "webview: " + repr(e)[:200]}
            await asyncio.sleep(20)
            msgs2 = await new_msgs()
            txt = " ".join((mm.message or "") for mm in msgs2)
            ok = "Ad Watched Successfully" in txt or "Ads Watched Verified" in txt
            rec["steps"].append({"tag": tag, "msgs": [dump(mm) for mm in msgs2]})
            return {"ok": ok, "curl": curl_res, "tail": txt[:500]}

        # 1. /start pakai ref akun utama
        await client.send_message(bot, f"/start {REF_UID}")
        msgs = await read_new("start", wait=6)
        # 2. join channel publik dari tombol welcome (resolve per-akun!)
        joined, join_err = [], []
        want = set()
        for m in msgs:
            if m.reply_markup:
                for row in m.reply_markup.rows:
                    for b in row.buttons:
                        u = btn_url(b)
                        if u.startswith("https://t.me/") and not u.startswith("https://t.me/+"):
                            want.add(u.rsplit("/", 1)[-1].lower())
        for uname in sorted(want):
            try:
                ent = await client.get_entity(uname)
                await asyncio.sleep(1)
                await client(JoinChannelRequest(ent))
                joined.append(uname)
            except FloodWaitError as e:
                await asyncio.sleep(min(e.seconds, 60) + 1)
                try:
                    await client(JoinChannelRequest(ent))
                    joined.append(uname)
                except Exception as e2:
                    join_err.append({"channel": uname, "error": repr(e2)[:200]})
            except Exception as e:
                if "already a participant" in repr(e).lower():
                    joined.append(uname + " (already)")
                else:
                    join_err.append({"channel": uname, "error": repr(e)[:200]})
            await asyncio.sleep(2)
        rec["joined"] = joined
        rec["join_errors"] = join_err
        # 3. Dev Channel (invite, butuh approve admin)
        try:
            r = await client(ImportChatInviteRequest(DEV_INVITE))
            rec["dev_invite"] = {"ok": True, "chats": [getattr(c, "title", None) for c in r.chats]}
        except Exception as e:
            err = repr(e)[:250]
            rec["dev_invite"] = {"ok": False, "error": err,
                                 "status": "REQUEST_SENT" if "InviteRequestSent" in err else "ERROR"}
        # 4. CHECK -> iklan gate bila diminta -> CHECK AGAIN
        gate = "UNKNOWN"
        m, r = await click_exact("CHECK")
        if m is None:
            m, r = await click_exact("CHECK AGAIN")
        msgs = await read_new("check1", wait=8)
        txt = " ".join((mm.message or "") for mm in msgs)
        if "watch an ads" in txt.lower():
            ad1 = await do_ad("gate-ad")
            rec["gate_ad"] = ad1
            txt = ad1.get("tail", "")
            msgs = await read_new("pasca-gate-ad", wait=6)
            txt += " " + " ".join((mm.message or "") for mm in msgs)
        if "All Channels Joined" in txt or "Access Granted" in txt or "✨" in txt:
            gate = "MENU_OK"
        elif "Access Restricted" in txt:
            m, r = await click_exact("CHECK AGAIN")
            if m is not None:
                msgs = await read_new("check-again", wait=8)
                txt = " ".join((mm.message or "") for mm in msgs)
                if "watch an ads" in txt.lower():
                    ad2 = await do_ad("gate-ad2")
                    rec["gate_ad2"] = ad2
                    txt = ad2.get("tail", "")
                    msgs = await read_new("pasca-gate-ad2", wait=6)
                    txt += " " + " ".join((mm.message or "") for mm in msgs)
            if "All Channels Joined" in txt or "Access Granted" in txt or "✨" in txt:
                gate = "MENU_OK"
            else:
                gate = "GATED"
                rec["gate_last_text"] = txt[:500]
        else:
            msgs2 = await new_msgs()
            has_menu = any(mm.reply_markup and type(mm.reply_markup).__name__ == "ReplyKeyboardMarkup" for mm in msgs2)
            gate = "MENU_OK" if has_menu else "UNKNOWN"
            rec["gate_last_text"] = txt[:500]
        rec["gate"] = gate
        print(f"[{acct}] gate={gate} joined={len(joined)} dev={rec['dev_invite']}", flush=True)
        # 5. bila menu OK: My Profile + 1x iklan earn
        if gate == "MENU_OK":
            await client.send_message(bot, "My Profile")
            msgs = await read_new("profile", wait=6)
            for mm in msgs:
                t = mm.message or ""
                if "Balance" in t or "Referral Link" in t:
                    rec["profile"] = t[:800]
            await client.send_message(bot, "Watch and Earn")
            msgs = await read_new("watch-earn", wait=5)
            ad3 = await do_ad("earn-ad1")
            rec["earn_ad1"] = ad3
            rec["ads_watched"] = 1 if ad3.get("ok") else 0
        print(f"[{acct}] DONE gate={gate} ads={rec.get('ads_watched', 0)}", flush=True)
    except Exception as e:
        rec["fatal"] = repr(e)[:400]
        print(f"[{acct}] FATAL {repr(e)[:300]}", flush=True)
    finally:
        try:
            if client:
                await client.disconnect()
        except Exception:
            pass
        for suf in ("", "-journal"):
            try:
                os.remove(dst + suf)
            except Exception:
                pass

async def amain():
    accounts = discover_accounts()
    print(W + f"Akun fleet: {len(accounts)} — {accounts}" + RESET, flush=True)
    if not accounts:
        print(R + "Tidak ada session di ./sessions/ (selain akun utama)." + RESET)
        return
    if not REF_UID:
        print(R + "Isi dulu REF_UID di KONFIG (Telegram user ID akun utama)." + RESET)
        return
    sem = asyncio.Semaphore(SEM)

    async def guarded(acct):
        async with sem:
            try:
                await asyncio.wait_for(run_account(acct), timeout=420)
            except asyncio.TimeoutError:
                RESULTS[acct] = {"account": acct, "fatal": "TIMEOUT 420s"}
                print(f"[{acct}] TIMEOUT", flush=True)
            except Exception as e:
                RESULTS[acct] = {"account": acct, "fatal": repr(e)[:300]}

    await asyncio.gather(*[guarded(a) for a in accounts])
    ok = sum(1 for v in RESULTS.values() if v.get("gate") == "MENU_OK")
    gated = sum(1 for v in RESULTS.values() if v.get("gate") == "GATED")
    print(G + f"\nSELESAI: MENU_OK={ok} GATED={gated} total={len(RESULTS)}" + RESET, flush=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    out = os.path.join(LOG_DIR, f"grambite_fleet_{ts}.json")
    json.dump({"accounts": RESULTS}, open(out, "w"), ensure_ascii=False, indent=2)
    print(G + f"Bukti: {out}" + RESET, flush=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true", help="mode cron: tanpa menu")
    ap.parse_args()
    asyncio.run(amain())

if __name__ == "__main__":
    main()
