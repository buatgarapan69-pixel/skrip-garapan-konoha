#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FROSTZONE - posting 1x ke Garapan Konoha (foto profil bot + caption jujur).
29 referral terverifikasi server (hasil tim kami). Min WD 10000 FROST, fee 5%,
umur akun min 7 hari. WD BELUM TERBUKTI (channel payout kosong).
Caption 473-621 karakter.
"""
import asyncio, json, os, shutil, sys
from telethon import TelegramClient

# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps

def cred_resolve(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)


CHANNEL = None  # <-- ISI ID channel/grup kamu, contoh: -1001234567890
OUT = os.path.join(LOG_DIR, "frostzone_post.json")
SRC = os.path.join(SESSION_DIR, "Naruto.session")  # ganti "Naruto" dengan nama file .session kamu
TMP = "/tmp/frostzone_post_naruto.session"
PHOTO = os.path.join(BASE_DIR, "frostzone_bot.jpg")  # opsional: foto profil bot FrostZone, simpan sendiri dengan nama ini; kalau tidak ada, posting teks saja

CAPTION = """❄️ FROSTZONE — MINING $FROST GRATIS!
Mining token $FROST di TON, gratis tanpa deposit. Token sudah listing di STON.fi!

📌 Cara Daftar:
1. Klik link ini: https://t.me/FrostZone_app/ref?startapp=ref_ID_TELEGRAM_KAMU
2. Buka aplikasi & start mining
3. Join 3 channel + klaim tugas

💸 Cara Earn:
• Mining: 300 FROST/hari
• Tugas: 20 FROST, daily 5/hari
• Referral: komisi 5%

💵 Min WD: 10.000 FROST (~$52), fee 5%
⚠️ Syarat WD: umur akun min 7 hari. WD BELUM TERBUKTI — grind ~33 hari, bukan instan!"""


async def main():
    print("CAPTION LEN:", len(CAPTION), flush=True)
    assert 473 <= len(CAPTION) <= 621, "panjang caption di luar 473-621"
    shutil.copy(SRC, TMP)
    api_id, api_hash = cred_resolve("Naruto")
    client = TelegramClient(TMP, int(api_id), str(api_hash))
    await client.start()
    try:
        me = await client.get_me()
        print("ME:", me.id, me.username, flush=True)
        if not CHANNEL:
            print("ISI dulu CHANNEL di atas (ID channel/grup kamu)!", flush=True)
            return
        ch = await client.get_entity(CHANNEL)
        if os.path.exists(PHOTO):
            m = await client.send_file(ch, PHOTO, caption=CAPTION)
        else:
            print("FOTO tidak ada — posting teks saja", flush=True)
            m = await client.send_message(ch, CAPTION)
        print("POSTED msg id:", m.id, flush=True)
        back = await client.get_messages(ch, ids=m.id)
        print("VERIFY text len:", len(back.message or ""), flush=True)
        print("VERIFY media:", type(back.media).__name__ if back.media else None, flush=True)
        json.dump({"channel": CHANNEL, "msg_id": m.id, "caption_len": len(CAPTION),
                   "verify_len": len(back.message or ""), "media": type(back.media).__name__ if back.media else None,
                   "photo": PHOTO},
                  open(OUT, "w"), ensure_ascii=False, indent=2)
        print("JSON:", OUT, flush=True)
    finally:
        await client.disconnect()
        for suf in ("", "-journal"):
            try:
                os.remove(TMP + suf)
            except Exception:
                pass

asyncio.run(main())
