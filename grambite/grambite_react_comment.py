#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GRAMBITE — komentar + reaction di postingan channel (pakai akun-akun fleet).
1 PERINTAH: python3 grambite_react_comment.py
Isi dulu CHANNEL + POST_ID di KONFIG. Komentar dari semua session di
./sessions/ kecuali akun utama; reaction 10-11 jenis emoji aman saja
(dari set: 👍 ❤️ 🔥 😁 🤩 🙏 👌 🎉 😍 🤝 😎 👏 — JANGAN 🚀 💰 🥳 😂,
JANGAN 12 jenis). Akun yang tidak bisa komen (mis. dibatasi) dicatat
saja, tidak dipaksa.
"""
import asyncio, json, os, random, shutil, sys
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_MAIN = "utama"  # <-- nama session akun utama (di-skip)
CHANNEL = None        # <-- isi: id channel Telegram kamu (angka)
POST_ID = 0           # <-- isi: id pesan postingan garapan di channel itu
# =============================================================================

def cred_resolve(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH

from telethon import TelegramClient
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

SAFE_EMOJIS = ["👍", "❤️", "🔥", "😁", "🤩", "🙏", "👌", "🎉", "😍", "🤝", "😎", "👏"]
COMMENTS = [
    "Gas, gratisan nih 🔥",
    "Sudah daftar, semoga landing 🙏",
    "Nonton iklan doang, gampang banget 😁",
    "Ikut nyoba, thanks infonya 👍",
    "Semoga beneran bayar 🤩",
    "Langsung gas daftar 🔥",
    "Wih 100 iklan = 1 TON, lumayan 🎉",
    "Daftar dulu, garap pelan-pelan 😍",
    "Mantap, gratis tanpa modal 👌",
    "Coba dulu ah, siapa tau cuan 🤝",
]

async def one(acct):
    src = os.path.join(SESSION_DIR, acct + ".session")
    tmpdir = os.path.join(BASE_DIR, ".tmp")
    os.makedirs(tmpdir, exist_ok=True)
    dst = os.path.join(tmpdir, f"{acct}.session")
    shutil.copyfile(src, dst)
    api_id, api_hash = cred_resolve(acct)
    client = TelegramClient(dst, api_id, api_hash)
    rec = {"account": acct}
    try:
        await client.connect()
        if not await client.is_user_authorized():
            rec["error"] = "not authorized"
            return rec
        me = await client.get_me()
        rec["tg_id"] = me.id
        ch = await client.get_entity(CHANNEL)
        msg = await client.get_messages(ch, ids=POST_ID)
        if not msg:
            rec["error"] = "post not found"
            return rec
        # reaction: 1 emoji acak dari set aman (tiap akun beda-beda)
        rng = random.Random("grambite-react-" + acct)
        emo = rng.choice(SAFE_EMOJIS)
        try:
            await client(SendReactionRequest(peer=ch, msg_id=POST_ID,
                                             reaction=[ReactionEmoji(emoticon=emo)]))
            rec["reaction"] = emo
        except Exception as e:
            rec["reaction_error"] = repr(e)[:150]
        # komentar: 1 komentar acak
        cmt = rng.choice(COMMENTS)
        try:
            m = await client.send_message(ch, cmt, reply_to=POST_ID)
            rec["comment_id"] = m.id
            rec["comment"] = cmt
        except Exception as e:
            rec["comment_error"] = repr(e)[:150]
        print(f"[{acct}] reaction={rec.get('reaction')} comment={rec.get('comment_id')}", flush=True)
        return rec
    except Exception as e:
        rec["error"] = repr(e)[:200]
        return rec
    finally:
        try:
            await client.disconnect()
        except Exception:
            pass
        for suf in ("", "-journal"):
            try:
                os.remove(dst + suf)
            except Exception:
                pass

async def main():
    if not CHANNEL or not POST_ID:
        raise RuntimeError("Isi dulu CHANNEL dan POST_ID di KONFIG.")
    accounts = []
    for f in sorted(os.listdir(SESSION_DIR)):
        if f.endswith(".session") and not f.endswith(".session-journal"):
            name = f[:-len(".session")]
            if name != SESSION_MAIN:
                accounts.append(name)
    print(f"Akun: {len(accounts)} — {accounts}")
    sem = asyncio.Semaphore(5)

    async def guarded(a):
        async with sem:
            return await one(a)

    results = await asyncio.gather(*[guarded(a) for a in accounts])
    ok_r = sum(1 for r in results if r.get("reaction"))
    ok_c = sum(1 for r in results if r.get("comment_id"))
    print(f"SELESAI: reaction OK {ok_r}/{len(results)}, komentar OK {ok_c}/{len(results)}")
    json.dump({"channel": CHANNEL, "post_id": POST_ID, "results": results},
              open(os.path.join(LOG_DIR, "grambite_react_comment.json"), "w"), ensure_ascii=False, indent=2)

asyncio.run(main())
