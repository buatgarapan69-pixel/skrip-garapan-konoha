#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FROSTZONE (@FrostZone_app) Naruto probe stage 1: /start, baca balasan bot +
klik tombol menu read-only + tangkap webview/initData.
GRATIS saja: tanpa top-up, tanpa wallet berisi dana, tanpa klik withdraw.
Sumber: @musharof789 msg 16787, 29 Nov 2026 10:44 WIB ("Same like loot Bot, Free mining").
Output JSON: ./logs/frostzone_probe1.json
"""
import asyncio, json, os, shutil, sys, urllib.parse
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps

def resolve_creds(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH
from telethon import TelegramClient
from telethon.tl.functions.contacts import UnblockRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest, RequestWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)


BOT = "FrostZone_app"
OUT = os.path.join(LOG_DIR, "frostzone_probe1.json")
SRC_REF = "ref_ID_TELEGRAM_SUMBER"  # <-- ISI ref dari postingan sumber yang kamu ikuti

READONLY_KEYS = ("balance", "saldo", "refer", "invite", "undang", "info", "menu",
                 "profil", "profile", "task", "tugas", "earn", "check", "bonus",
                 "claim", "wallet", "dompet", "home", "start", "statistics", "statistik",
                 "mine", "mining", "farm", "daily", "harian", "leaderboard", "boost")
BLOCK_KEYS = ("withdraw", "tarik", "deposit", "top up", "topup", "buy", "beli",
              "upgrade", "vip", "premium", "pay", "bayar", "connect wallet")


def dump_msg(m):
    rows = []
    if m.reply_markup:
        for row in m.reply_markup.rows:
            r = []
            for b in row.buttons:
                d = {"text": b.text, "type": type(b).__name__}
                if hasattr(b, "url"):
                    d["url"] = b.url
                if hasattr(b, "web_app"):
                    d["web_app"] = str(b.web_app)
                if hasattr(b, "data"):
                    d["data"] = b.data.decode(errors="ignore") if isinstance(b.data, bytes) else str(b.data)
                r.append(d)
            rows.append(r)
    return {"id": m.id, "date": m.date.isoformat() if m.date else None,
            "text": (m.message or "")[:4000], "buttons": rows,
            "markup_type": type(m.reply_markup).__name__ if m.reply_markup else None}


async def read_new(client, ent, seen, limit=6):
    out = []
    async for m in client.iter_messages(ent, limit=limit):
        if m.id not in seen:
            seen.add(m.id)
            out.append(m)
    return list(reversed(out))


async def main():
    src = os.path.join(SESSION_DIR, "Naruto.session")  # ganti "Naruto" dengan nama file .session kamu
    d = "/tmp/frostzone_probe"
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, "Naruto.session")
    shutil.copyfile(src, dst)
    api_id, api_hash = resolve_creds("Naruto")
    client = TelegramClient(dst, api_id, api_hash)
    await client.connect()
    res = {"bot": BOT, "source_ref": SRC_REF}
    try:
        me = await client.get_me()
        print("ME:", me.id, me.username, flush=True)
        res["account"] = {"id": me.id, "username": me.username}
        print("ME OK", flush=True)
        bot = await client.get_entity(BOT)
        res["bot_info"] = {"id": bot.id, "username": bot.username,
                           "title": getattr(bot, "first_name", None),
                           "bot": getattr(bot, "bot", None),
                           "verified": getattr(bot, "verified", None),
                           "scam": getattr(bot, "scam", None),
                           "fake": getattr(bot, "fake", None)}
        print("BOT:", json.dumps(res["bot_info"], ensure_ascii=False), flush=True)
        try:
            await client(UnblockRequest(id=InputPeerUser(bot.id, bot.access_hash)))
            print("UNBLOCKED", flush=True)
        except Exception as e:
            print("UNBLOCK NOTE:", repr(e), flush=True)
        seen = set()
        # /start dengan start param ref sumber (seperti klik link sumber)
        await client.send_message(bot, "/start " + SRC_REF)
        print("SENT /start " + SRC_REF, flush=True)
        await asyncio.sleep(12)
        msgs = await read_new(client, bot, seen)
        res["messages_start"] = [dump_msg(m) for m in msgs]
        for m in res["messages_start"]:
            print("--- msg", m["id"], "---", flush=True)
            print(m["text"][:2000], flush=True)
            print("BUTTONS:", json.dumps(m["buttons"], ensure_ascii=False), flush=True)
        clicked = []
        for m in msgs:
            if not m.reply_markup:
                continue
            for ri, row in enumerate(m.reply_markup.rows):
                for bi, b in enumerate(row.buttons):
                    t = (b.text or "")
                    tl = t.lower()
                    if any(k in tl for k in BLOCK_KEYS):
                        print("SKIP (blocked):", t, flush=True)
                        continue
                    if not any(k in tl for k in READONLY_KEYS):
                        continue
                    if t in [c["text"] for c in clicked]:
                        continue
                    try:
                        if type(b).__name__ == "KeyboardButton":
                            await client.send_message(bot, t)
                            print("CLICKED(text):", t, flush=True)
                        else:
                            await m.click(ri, bi)
                            print("CLICKED(inline):", t, flush=True)
                    except Exception as e:
                        print("CLICK ERR:", t, repr(e), flush=True)
                        continue
                    clicked.append({"text": t})
                    await asyncio.sleep(6)
                    new = await read_new(client, bot, seen)
                    clicked[-1]["replies"] = [dump_msg(n) for n in new]
                    for nm in clicked[-1]["replies"]:
                        print("--- reply to", t, "msg", nm["id"], "---", flush=True)
                        print(nm["text"][:2000], flush=True)
                        print("BUTTONS:", json.dumps(nm["buttons"], ensure_ascii=False), flush=True)
        res["clicked"] = clicked
        webapp_url = None
        webapp_short = None
        for m in res["messages_start"] + [r for c in clicked for r in c.get("replies", [])]:
            for row in m["buttons"]:
                for b in row:
                    if b["type"] == "KeyboardButtonWebView" and b.get("url"):
                        webapp_url = b["url"]
                    if b.get("web_app"):
                        webapp_short = b["web_app"]
        res["webapp_url_raw"] = webapp_url
        res["webapp_short_raw"] = webapp_short
        if webapp_url:
            try:
                r = await client(RequestWebViewRequest(peer=bot, bot=bot, platform="android",
                    from_bot_menu=False, url=webapp_url))
                res["webview_url"] = r.url
                print("WEBVIEW URL:", r.url[:500], flush=True)
            except Exception as e:
                res["webview_error"] = repr(e)
                print("WEBVIEW ERR:", repr(e), flush=True)
        for sn in ("app", "play", "game", "mine", "main", "frost", "frostzone", "webapp"):
            try:
                r = await client(RequestAppWebViewRequest(
                    peer=InputPeerUser(bot.id, bot.access_hash),
                    app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name=sn),
                    platform="android", start_param=SRC_REF))
                frag = urllib.parse.urlparse(r.url).fragment
                initdata = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
                res.setdefault("webview_tries", []).append({"short_name": sn, "ok": True, "url": r.url[:800]})
                if initdata:
                    res["initdata"] = initdata
                    res["webview_short_name"] = sn
                    print("INITDATA OK short_name:", sn, flush=True)
                    break
            except Exception as e:
                res.setdefault("webview_tries", []).append({"short_name": sn, "ok": False, "err": str(e)[:200]})
        print("JSON:", OUT, flush=True)
    finally:
        await client.disconnect()
        json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=2)
        for suf in ("", "-journal"):
            try:
                os.remove(dst + suf)
            except Exception:
                pass
        print("TMP SESSION DELETED", flush=True)

asyncio.run(main())
