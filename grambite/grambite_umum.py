#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GRAMBITE (@GrambiteaiBot) — Earn Free TON via iklan + referral + tugas.
1 PERINTAH: python3 grambite_umum.py [--auto]
Menu bernomor di dalam skrip. Cron: --auto (profil + 3 iklan earn + 3 iklan WD).
Gaya: MARKAS TIM KONOHA CYBER EDITION (merah/kuning/hijau/biru).

CARA KERJA (gratis, tanpa top-up):
- /start pakai link referral (punya sendiri / teman), join 7 channel syarat
  (6 publik + 1 Dev Channel via invite, butuh approve admin — bisa makan
  waktu berjam-jam, sabar + klik CHECK AGAIN berkala).
- Watch and Earn: 100 iklan = 1 TON.
- AutoPay WD: tonton 10 iklan LEWAT MENU WD SENDIRI (counter terpisah!)
  untuk membuka kunci penarikan.
- Referral: 0,04 Gram per referral (GRAM di bot ini = TON).
- Daily Tasks: 1 tugas (Kashiva +0,05 Gram) — butuh daftar + kirim
  screenshot dashboard secara MANUAL, tidak otomatis di skrip ini.
- JANGAN klik tombol "Claim 0.1 Gram" di My Profile: itu cross-promo ke
  bot lain (GitcoinMiningBot), bukan bagian Grambite.

Payout BELUM TERBUKTI (per 29 Nov 2026): channel Payment Proof bot ini
mencurigakan (banyak "Payment Failed" tapi saldo tetap terpotong).
Jangan anggap sudah pasti bayar sebelum ada WD yang landing on-chain.
Output JSON: ./logs/grambite_umum_YYYYMMDD_HHMM.json
"""
import argparse, asyncio, json, os, random, re, shutil, sys, time, urllib.request, uuid
from datetime import datetime
# ============================== KONFIG — ISI DULU ==============================
API_ID = 0            # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""         # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (./sessions/utama.session)
REF_UID = ""          # <-- isi: Telegram user ID kamu (angka) — untuk link referral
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

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(BASE_DIR, "sessions")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

BOT = "GrambiteaiBot"
DEV_INVITE = "nG6MeUR6-YhjOGM0"
MUST_JOIN = ["Coming2040", "pandalooker20", "cryptotechdealss",
             "opayeagle", "LordFoxUpdate", "Comings7oon"]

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
        " ██████╗ ██████╗  █████╗ ███╗   ███╗██████╗ ██╗████████╗███████╗",
        "██╔════╝ ██╔══██╗██╔══██╗████╗ ████║██╔══██╗██║╚══██╔══╝██╔════╝",
        "██║  ███╗██████╔╝███████║██╔████╔██║██████╔╝██║   ██║   █████╗  ",
        "██║   ██║██╔══██╗██╔══██║██║╚██╔╝██║██╔══██╗██║   ██║   ██╔══╝  ",
        "╚██████╔╝██║  ██║██║  ██║██║ ╚═╝ ██║██████╔╝██║   ██║   ███████╗",
        " ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═════╝ ╚═╝   ╚═╝   ╚══════╝",
    ]
    print()
    for row in art:
        center(row, RED)
        time.sleep(0.05)
    print()
    center("☠ GRAMBITE — EARN FREE TON ☠", W)
    center("HACKER BY ADMIN KONOHA", R)
    center("[ DARK CYBER NETWORK ]", GRAY)
    line()

# ============================== LOGIKA BOT ==============================
def clean(o):
    if isinstance(o, bytes):
        return o.decode(errors="ignore")
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return o

def make_ua(seed):
    rng = random.Random("grambite-ua-" + seed)
    models = ["SM-A546B", "SM-S918B", "Pixel 7", "Pixel 8", "23049PCD8G",
              "CPH2451", "V2230", "RMX3741", "SM-A346E", "2210132G"]
    model = rng.choice(models)
    aver = rng.choice(["13", "13", "14", "14", "12"])
    chrome = rng.randint(118, 131)
    return (f"Mozilla/5.0 (Linux; Android {aver}; {model}) AppleWebKit/537.36 "
            f"(KHTML, like Gecko) Chrome/{chrome}.0.0.0 Mobile Safari/537.36")

def hit_url(url, ua):
    """Buka URL iklan (GET, ikut redirect). Return True kalau HTTP 200."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": ua})
        with urllib.request.urlopen(req, timeout=25) as r:
            r.read(2048)
            return r.status == 200
    except Exception as e:
        print(Y + f"  [!] hit iklan gagal: {e}" + RESET, flush=True)
        return False

class Grambite:
    def __init__(self):
        self.client = None
        self.bot = None
        self.me = None
        self.res = {"bot": BOT, "steps": []}

    async def connect(self):
        src = os.path.join(SESSION_DIR, SESSION_NAME + ".session")
        if not os.path.exists(src):
            raise RuntimeError(f"Session tidak ketemu: {src}\nBuat dulu dengan Telethon (login nomor HP kamu sendiri).")
        tmpdir = os.path.join(BASE_DIR, ".tmp")
        os.makedirs(tmpdir, exist_ok=True)
        self.tmp = os.path.join(tmpdir, SESSION_NAME + ".session")
        shutil.copyfile(src, self.tmp)
        api_id, api_hash = cred_resolve(SESSION_NAME)
        self.client = TelegramClient(self.tmp, api_id, api_hash)
        await self.client.connect()
        if not await self.client.is_user_authorized():
            raise RuntimeError("Session belum login / kedaluwarsa. Login ulang dulu.")
        self.me = await self.client.get_me()
        self.bot = await self.client.get_entity(BOT)
        try:
            await self.client(UnblockRequest(id=InputPeerUser(self.bot.id, self.bot.access_hash)))
        except Exception:
            pass
        self.seen = set()
        async for m in self.client.iter_messages(self.bot, limit=5):
            self.seen.add(m.id)
        print(G + f"[+] Login: @{self.me.username} (id {self.me.id})" + RESET, flush=True)

    async def close(self):
        try:
            if self.client:
                await self.client.disconnect()
        except Exception:
            pass
        for suf in ("", "-journal"):
            try:
                os.remove(self.tmp + suf)
            except Exception:
                pass

    async def new_msgs(self, limit=10):
        out = []
        async for m in self.client.iter_messages(self.bot, limit=limit):
            if m.id not in self.seen:
                self.seen.add(m.id)
                out.append(m)
        return list(reversed(out))

    def dump(self, m):
        return {"id": m.id, "text": (m.message or "")[:2000]}

    async def step(self, name, coro=None, wait=7):
        if coro is not None:
            await coro()
        await asyncio.sleep(wait)
        msgs = await self.new_msgs()
        self.res["steps"].append({"name": name, "replies": [self.dump(m) for m in msgs]})
        for m in msgs:
            print("  " + (m.message or "")[:500].replace("\n", "\n  "), flush=True)
        return msgs

    def find_url(self, msgs):
        for m in msgs:
            if m.reply_markup:
                for row in m.reply_markup.rows:
                    for b in row.buttons:
                        bd = clean(b.to_dict())
                        u = bd.get("url") or (bd.get("type") or {}).get("url")
                        if u and u.startswith("http"):
                            return u
        return None

    async def click_sub(self, text_sub, limit=15):
        needle = text_sub.lower()
        async for m in self.client.iter_messages(self.bot, limit=limit):
            if not m.reply_markup:
                continue
            for ri, row in enumerate(m.reply_markup.rows):
                for bi, b in enumerate(row.buttons):
                    if needle in (b.text or "").lower():
                        r = await m.click(ri, bi)
                        return m, r
        return None, None

    async def watch_one_ad(self):
        """Klik tombol Watch Ad -> buka URL iklan -> tunggu verifikasi.
        Return (ok, watched_text)."""
        m, r = await self.click_sub("watch ad")
        if m is None:
            return False, "tombol Watch Ad tidak ketemu"
        await asyncio.sleep(3)
        msgs = await self.new_msgs()
        url = None
        if isinstance(r, str) and r.startswith("http"):
            url = r
        if not url:
            url = self.find_url(msgs)
        if not url:
            return False, "URL iklan tidak ketemu"
        try:
            wv = await self.client(RequestWebViewRequest(peer=self.bot, bot=self.bot,
                platform="android", from_bot_menu=False, url=url))
            hit_url(wv.url, make_ua(str(self.me.id)))
        except Exception as e:
            return False, f"webview gagal: {e}"
        await asyncio.sleep(20)
        msgs2 = await self.new_msgs()
        txt = " ".join((mm.message or "") for mm in msgs2)
        ok = "Ad Watched Successfully" in txt or "Ads Watched Verified" in txt
        return ok, txt[:300]

    async def do_start(self):
        print(C + "\n[*] /start + join channel syarat..." + RESET, flush=True)
        param = f" {REF_UID}" if REF_UID else ""
        await self.step("/start", lambda: self.client.send_message(self.bot, "/start" + param))
        for ch in MUST_JOIN:
            try:
                ent = await self.client.get_entity(ch)
                await asyncio.sleep(1)
                await self.client(JoinChannelRequest(ent))
                print(G + f"  [+] Join @{ch}" + RESET, flush=True)
            except Exception as e:
                if "already a participant" in repr(e).lower():
                    print(G + f"  [=] Sudah join @{ch}" + RESET, flush=True)
                else:
                    print(Y + f"  [!] @{ch}: {repr(e)[:120]}" + RESET, flush=True)
            await asyncio.sleep(2)
        try:
            await self.client(ImportChatInviteRequest(DEV_INVITE))
            print(G + "  [+] Dev Channel: masuk langsung" + RESET, flush=True)
        except Exception as e:
            if "InviteRequestSent" in repr(e):
                print(Y + "  [!] Dev Channel: request terkirim, tunggu approve admin (bisa berjam-jam)" + RESET, flush=True)
            elif "already a participant" in repr(e).lower():
                print(G + "  [=] Dev Channel: sudah member" + RESET, flush=True)
            else:
                print(Y + f"  [!] Dev Channel: {repr(e)[:150]}" + RESET, flush=True)
        m, _ = await self.click_sub("CHECK")
        if m is not None:
            msgs = await self.step("CHECK", None, wait=8)
            txt = " ".join((mm.message or "") for mm in msgs)
            if "watch an ads" in txt.lower():
                ok, tail = await self.watch_one_ad()
                print((G + "  [+] Iklan gate terverifikasi" if ok else Y + "  [!] Iklan gate belum terverifikasi") + RESET, flush=True)
                msgs = await self.step("pasca-iklan-gate", None, wait=6)
                txt = " ".join((mm.message or "") for mm in msgs)
            if "All Channels Joined" in txt or "Access Granted" in txt or "✨" in txt:
                print(G + "  [+] GATE LOLOS — menu terbuka" + RESET, flush=True)
                self.res["gate"] = "MENU_OK"
            elif "Access Restricted" in txt:
                print(Y + "  [!] GATE TERKUNCI — Dev Channel belum di-approve. Coba lagi nanti." + RESET, flush=True)
                self.res["gate"] = "GATED"
            else:
                print(Y + "  [?] Status gate tidak jelas, cek manual di Telegram." + RESET, flush=True)
                self.res["gate"] = "UNKNOWN"

    async def do_profile(self):
        print(C + "\n[*] My Profile..." + RESET, flush=True)
        msgs = await self.step("My Profile", lambda: self.client.send_message(self.bot, "My Profile"))
        for m in msgs:
            t = m.message or ""
            if "Balance" in t:
                self.res["profile"] = t[:800]
        return msgs

    async def do_earn_ads(self, n=3):
        print(C + f"\n[*] Watch and Earn — {n}x iklan (target 100 iklan = 1 TON)..." + RESET, flush=True)
        ok_n = 0
        for i in range(n):
            await self.client.send_message(self.bot, "Watch and Earn")
            await asyncio.sleep(5)
            await self.new_msgs()
            ok, tail = await self.watch_one_ad()
            m = re.search(r"Total Watched: (\d+)/100", tail)
            print((G + f"  [+] Iklan {i+1}/{n} OK" if ok else Y + f"  [!] Iklan {i+1}/{n} gagal") +
                  (f" — {m.group(0)}" if m else "") + RESET, flush=True)
            if ok:
                ok_n += 1
            await asyncio.sleep(3)
        self.res["earn_ads_ok"] = ok_n
        return ok_n

    async def do_wd_ads(self, n=3):
        print(C + f"\n[*] Iklan WD — {n}x (butuh 10x untuk buka kunci WD)..." + RESET, flush=True)
        ok_n = 0
        for i in range(n):
            await self.client.send_message(self.bot, "AutoPay Ton Withdrawal")
            await asyncio.sleep(6)
            await self.new_msgs()
            ok, tail = await self.watch_one_ad()
            m = re.search(r"Progress: (\d+)/10", tail)
            print((G + f"  [+] Iklan WD {i+1}/{n} OK" if ok else Y + f"  [!] Iklan WD {i+1}/{n} gagal") +
                  (f" — Progress {m.group(1)}/10" if m else "") + RESET, flush=True)
            if ok:
                ok_n += 1
            await asyncio.sleep(3)
        self.res["wd_ads_ok"] = ok_n
        return ok_n

    async def do_wd_check(self):
        print(C + "\n[*] Cek menu AutoPay Ton Withdrawal..." + RESET, flush=True)
        msgs = await self.step("WD check", lambda: self.client.send_message(self.bot, "AutoPay Ton Withdrawal"))
        for m in msgs:
            t = m.message or ""
            if "Progress" in t or "Minimum" in t or "Min" in t:
                self.res["wd_menu"] = t[:800]
        return msgs

    def save(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M")
        out = os.path.join(LOG_DIR, f"grambite_umum_{ts}.json")
        json.dump(self.res, open(out, "w"), ensure_ascii=False, indent=2)
        print(G + f"\n[+] Bukti: {out}" + RESET, flush=True)

async def run_auto():
    g = Grambite()
    await g.connect()
    try:
        await g.do_start()
        await g.do_profile()
        await g.do_earn_ads(3)
        await g.do_wd_ads(3)
        await g.do_wd_check()
        g.save()
    finally:
        await g.close()

async def amain():
    banner()
    loading("Menghubungkan ke Grambite")
    g = Grambite()
    await g.connect()
    try:
        while True:
            print()
            line("─", GRAY)
            print(R + "  [01]" + RESET + W + " Daftar + lewati gate (join channel + CHECK)" + RESET)
            print(R + "  [02]" + RESET + W + " My Profile (saldo + link referral)" + RESET)
            print(R + "  [03]" + RESET + W + " Tonton iklan earn (100 iklan = 1 TON)" + RESET)
            print(R + "  [04]" + RESET + W + " Tonton iklan WD (10x buka kunci WD)" + RESET)
            print(R + "  [05]" + RESET + W + " Cek menu WD + profil (semua)" + RESET)
            print(R + "  [06]" + RESET + W + " Keluar" + RESET)
            ch = input(G + "\n  ➤ PILIH MENU » " + W).strip()
            if ch in ("1", "01"):
                await g.do_start()
            elif ch in ("2", "02"):
                await g.do_profile()
            elif ch in ("3", "03"):
                try:
                    n = int(input("  Jumlah iklan (default 3): ").strip() or "3")
                except ValueError:
                    n = 3
                await g.do_earn_ads(n)
            elif ch in ("4", "04"):
                try:
                    n = int(input("  Jumlah iklan WD (default 3): ").strip() or "3")
                except ValueError:
                    n = 3
                await g.do_wd_ads(n)
            elif ch in ("5", "05"):
                await g.do_wd_check()
                await g.do_profile()
            elif ch in ("6", "06"):
                print(G + "  Keluar." + RESET)
                break
            else:
                print(R + "  [!] Pilihan tak dikenal." + RESET)
            g.save()
    finally:
        await g.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true", help="mode cron: tanpa menu")
    args = ap.parse_args()
    if args.auto:
        asyncio.run(run_auto())
        return
    asyncio.run(amain())

if __name__ == "__main__":
    main()
