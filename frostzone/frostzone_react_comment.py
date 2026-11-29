#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reaction (11 jenis emoji aman) + komentar (fleet) FROSTZONE.
DIRECT. Naruto ikut reaksi, tanpa komentar.
Tobirama tidak komen. 29 akun fleet, 28 komentar.
Output JSON: ./logs/frostzone_react_comment.json
"""
import asyncio
import json
import shutil
import sys
from pathlib import Path

from telethon import TelegramClient
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps

def resolve_creds(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH
BASE_DIR = Path(__file__).resolve().parent
SESSION_DIR = BASE_DIR / "sessions"
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


CHANNEL_ID = None  # <-- ISI ID channel kamu, contoh: -1001234567890
MSG_ID = 0  # <-- ISI ID pesan postingan garapan kamu
OUT = LOG_DIR / "frostzone_react_comment.json"
# SESSION_DIR sudah didefinisikan di blok BASE_DIR di atas
EMOJIS = ["👍", "❤️", "🔥", "😁", "🤩", "🙏", "👌", "🎉", "😍", "🤝", "😎"]
NO_COMMENT = {"Tobirama"}
EXCLUDE = {"Naruto", "Iruka", "iruka", "Might", "buru"}

COMMENTS = [
    "Daftar gratis, mining langsung jalan, tanpa deposit.",
    "Mining 300 FROST per hari, pelan tapi gratis.",
    "Min WD 10.000 FROST, sekitar 33 hari grind santai.",
    "Akun utama udah 29 referral, semuanya terverifikasi server.",
    "Token $FROST sudah listing di STON.fi, ada harganya.",
    "Tugas join channel 20 FROST, gampang banget.",
    "Daily check-in 5 FROST tiap hari, jangan lupa klaim.",
    "Referral komisi 5%, lumayan kalau bawa teman.",
    "Harga FROST sekarang sekitar $0,005, min WD ~$52.",
    "Syarat WD umur akun 7 hari, fee 5%, jujur di postingan.",
    "Channel payout masih kosong, WD belum terbukti.",
    "Join 3 channel dulu baru mining bisa start.",
    "Mini App-nya jalan lancar, bahasa Rusia tapi gampang.",
    "Fleet udah daftar pakai ref akun utama semua.",
    "Tanpa modal sama sekali, cocok buat grind santai.",
    "Link ref ada di postingan, daftar lewat situ.",
    "Saldo akun utama naik dari mining + daily.",
    "Tugas bio 100 FROST, tinggal taruh username bot di bio.",
    "Hold task sudah dihapus server, nggak usah dipikir.",
    "Likuiditas katanya dikunci, LP token dibakar.",
    "Suplai cuma 200 juta FROST, mint sudah dimatikan.",
    "Yang penting gratis, rugi nol kalau ternyata nggak bayar.",
    "Udah daftar lewat link di postingan, gampang banget.",
    "Mining + tugas + daily, ketiganya jalan bareng tiap hari.",
    "Kalau WD pertama landing, langsung gas referral lagi.",
    "Garapan receh tapi min WD jelas, layak dicoba.",
    "Cek channel payout @FrostZonePay buat bukti bayar.",
    "Proyek baru 26 Nov, masih awal banget, pantau terus.",
]


async def one(name, emoji, comment, do_comment):
    res = {"account": name}
    tmp = Path(f"/tmp/fz_rc_{name.lower()}.session")
    shutil.copy2(SESSION_DIR / f"{name}.session", tmp)
    api_id, api_hash = resolve_creds(name)
    client = TelegramClient(str(tmp.with_suffix("")), api_id, api_hash)
    try:
        await client.connect()
        channel = await client.get_entity(CHANNEL_ID)
        try:
            await client(SendReactionRequest(peer=channel, msg_id=MSG_ID,
                                             reaction=[ReactionEmoji(emoticon=emoji)]))
            res["react"] = emoji
        except Exception as e:
            res["react_err"] = f"{type(e).__name__}: {str(e)[:120]}"
        if do_comment:
            try:
                cmsg = await client.send_message(channel, comment, comment_to=MSG_ID)
                res["comment_msg_id"] = cmsg.id
            except Exception as e:
                res["comment_err"] = f"{type(e).__name__}: {str(e)[:120]}"
    except Exception as e:
        res["connect_err"] = f"{type(e).__name__}: {str(e)[:120]}"
    finally:
        try:
            await client.disconnect()
        except Exception:
            pass
        try:
            tmp.unlink()
        except Exception:
            pass
        try:
            Path(str(tmp) + "-journal").unlink()
        except Exception:
            pass
    return res


async def main():
    if not CHANNEL_ID or not MSG_ID:
        print("ISI dulu CHANNEL_ID dan MSG_ID di atas (ID channel + ID pesan postingan)!", flush=True)
        return
    sessions = sorted(p.name[:-len(".session")] for p in SESSION_DIR.glob("*.session"))
    fleet = [s for s in sessions if s not in EXCLUDE]
    print("FLEET:", len(fleet), fleet, flush=True)
    commenters = [f for f in fleet if f not in NO_COMMENT]
    assert len(COMMENTS) >= len(commenters), "komentar kurang"
    sem = asyncio.Semaphore(5)

    async def run(i, name):
        async with sem:
            emoji = EMOJIS[i % len(EMOJIS)]
            do_comment = name not in NO_COMMENT
            comment = COMMENTS[commenters.index(name)] if do_comment else None
            r = await one(name, emoji, comment, do_comment)
            print(name, "-> react:", r.get("react", r.get("react_err")), "| comment:", "OK" if r.get("comment_msg_id") else r.get("comment_err", "-"), flush=True)
            return r

    results = await asyncio.gather(*[run(i, n) for i, n in enumerate(fleet)])
    nar = await one("Naruto", EMOJIS[len(fleet) % len(EMOJIS)], None, False)
    print("Naruto -> react:", nar.get("react", nar.get("react_err")), flush=True)
    results.append(nar)
    ok_r = sum(1 for r in results if r.get("react"))
    ok_c = sum(1 for r in results if r.get("comment_msg_id"))
    print("REACT OK:", ok_r, "/", len(results), "| COMMENT OK:", ok_c, "/", len(commenters), flush=True)
    print("GAGAL REACT:", [r["account"] for r in results if not r.get("react")], flush=True)
    print("GAGAL KOMEN:", [r["account"] for r in results if r.get("comment_err")], flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"msg_id": MSG_ID, "react_ok": ok_r, "comment_ok": ok_c,
               "results": results}, open(OUT, "w"), ensure_ascii=False, indent=2)
    print("JSON:", str(OUT), flush=True)


asyncio.run(main())
