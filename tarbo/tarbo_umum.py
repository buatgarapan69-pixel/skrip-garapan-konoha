#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TARBO STAR ERAN (@Tarbo_Star_Eran_bot) — skrip umum 1 akun (UNTUK ORANG LAIN).
Alur: /start pakai link referral kamu -> join 7 channel syarat -> klik Claim
-> menu terbuka -> cek saldo + referral.

GRATIS saja: tanpa top-up, tanpa deposit, tanpa wallet berisi dana.
JANGAN isi data orang lain di sini. Isi 3 hal di bawah dengan data KAMU:
  - API_ID / API_HASH dari https://my.telegram.org (akun Telegram kamu sendiri)
  - SESSION_NAME = nama file session Telethon kamu (mis. "akun1")
  - MY_REF = ID Telegram kamu (angka, untuk link referral kamu sendiri).
    Kalau kosong, bot jalan tanpa referral (tetap dapat menu, tanpa bonus ref).
Cara jalan:
  pip install telethon
  python3 tarbo_umum.py
"""
import asyncio
import sys

# ================= ISI DENGAN DATA KAMU =================
API_ID = 0          # <-- isi: angka dari https://my.telegram.org
API_HASH = ""       # <-- isi: 32 karakter hex dari https://my.telegram.org
SESSION_NAME = ""   # <-- isi: nama session, mis. "akun1"
MY_REF = ""         # <-- isi: ID Telegram kamu (angka saja), boleh kosong
# =========================================================

BOT = "Tarbo_Star_Eran_bot"

# 7 channel syarat (gate bot — link ini diberikan botnya sendiri ke semua user).
# 6 channel privat via invite + 1 channel publik.
INVITE_HASHES = [
    "mwHxEsNmesg3OWM1",
    "92FG4iw0bYg2MGY1",
    "NM3e1TzEdFwxMTU1",
    "o9SzdQd2QBw4YjQ9",
    "lqJJHboFO8hlMDZl",
    "SkAUmghhZCw3NDc9",
]
PUBLIC_CHANNEL = "EarnxBySaiyab"


def check_config():
    if not API_ID or not API_HASH or not SESSION_NAME:
        print("ISI DULU API_ID, API_HASH, dan SESSION_NAME di atas.")
        print("API_ID/API_HASH didapat gratis di https://my.telegram.org")
        sys.exit(1)


async def main():
    from telethon import TelegramClient
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.tl.functions.messages import ImportChatInviteRequest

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

    # Join 6 channel privat
    for h in INVITE_HASHES:
        try:
            await client(ImportChatInviteRequest(hash=h))
            print("Join privat OK:", h)
        except Exception as e:
            print("Join privat (mungkin sudah member):", h, str(e)[:100])
        await asyncio.sleep(2)

    # Join 1 channel publik
    try:
        ent = await client.get_entity(PUBLIC_CHANNEL)
        await client(JoinChannelRequest(ent))
        print("Join publik OK: @" + PUBLIC_CHANNEL)
    except Exception as e:
        print("Join publik (mungkin sudah member):", str(e)[:100])
    await asyncio.sleep(3)

    # /start lagi -> pesan gate -> klik Claim
    await client.send_message(bot, "/start")
    await asyncio.sleep(9)
    gate = None
    async for m in client.iter_messages(bot, limit=4):
        if m.reply_markup and "Join All Channels" in (m.message or ""):
            gate = m
            break
    if gate is not None:
        for ri, row in enumerate(gate.reply_markup.rows):
            for bi, b in enumerate(row.buttons):
                if (b.text or "").strip().lower() == "claim":
                    await gate.click(ri, bi)
                    print("Claim diklik.")
        await asyncio.sleep(9)
        await client.send_message(bot, "/start")
        await asyncio.sleep(9)

    # Cek saldo + referral
    for t in ["\U0001f465 Account", "\U0001f4ee Referral"]:
        await client.send_message(bot, t)
        await asyncio.sleep(8)
        async for m in client.iter_messages(bot, limit=2):
            print("---", t, "->", (m.message or "")[:400].replace("\n", " | "))
            break

    print("Selesai. Link referral kamu ada di balasan Referral di atas.")
    print("Min WD: 3 Stars (fee 2%). WD minta @username / link post,")
    print("status pending approval admin. Payout BELUM TERBUKTI — jangan")
    print("anggap pasti bayar sebelum ada yang landing.")
    await client.disconnect()


asyncio.run(main())
