#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NSNYANGSHICHANG — ToNanyang TGB prediction market (@nsnyangshichang_bot).
Sumber: @AirdropPandaa msg 10530, 30 Nov 2026 20:06 WIB.
CONTOH HASIL (probe 30 Nov 2026, API https://huanledou-market.vercel.app):
- Daftar gratis: +500 TGB (register) +200 TGB (start_bot) +1 Gram (signup).
- Check-in harian +100 TGB (streak Day 3 +200, Day 7 +600).
- Tap crowd mining +10 TGB/tap, maks 1.500 TGB/hari, klaim via claim-all.
- Mining harian otomatis 1% saldo tiap 12:00 SGT.
- Prediksi: beli Yes/No event, harga = probabilitas, menang dibayar 1 TGB/saham.
  Contoh test bet: 100 TGB -> 100,5 saham Google Yes @99,48,
  settle otomatis (via Polymarket).
- Gram: klaim threshold (TANPA potong TGB, 1x per tier): saldo >=2.000 TGB -> 1 Gram,
  >=10.000 TGB -> 5 Gram, >=50.000 TGB -> 10 Gram. Min WD 10 Gram, fee 0,
  WD manual admin max 24 jam ke wallet TON (bind 1x, tak bisa ganti).
- Referral: +200 TGB per teman join+buka situs, +300 TGB per first bet
  (>=100 TGB), +0,1 Gram per teman yg first bet (maks 5/hari, klaim max 7 hari).
- PERINGATAN IP: server membandingkan IP overlap ("IP 重叠会先挂起复核",
  abuse = reward hangus) — JANGAN daftarkan banyak akun dari 1 IP yang sama
  untuk referral (reward ditahan/ hangus, akun utama bisa kena).
  Skrip ini SATU AKUN SAJA (akun utama). Fleet referral TIDAK disediakan.
- Payout BELUM TERBUKTI (contoh: Gram 1/10, WD pertama masih jauh).
  Perkiraan solo: ~1.600 TGB/hari -> 10.000 TGB ~6 hari (Gram 7),
  50.000 TGB ~4 minggu (Gram 17 -> WD). BUKAN instan — grind.
- CARA PAKAI: isi MAIN_TG_ID + REF_LINK di bawah, lalu python3 nsnyang_umum.py.
  Menu [3]-[4] (posting + laporan) butuh setup Telegram sendiri (sesi Telethon
  + apicred/tgsession) — lewati kalau tidak ada.
SATU perintah, pilih opsi di dalam (aturan 25 Nov 22:10 WIB):
  python3 nsnyang_umum.py [--auto = daily run, buat cron]
Menu: [1] Status [2] Daily run [3] Post Konoha + reaksi + komen
      [4] Laporan Markas [0] Keluar
Gaya: template DANGER HACKER / Cyber Edition v15.
JANGAN pakai Might/Orochimaru/Shikamaru (mati), Pejurup (inactive).
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, "/root/hatake/tools")

# ---------------------------------------------------------------- warna v15
R = "\033[91m"
RED = "\033[38;5;196m"
DRED = "\033[38;5;124m"
W = "\033[1;38;5;231m"
G = "\033[1;38;5;46m"
B = "\033[1;38;5;27m"
Y = "\033[93m"
GRAY = "\033[38;5;240m"
BOLD = "\033[1m"
RESET = "\033[0m"
WIDTH = 80

BASE = "https://huanledou-market.vercel.app"
WEBAPP = "https://tonanyang.cc/webapp/"
BOT = "nsnyangshichang_bot"
KONOHA_CH = 3719779597
MARKAS_CH = 4343223926
ROOT = Path("/root/hatake")
GARAPAN_DIR = ROOT / "garapan" / "nsnyang"
LOG_DIR = ROOT / "logs"
NARUTO_JSON = LOG_DIR / "nsnyang_naruto.json"
DAILY_JSON = LOG_DIR / "nsnyang_daily.json"
POST_JSON = LOG_DIR / "nsnyang_konoha_post.json"
PHOTO = str(GARAPAN_DIR / "bot_photo.jpg")
WIB = timezone(timedelta(hours=7))

MAIN_TG_ID = 0  # <-- ISI ID TELEGRAM AKUN UTAMAMU (angka, lihat @userinfobot)
REF_LINK = "https://t.me/nsnyangshichang_bot?start=ref_KODE_REF_KAMU_DI_SINI"  # <-- ISI KODE REF KAMU
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")
TAP_DAY_CAP_TGB = 1500
TAP_BATCH = 25

FLEET = ["Asuma", "Choji", "Gaara", "Hashirama", "Hinata", "Hiruzen", "Ino",
         "Iruka", "Itachi", "Jiraiya", "Kakashi", "Kankuro", "Kiba",
         "Kurenai", "Kushina", "Madara", "Marila", "Minato", "Neji", "Obito",
         "Rock", "Sakura", "Sasuke", "Shino", "Temari", "Tenten", "Tobirama",
         "Tsunade"]
COMMENT_NAMES = [n for n in FLEET if n != "Tobirama"]  # Tobirama tak bisa komen
EMOJIS = ["👍", "❤️", "🔥", "😁", "🤩", "🙏", "👌", "🎉", "😍", "🤝", "😎"]

CAPTION = """🎲 NSNYANGSHICHANG — PREDIKSI PASAR, KUMPULIN GRAM GRATIS!

Cara daftar:
1. Buka https://t.me/nsnyangshichang_bot?start=ref_KODE_REF_KAMU_DI_SINI
2. Start bot, dapat 500 TGB + 1 Gram
3. Check-in harian + tap mining

Cara earn:
Check-in +100 TGB/hari, tap mining +10 TGB (maks 1.500/hari), prediksi event menang dapat TGB. Saldo 2.000 TGB klaim 1 Gram, 10.000 TGB klaim 5 Gram, 50.000 TGB klaim 10 Gram.

Min WD:
10 Gram (≈ Rp150rb), fee 0, WD manual admin max 24 jam ke wallet TON. Payout BELUM TERBUKTI — gratis, tanpa deposit."""

COMMENTS = [
    "Gas, prediksi gratis dapat Gram",
    "Daftar langsung dapat 500 TGB",
    "Check-in harian +100 TGB",
    "Tap mining +10 TGB, gampang",
    "Prediksi event, menang dapat TGB",
    "Gratis tis, tanpa deposit",
    "Saldo 2.000 TGB klaim 1 Gram",
    "Min WD 10 Gram, fee 0",
    "Udah daftar, saldo jalan",
    "Event-nya banyak, tinggal pilih",
    "Tanpa modal, gas NSNYANG",
    "Tap-tap doang dapat TGB",
    "Prediksi BTC, Fed, AI semua ada",
    "Udah check-in hari ini",
    "Gram gratis, kumpulin dari sekarang",
    "Bot-nya aktif, rame yang klaim",
    "Daftar via bot, langsung jalan",
    "TGB-nya bisa ditukar Gram",
    "Udah masuk, tinggal grind harian",
    "Min WD jelas, 10 Gram",
    "Prediksi Google menang kemarin",
    "Gas mumpung awal banget",
    "Tanpa depo, langsung gas",
    "Check-in + tap, tiap hari jalan",
    "Udah daftar, semoga WD pertama cair",
    "Event baru tiap hari, gas terus",
    "Gratis, tanpa wallet berisi dana",
]


def banner():
    print(RED + "═" * WIDTH + RESET)
    print(RED + "  ☠  NSNYANGSHICHANG — TONANYANG TGB PREDICTION MARKET  ☠" + RESET)
    print(RED + "═" * WIDTH + RESET)
    print(GRAY + "  Bot: @nsnyangshichang_bot | API: huanledou-market.vercel.app" + RESET)
    print(GRAY + "  Naruto solo (fleet referral DITAHAN: server cek IP overlap)" + RESET)
    print(RED + "═" * WIDTH + RESET)


# ---------------------------------------------------------------- API client
def get_initdata():
    """Ambil initData segar via Telethon RequestWebView (sesi Naruto, copy /tmp)."""
    from apicred import resolve as resolve_creds
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestWebViewRequest
    src = "/root/hatake/session/Naruto.session"
    d = "/tmp/nsnyang_run"
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, "Naruto.session")
    shutil.copyfile(src, dst)
    api_id, api_hash = resolve_creds("Naruto")
    client = TelegramClient(dst, api_id, api_hash)

    async def _go():
        await client.connect()
        try:
            me = await client.get_me()
            assert me.id == MAIN_TG_ID, "bukan akun utama: %s" % me.id
            bot = await client.get_entity(BOT)
            r = await client(RequestWebViewRequest(peer=bot, bot=bot, platform="android",
                                                   from_bot_menu=False, url=WEBAPP))
            frag = urllib.parse.urlparse(r.url).fragment
            initdata = urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0]
            assert initdata, "initData kosong"
            return initdata
        finally:
            await client.disconnect()

    try:
        return asyncio.run(_go())
    finally:
        for suf in ("", "-journal"):
            try:
                os.remove(dst + suf)
            except Exception:
                pass


class Api:
    def __init__(self, initdata):
        self.init = initdata

    def call(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(BASE + path, data=data, method=method)
        req.add_header("X-Telegram-Init-Data", self.init)
        req.add_header("User-Agent", UA)
        req.add_header("Accept", "application/json")
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode(errors="ignore"))
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="ignore")
            try:
                return {"http_status": e.code, **json.loads(raw)}
            except Exception:
                return {"http_status": e.code, "raw": raw[:500]}
        except Exception as e:
            return {"error": repr(e)}

    def me(self):
        return self.call("GET", "/api/webapp/me")

    def gram_wallet(self):
        return self.call("GET", "/api/webapp/gram/wallet")

    def prizes(self):
        return self.call("GET", "/api/webapp/prizes")

    def account(self):
        return self.call("GET", "/api/webapp/account?limit=5&offset=0")


def do_status(api):
    me = api.me()
    gw = api.gram_wallet()
    pr = api.prizes()
    acc = api.account()
    print(f"\n  {W}NARUTO — @{me.get('username')} (id {me.get('tg_id')}){RESET}")
    print(f"  TGB: {me.get('balance')} (frozen {me.get('frozen')}) | "
          f"check-in: {'bisa' if me.get('can_checkin') else 'sudah hari ini'}")
    print(f"  Gram: {gw.get('available')} / min WD {gw.get('min')} | fee {gw.get('fee')} | "
          f"wallet: {gw.get('wallet') or 'belum bind'}")
    for p in pr.get("prizes", []):
        print(f"  Prize {p.get('gram')} Gram: saldo >={p.get('cost')} TGB | "
              f"punya: {p.get('my_count')}x | diklaim {p.get('redeemed_count')} org")
    pos = acc.get("positions", [])
    for x in pos:
        print(f"  Posisi: {x.get('market_name')} {x.get('qty')} saham @ {x.get('avg_cost')} "
              f"| settle: event {x.get('event_id')}")
    out = {"ran_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB"),
           "me": me, "gram_wallet": gw, "prizes": pr, "positions": pos}
    NARUTO_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"  {G}[✓] Disimpan: {NARUTO_JSON}{RESET}")
    return out


def do_daily(api):
    log = {"ran_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB"),
           "steps": {}}
    me0 = api.me()
    log["steps"]["balance_awal"] = me0.get("balance")
    print(f"\n  Saldo awal: {me0.get('balance')} TGB | Gram: "
          f"{api.gram_wallet().get('available')}")
    # 1. check-in
    if me0.get("can_checkin"):
        r = api.call("POST", "/api/webapp/checkin", {})
        log["steps"]["checkin"] = r
        print(f"  Check-in: {json.dumps(r, ensure_ascii=False)[:200]}")
    else:
        print("  Check-in: sudah hari ini, skip")
        log["steps"]["checkin"] = "sudah"
    # 2. taps (batch 25 + claim-all)
    total_tap = 0
    for batch in range(6):  # maks 150 tap = 1.500 TGB/hari
        ok_batch = 0
        for _ in range(TAP_BATCH):
            r = api.call("POST", "/api/webapp/crowd-dig/tap", {})
            if not r.get("ok"):
                print(f"  Tap STOP: {json.dumps(r, ensure_ascii=False)[:200]}")
                log["steps"]["tap_stop"] = r
                break
            ok_batch += 1
            total_tap += 1
            time.sleep(1.2)
        r = api.call("POST", "/api/webapp/crowd-dig/claims/claim-all?all=1", {})
        print(f"  Tap batch {batch + 1}: {ok_batch} tap, claim-all: "
              f"{json.dumps(r, ensure_ascii=False)[:200]}")
        if ok_batch < TAP_BATCH:
            break
        if total_tap >= TAP_DAY_CAP_TGB // 10:
            break
    log["steps"]["taps"] = total_tap
    # 3. gram-bonus claim (kalau ada teman yg first bet)
    r = api.call("POST", "/api/webapp/agent/gram-bonus/claim", {})
    log["steps"]["gram_bonus_claim"] = r
    print(f"  Gram-bonus claim: {json.dumps(r, ensure_ascii=False)[:200]}")
    # 4. klaim prize Gram kalau threshold tercapai
    me1 = api.me()
    pr = api.prizes()
    claimed = []
    for p in pr.get("prizes", []):
        if (p.get("my_count") or 0) == 0 and (me1.get("balance") or 0) >= (p.get("cost") or 0):
            r = api.call("POST", "/api/webapp/prizes/%s/redeem" % p["id"], {"contact": ""})
            claimed.append({"prize_id": p["id"], "gram": p.get("gram"), "res": r})
            print(f"  Klaim prize {p.get('gram')} Gram: {json.dumps(r, ensure_ascii=False)[:200]}")
    log["steps"]["prize_claims"] = claimed
    me2 = api.me()
    gw2 = api.gram_wallet()
    log["steps"]["balance_akhir"] = me2.get("balance")
    log["steps"]["gram_akhir"] = gw2.get("available")
    print(f"\n  {G}SELESAI: TGB {me0.get('balance')} -> {me2.get('balance')} "
          f"(+{total_tap * 10} tap) | Gram {gw2.get('available')}{RESET}")
    DAILY_JSON.write_text(json.dumps(log, indent=2, ensure_ascii=False))
    print(f"  {G}[✓] Disimpan: {DAILY_JSON}{RESET}")
    return log


# ---------------------------------------------------------------- posting
def session_copy(name):
    from tgsession import load_session
    src = load_session(name)
    if isinstance(src, str):
        dst = "/tmp/nsnyang_post_%s.session" % name
        shutil.copyfile(src, dst)
        return dst
    return src


async def react_one(name, emoji, sem, post_id):
    from apicred import resolve as resolve_creds
    from telethon import TelegramClient
    from telethon.tl.functions.messages import SendReactionRequest
    from telethon.tl.types import ReactionEmoji
    res = {"account": name, "emoji": emoji, "ok": False, "error": None}
    async with sem:
        client = None
        try:
            api_id, api_hash = resolve_creds(name)
            sess = session_copy(name)
            client = TelegramClient(sess, api_id, api_hash)
            await asyncio.wait_for(client.connect(), timeout=90)
            me = await asyncio.wait_for(client.get_me(), timeout=30)
            if me is None:
                res["error"] = "get_me None"
                return res
            await asyncio.wait_for(client(SendReactionRequest(peer=KONOHA_CH, msg_id=post_id,
                                            reaction=[ReactionEmoji(emoticon=emoji)])), timeout=60)
            res["ok"] = True
        except Exception as e:
            res["error"] = "%s: %s" % (type(e).__name__, str(e)[:150])
        finally:
            if client:
                try:
                    await client.disconnect()
                except Exception:
                    pass
        return res


async def comment_one(name, text, sem, post_id):
    from apicred import resolve as resolve_creds
    from telethon import TelegramClient
    res = {"account": name, "ok": False, "error": None}
    async with sem:
        client = None
        try:
            api_id, api_hash = resolve_creds(name)
            sess = session_copy(name)
            client = TelegramClient(sess, api_id, api_hash)
            await asyncio.wait_for(client.connect(), timeout=90)
            me = await asyncio.wait_for(client.get_me(), timeout=30)
            if me is None:
                res["error"] = "get_me None"
                return res
            await asyncio.wait_for(client.send_message(KONOHA_CH, text, comment_to=post_id), timeout=60)
            res["ok"] = True
        except Exception as e:
            res["error"] = "%s: %s" % (type(e).__name__, str(e)[:150])
        finally:
            if client:
                try:
                    await client.disconnect()
                except Exception:
                    pass
        await asyncio.sleep(1)
        return res


async def post_konoha_async():
    from apicred import resolve as resolve_creds
    from telethon import TelegramClient
    n = len(CAPTION)
    print(f"  Caption: {n} karakter (wajib 473-621)")
    assert 473 <= n <= 621, "caption %d di luar 473-621" % n
    api_id, api_hash = resolve_creds("Naruto")
    sess = session_copy("Naruto")
    client = TelegramClient(sess, api_id, api_hash)
    await client.connect()
    me = await client.get_me()
    assert me.id == MAIN_TG_ID, me.id
    msg = await client.send_file(KONOHA_CH, PHOTO, caption=CAPTION)
    post_id = msg.id
    print(f"  {G}[✓] Konoha msg id: {post_id}{RESET}", flush=True)
    await client.disconnect()

    sem = asyncio.Semaphore(4)
    results = await asyncio.gather(*(react_one(nm, EMOJIS[i % len(EMOJIS)], sem, post_id)
                                     for i, nm in enumerate(FLEET)))
    ok = [r for r in results if r["ok"]]
    bad = [r for r in results if not r["ok"]]
    print(f"  REACTIONS: {len(ok)}/{len(FLEET)} ok", flush=True)
    for r in bad:
        print(f"  FAIL react {r['account']}: {r['error']}", flush=True)

    time.sleep(3)
    cres = await asyncio.gather(*(comment_one(nm, COMMENTS[i], sem, post_id)
                                  for i, nm in enumerate(COMMENT_NAMES)))
    cok = [r for r in cres if r["ok"]]
    cbad = [r for r in cres if not r["ok"]]
    print(f"  COMMENTS: {len(cok)}/{len(COMMENT_NAMES)} ok", flush=True)
    for r in cbad:
        print(f"  FAIL comment {r['account']}: {r['error']}", flush=True)

    summary = {"ran_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB"),
               "channel": KONOHA_CH, "msg_id": post_id,
               "caption_chars": n, "photo": PHOTO, "ref_link": REF_LINK,
               "reactions": {"total": len(FLEET), "ok": len(ok),
                             "failed_names": [r["account"] for r in bad]},
               "comments": {"total": len(COMMENT_NAMES), "ok": len(cok),
                            "failed_names": [r["account"] for r in cbad]},
               "reaction_results": results, "comment_results": cres}
    POST_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"  {G}[✓] Disimpan: {POST_JSON}{RESET}")
    return summary


def post_konoha():
    return asyncio.run(post_konoha_async())


# ---------------------------------------------------------------- laporan Markas
MARKAS_ISI = """🔴 INFO
NSNYANGSHICHANG — prediksi
pasar TGB (ToNanyang).
Bot: @nsnyangshichang_bot
(id 8978106085).

☠️ PROBE — JALAN
Daftar gratis OK: +500 TGB
(register) +200 TGB
(start_bot) +1 Gram.
Check-in +100 TGB OK.
Tap mining +10/tap OK
(maks 1.500 TGB/hari).
Min WD TERVERIFIKASI API:
10 Gram, fee 0, WD manual
admin max 24 jam ke wallet
TON (bind 1x, tak bisa
ganti). Gram via threshold
klaim (tanpa potong TGB):
2.000 TGB -> 1 Gram,
10.000 -> 5 Gram, 50.000
-> 10 Gram.

🟡 FLEET — DITAHAN
Server cek IP overlap
("IP 重叠会先挂起复核",
abuse = reward hangus).
JANGAN uji referral
fleet dari 1 IP.

🛡️ STATUS
GRIND, BUKAN INSTAN.
Solo ~1.600 TGB/hari.
Payout BELUM TERBUKTI.
JANGAN bayar apa pun,
gratis saja."""


def laporan_markas():
    isi_file = GARAPAN_DIR / "nsnyang_markas_isi.txt"
    isi_file.write_text(MARKAS_ISI, encoding="utf-8")
    print(f"  Isi laporan: {isi_file}")
    cmd = [sys.executable, "/root/hatake/markas/markas_send.py",
           "--laporan", "--judul", "NSNYANGSHICHANG", "--file", str(isi_file)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    print(r.stdout)
    print(r.stderr)
    if r.returncode != 0:
        print(f"  {R}[✗] markas_send gagal (rc={r.returncode}){RESET}")
    return r.returncode


# ---------------------------------------------------------------- menu
def menu():
    banner()
    print(f"\n  {W}[1]{RESET} Status Naruto (saldo TGB/Gram, prize, posisi)")
    print(f"  {W}[2]{RESET} Daily run (check-in + tap + claim-all + klaim prize)")
    print(f"  {W}[3]{RESET} Post Konoha + reaksi + komen fleet")
    print(f"  {W}[4]{RESET} Laporan Markas")
    print(f"  {W}[0]{RESET} Keluar")
    try:
        pil = input(f"\n  {B}Pilih [0-4]: {RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        pil = "0"
    return pil


def main():
    auto = "--auto" in sys.argv
    if auto:
        banner()
        print(f"\n  {Y}[AUTO] Daily run...{RESET}")
        init = get_initdata()
        do_daily(Api(init))
        print(f"\n  {G}GOODBYE, MEMBER KONOHA ☠{RESET}")
        return
    while True:
        pil = menu()
        if pil == "0":
            print(f"\n  {G}GOODBYE, MEMBER KONOHA ☠{RESET}")
            break
        if pil in ("1", "2", "3", "4"):
            init = get_initdata()
            api = Api(init)
            if pil == "1":
                do_status(api)
            elif pil == "2":
                do_daily(api)
            elif pil == "3":
                post_konoha()
            elif pil == "4":
                laporan_markas()
        else:
            print(f"  {Y}Pilihan tidak dikenal: {pil}{RESET}")
        input(f"\n  {GRAY}Enter untuk kembali ke menu...{RESET}")


if __name__ == "__main__":
    main()
