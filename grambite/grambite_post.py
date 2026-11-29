#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GRAMBITE — posting 1x ke channel Telegram (foto profil bot + caption jujur).
1 PERINTAH: python3 grambite_post.py
Caption 473-621 karakter. Foto = foto profil bot (milik proyek), BUKAN banner.
Isi dulu CHANNEL (id channel kamu) + REF_LINK (link referral kamu) di KONFIG.
"""
import asyncio, json, os, shutil, sys
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (./sessions/utama.session)
CHANNEL = None        # <-- isi: id channel Telegram kamu (angka, mis. -1001234567890)
REF_LINK = ""         # <-- isi: link referral kamu, mis. https://t.me/GrambiteaiBot?start=123456789
# =============================================================================

def cred_resolve(name):
    if not API_ID or not API_HASH:
        raise RuntimeError("Isi dulu API_ID dan API_HASH di bagian KONFIG atas skrip ini (https://my.telegram.org/apps)")
    return API_ID, API_HASH

from telethon import TelegramClient

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
PHOTO = os.path.join(LOG_DIR, "grambite_bot_photo.jpg")

CAPTION = f"""🪙 GRAMBITE — GRATIS, NONTON IKLAN DAPAT TON!
Nonton iklan + referral + tugas harian. Bot baru, gate sudah lolos!

📌 Cara Daftar:
1. Klik link ini: {REF_LINK}
2. Join 7 channel syarat (Dev Channel butuh approve admin, sabar!)
3. Klik CHECK, tonton iklan, klik CHECK AGAIN

💸 Cara Earn:
• Nonton iklan: 100 iklan = 1 TON
• Referral: 0,04 Gram/referral
• Tugas harian: Kashiva +0,05 Gram

💵 Min WD: belum terkonfirmasi (WD terkunci sampai 10 iklan WD ditonton)
⚠️ Payout BELUM TERBUKTI — jangan anggap pasti bayar!"""

async def main():
    print("CAPTION LEN:", len(CAPTION))
    assert 473 <= len(CAPTION) <= 621, "panjang caption di luar 473-621"
    if not CHANNEL or not REF_LINK:
        raise RuntimeError("Isi dulu CHANNEL dan REF_LINK di KONFIG.")
    src = os.path.join(SESSION_DIR, SESSION_NAME + ".session")
    tmpdir = os.path.join(BASE_DIR, ".tmp")
    os.makedirs(tmpdir, exist_ok=True)
    tmp = os.path.join(tmpdir, SESSION_NAME + ".session")
    shutil.copyfile(src, tmp)
    api_id, api_hash = cred_resolve(SESSION_NAME)
    client = TelegramClient(tmp, api_id, api_hash)
    await client.connect()
    try:
        me = await client.get_me()
        print(f"Login: @{me.username} (id {me.id})")
        bot = await client.get_entity("GrambiteaiBot")
        p = await client.download_profile_photo(bot, file=PHOTO)
        print("PHOTO:", p)
        ch = await client.get_entity(CHANNEL)
        m = await client.send_file(ch, PHOTO, caption=CAPTION)
        print("POSTED msg id:", m.id)
        back = await client.get_messages(ch, ids=m.id)
        print("VERIFY text len:", len(back.message or ""))
        print("VERIFY media:", type(back.media).__name__ if back.media else None)
        json.dump({"channel": CHANNEL, "msg_id": m.id, "caption_len": len(CAPTION),
                   "verify_len": len(back.message or ""), "media": type(back.media).__name__ if back.media else None,
                   "photo": PHOTO},
                  open(os.path.join(LOG_DIR, "grambite_post.json"), "w"), ensure_ascii=False, indent=2)
        print("JSON:", os.path.join(LOG_DIR, "grambite_post.json"))
    finally:
        await client.disconnect()
        for suf in ("", "-journal"):
            try:
                os.remove(tmp + suf)
            except Exception:
                pass

asyncio.run(main())
