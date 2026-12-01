#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NOTX MINER — skrip umum (1 perintah, menu di dalam).
Bot Telegram mining NOTCOIN (gratis, tanpa deposit).

Fitur: daftar + join channel gate + verify, Daily Bonus, 8 tugas
(join channel + klaim), nonton iklan Server 2 (+2 NOT/iklan,
auto-klaim 30 detik, cooldown ~5 menit, max 10/hari), start mining
(sesi 6 jam), cek saldo/stats, info Withdraw.

Min WD (live dari menu Help bot): 70 NOT s.d. 500 NOT ke wallet TON,
fee 2 NOT. Mining + Withdrawal kebuka setelah nonton 30 iklan.
Payout BELUM terbukti cair (review manual).

Butuh: pip install telethon, lalu apicred.json di folder yang sama:
  {"api_id": 12345678, "api_hash": "abc123..."}
(api_id/api_hash dari https://my.telegram.org)
Saat pertama jalan, masukkan nomor HP + kode login Telegram.
Sesi login tersimpan di notxminer.session (JANGAN dibagikan).

Cara pakai: python3 notxminer_umum.py — lalu pilih menu di dalam.
Referral: daftar pakai link teman (opsional) — saat menu [1] tanya
kode referral, isi user-id teman atau kosongkan.
"""
import asyncio
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from telethon import TelegramClient
    from telethon.errors import FloodWaitError
    from telethon.tl.functions.channels import JoinChannelRequest
except ImportError:
    print("Install dulu: pip install telethon")
    sys.exit(1)

BOT = "NOTX_MINER_BOT"
GATES = ["NOTX_WITHDRAW", "NOTX_AIRDROP"]
BD = timezone(timedelta(hours=6))  # reset harian bot (Bangladesh)
HERE = Path(__file__).resolve().parent
SESSION = str(HERE / "notxminer.session")
CRED = HERE / "apicred.json"


def btns(m):
    out = []
    if m.reply_markup:
        for ri, row in enumerate(m.reply_markup.rows):
            for ci, b in enumerate(row.buttons):
                d = b.to_dict()
                t = d.get("type", {})
                d2 = t.get("data") if isinstance(t, dict) else None
                d2 = d2.decode() if isinstance(d2, bytes) else d2
                out.append((ri, ci, b.text, d2, t.get("url") if isinstance(t, dict) else None))
    return out


class Notx:
    def __init__(self, client):
        self.c = client
        self.bot = None

    async def setup(self):
        self.bot = await self.c.get_entity(BOT)

    async def click_latest(self, data, limit=100):
        async for m in self.c.iter_messages(self.bot, limit=limit):
            if not m.reply_markup:
                continue
            for ri, ci, text, d2, url in btns(m):
                if d2 == data:
                    await m.click(ri, ci)
                    await asyncio.sleep(4)
                    return m.id
        return None

    async def click_on(self, mid, data):
        m = await self.c.get_messages(self.bot, ids=mid)
        if not m or not m.reply_markup:
            return None
        for ri, ci, text, d2, url in btns(m):
            if d2 == data:
                await m.click(ri, ci)
                await asyncio.sleep(4)
                return await self.c.get_messages(self.bot, ids=mid)
        return None

    async def show_latest(self, n=2):
        async for m in self.c.iter_messages(self.bot, limit=n):
            print("---", (m.message or "")[:600].replace("\n", " | "))

    async def register(self, ref=""):
        cmd = "/start %s" % ref if ref else "/start"
        await self.c.send_message(self.bot, cmd)
        await asyncio.sleep(5)
        gate = False
        async for m in self.c.iter_messages(self.bot, limit=3):
            if "Unlock NOTX MINER" in (m.message or ""):
                gate = True
        if gate:
            for ch in GATES:
                try:
                    ent = await self.c.get_entity(ch)
                    await self.c(JoinChannelRequest(ent))
                    print("Join @%s OK" % ch)
                except FloodWaitError as e:
                    print("Join @%s FloodWait %ss — tunggu..." % (ch, e.seconds))
                    await asyncio.sleep(min(e.seconds + 5, 300))
                except Exception as e:
                    print("Join @%s ERR: %r" % (ch, e))
                await asyncio.sleep(4)
            await self.click_latest("verify")
            await asyncio.sleep(3)
        await self.show_latest(2)
        print("Pendaftaran selesai (cek dashboard di atas).")

    async def bonus(self):
        mid = await self.click_latest("bonus")
        if mid:
            m = await self.c.get_messages(self.bot, ids=mid)
            print((m.message or "")[:300])
        else:
            print("Tombol Daily Bonus tidak ketemu (mungkin sudah klaim hari ini).")

    async def tasks(self):
        await self.click_latest("dashboard")
        tmid = await self.click_latest("tasks")
        if tmid is None:
            print("Menu Tasks tidak ketemu.")
            return
        for _ in range(12):
            tmsg = await self.c.get_messages(self.bot, ids=tmid)
            if not tmsg:
                break
            if "All tasks done" in (tmsg.message or ""):
                print("Semua tugas selesai.")
                return
            goes = [(ri, ci, d2) for ri, ci, text, d2, url in btns(tmsg)
                    if d2 and d2.startswith("task_go_")]
            if not goes:
                print("Tidak ada tugas lagi.")
                return
            ri, ci, d2 = goes[0]
            await tmsg.click(ri, ci)
            await asyncio.sleep(4)
            scr = await self.c.get_messages(self.bot, ids=tmid)
            ch_name = None
            if scr and scr.reply_markup:
                for _, _, _, _, url in btns(scr):
                    if url:
                        ch_name = url.rstrip("/").split("/")[-1].split("?")[0]
            if ch_name:
                try:
                    ent = await self.c.get_entity(ch_name)
                    await self.c(JoinChannelRequest(ent))
                    print("Join @%s OK" % ch_name)
                except FloodWaitError as e:
                    print("FloodWait %ss" % e.seconds)
                    await asyncio.sleep(min(e.seconds + 5, 240))
                except Exception as e:
                    print("Join ERR: %r" % e)
                await asyncio.sleep(4)
            cm = await self.click_on(tmid, "task_claim")
            print("Klaim %s: %s" % (d2, ((cm.message or "")[:200] if cm else "-").replace("\n", " | ")))
            await self.click_on(tmid, "tasks")
            await asyncio.sleep(2)

    async def ads(self, target=10):
        """Nonton iklan Server 2 sampai `target` kali / cap harian 10."""
        done = 0
        while done < target:
            mid = await self.click_latest("watchad")
            if mid is None:
                await self.click_latest("dashboard")
                mid = await self.click_latest("watchad")
            if mid is None:
                print("Menu Watch Ad tidak ketemu, coba lagi 60 detik...")
                await asyncio.sleep(60)
                continue
            menu = await self.c.get_messages(self.bot, ids=mid)
            mtext = (menu.message or "") if menu else ""
            if "Next ad in" in mtext:
                m = re.search(r"Next ad in (\d+)m (\d+)s", mtext)
                wait = int(m.group(1)) * 60 + int(m.group(2)) + 10 if m else 310
                print("Cooldown, tunggu %d detik..." % wait)
                await asyncio.sleep(wait)
                continue
            if "Today" in mtext and "/10" in mtext:
                mm = re.search(r"Today \d+/10", mtext)
                if mm and "10/10" in mm.group(0):
                    print("Cap harian 10/10 tercapai (reset 00:00 Bangladesh).")
                    return done
            after = await self.click_on(mid, "watchad_adsg")
            atext = (after.message or "") if after else ""
            if "WATCH ADS 2" not in atext:
                print("Klik iklan tidak merespons, coba lagi 60 detik...")
                await asyncio.sleep(60)
                continue
            print("Iklan diputar, tunggu 35 detik auto-klaim...")
            await asyncio.sleep(35)
            claimed = False
            async for m in self.c.iter_messages(self.bot, limit=4):
                t = m.message or ""
                if "Reward claimed" in t and "WATCH ADS 2" in t:
                    claimed = True
                    print(t.replace("\n", " | ")[:200])
                    break
            if claimed:
                done += 1
                print("Progres iklan: %d/%d" % (done, target))
                await asyncio.sleep(310)
            else:
                print("Klaim belum terlihat, cek lagi 30 detik...")
                await asyncio.sleep(30)
        return done

    async def mining(self):
        await self.click_latest("dashboard")
        mid = await self.click_latest("mining")
        await asyncio.sleep(5)
        if mid:
            m = await self.c.get_messages(self.bot, ids=mid)
            print((m.message or "")[:500])
        else:
            await self.show_latest(2)

    async def stats(self):
        await self.click_latest("dashboard")
        await self.click_latest("stats")
        await asyncio.sleep(2)
        async for m in self.c.iter_messages(self.bot, limit=4):
            if "My stats" in (m.message or ""):
                print(m.message)
                return
        await self.show_latest(2)

    async def withdraw_info(self):
        await self.click_latest("dashboard")
        mid = await self.click_latest("withdraw")
        await asyncio.sleep(4)
        if mid:
            m = await self.c.get_messages(self.bot, ids=mid)
            print((m.message or "")[:800])
            print("\n(Jangan kirim withdraw dari skrip ini — WD direview manual,")
            print("isi alamat wallet TON kamu sendiri di bot kalau saldo >= 70 NOT.)")
        else:
            await self.show_latest(2)


async def main():
    if not CRED.exists():
        print("Buat apicred.json dulu (lihat README):")
        print('  {"api_id": 12345678, "api_hash": "abc123..."}')
        return
    cred = json.load(open(CRED))
    client = TelegramClient(SESSION, cred["api_id"], cred["api_hash"])
    await client.start()
    me = await client.get_me()
    print("Login sebagai: %s (id %s)" % (me.username or me.first_name, me.id))
    nx = Notx(client)
    await nx.setup()
    while True:
        print("\n===== NOTX MINER =====")
        print("[1] Daftar + join channel + verify")
        print("[2] Klaim Daily Bonus (+0,05 NOT/24 jam)")
        print("[3] Selesaikan semua tugas (+2/+3 NOT per tugas)")
        print("[4] Nonton iklan Server 2 (+2 NOT/iklan, max 10/hari)")
        print("[5] Start mining (sesi 6 jam, butuh 30 iklan dulu)")
        print("[6] Cek saldo + stats")
        print("[7] Info Withdraw (min 70 NOT, fee 2 NOT)")
        print("[0] Keluar")
        pilih = input("➤ PILIH MENU » ").strip()
        if pilih == "1":
            ref = input("Kode referral teman (user-id, kosongkan bila tidak ada): ").strip()
            await nx.register(ref)
        elif pilih == "2":
            await nx.bonus()
        elif pilih == "3":
            await nx.tasks()
        elif pilih == "4":
            try:
                n = int(input("Berapa iklan (max 10/hari, default 10)? ") or "10")
            except ValueError:
                n = 10
            await nx.ads(min(n, 10))
        elif pilih == "5":
            await nx.mining()
        elif pilih == "6":
            await nx.stats()
        elif pilih == "7":
            await nx.withdraw_info()
        elif pilih == "0":
            break
        else:
            print("Pilihan tidak dikenal.")
    await client.disconnect()
    print("Selesai.")


if __name__ == "__main__":
    asyncio.run(main())
