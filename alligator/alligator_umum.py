#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ALLIGATOR (@AlligatorAppBot) — skrip umum 1 akun (UNTUK ORANG LAIN).
Alur: /start pakai link referral kamu -> join 3 channel syarat -> klik
"I'm subscribed" -> menu terbuka -> klaim 0,25 DOGE -> cek saldo.

GRATIS saja: tanpa top-up, tanpa deposit, tanpa wallet berisi dana.
JANGAN isi data orang lain di sini. Isi 4 hal di bawah dengan data KAMU:
  - API_ID / API_HASH dari https://my.telegram.org (akun Telegram kamu sendiri)
  - SESSION_NAME = nama file session Telethon kamu (mis. "akun1")
  - MY_REF = ID Telegram kamu (angka, untuk link referral kamu sendiri).
    Kalau kosong, bot jalan tanpa referral (tetap dapat menu, tanpa bonus ref).
Cara jalan:
  pip install telethon
  python3 alligator_umum.py
"""
import asyncio
import sys

# ================= ISI DENGAN DATA KAMU =================
API_ID = 0          # <-- isi: angka dari https://my.telegram.org
API_HASH = ""       # <-- isi: 32 karakter hex dari https://my.telegram.org
SESSION_NAME = ""   # <-- isi: nama session, mis. "akun1"
MY_REF = ""         # <-- isi: ID Telegram kamu (angka saja), boleh kosong
# =========================================================

BOT = "AlligatorAppBot"
CHANNELS = ["AlligatorApp", "Acronummol", "zuzurx"]


def check_config():
    if not API_ID or not API_HASH or not SESSION_NAME:
        print("ISI DULU API_ID, API_HASH, dan SESSION_NAME di atas.")
        print("API_ID/API_HASH didapat gratis di https://my.telegram.org")
        sys.exit(1)


def btn_data(b):
    # Telethon 1.46: tombol inline baru (KeyboardInlineButton) simpan
    # callback di b.type.data; Telethon lama di b.data.
    t = getattr(b, "type", None)
    if t is not None and hasattr(t, "data"):
        return t.data
    return getattr(b, "data", None)


async def main():
    from telethon import TelegramClient
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.tl.functions.messages import GetBotCallbackAnswerRequest

    check_config()
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.connect()
    me = await client.get_me()
    print("Login sebagai:", me.id, me.username)
    bot = await client.get_entity(BOT)

    start_cmd = f"/start {MY_REF}" if MY_REF else "/start"
    await client.send_message(bot, start_cmd)
    print("Terkirim:", start_cmd)
    await asyncio.sleep(10)

    # Join 3 channel syarat
    for ch in CHANNELS:
        try:
            ent = await client.get_entity(ch)
            await client(JoinChannelRequest(ent))
            print("Join OK: @" + ch)
        except Exception as e:
            print("Join (mungkin sudah member): @" + ch, str(e)[:100])
        await asyncio.sleep(2)

    # Klik "I'm subscribed" di pesan registrasi
    reg = None
    async for m in client.iter_messages(bot, limit=4):
        if m.message and "Subscribe to all the resources" in m.message:
            reg = m
            break
    if reg is not None and reg.reply_markup:
        for row in reg.reply_markup.rows:
            for b in row.buttons:
                if "subscribed" in (b.text or "").lower():
                    dd = btn_data(b)
                    try:
                        if dd is not None:
                            await client(GetBotCallbackAnswerRequest(
                                peer=bot, msg_id=reg.id, data=dd))
                        else:
                            await reg.click()
                        print("Tombol I'm subscribed diklik.")
                    except Exception as e:
                        print("Klik subscribed gagal:", str(e)[:100])
        await asyncio.sleep(9)

    # Klaim 0,25 DOGE
    await client.send_message(bot, "Alligator \U0001f40a")
    await asyncio.sleep(8)
    async for m in client.iter_messages(bot, limit=2):
        print("--- Klaim ->", (m.message or "")[:300].replace("\n", " | "))
        break

    # Cek saldo + link referral
    await client.send_message(bot, "Account")
    await asyncio.sleep(8)
    async for m in client.iter_messages(bot, limit=2):
        print("--- Account ->", (m.message or "")[:400].replace("\n", " | "))
        break

    print("Selesai. Klaim 0,25 DOGE, cooldown ~1 jam, ulangi tiap jam.")
    print("Min WD: 20 DOGE. WD butuh alamat DOGE native (awalan D...).")
    print("Alamat BEP20 (0x...) DITOLAK bot. Payout BELUM TERBUKTI — jangan")
    print("anggap pasti bayar sebelum ada WD yang landing.")
    await client.disconnect()


asyncio.run(main())
