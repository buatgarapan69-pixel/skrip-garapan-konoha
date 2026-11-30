#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QANTUM ONLINE BOT (@QantumOnline_Bot) — skrip umum 1 akun.
Robot AI kumpulkan GRAM tiap hari, klaim 24 jam sekali.
Min WD live 0,01 GRAM (fee 0,001), WD ke dompet TON.

CARA PAKAI:
  1. pip install telethon
  2. Isi API_ID & API_HASH di bawah (dari https://my.telegram.org, akun kamu sendiri)
  3. Isi REF_CODE kalau mau pakai kode referral teman (contoh "r_123456789").
     Kosongkan ("") kalau daftar tanpa referral.
  4. python3 qantum_umum.py  ->  pilih menu di dalam skrip
  5. Saat pertama jalan, Telethon minta nomor HP + kode OTP Telegram kamu
     (login sekali saja, session tersimpan di file qantum_umum.session).

MENU:
  [1] Daftar + klaim harian (init, collect, rank_claim, state)
  [2] Cek saldo
  [3] Withdraw (minta alamat dompet TON + jumlah, baca kode 6 digit
      dari chat bot, lalu withdraw)
  [4] Keluar

YANG DILAKUKAN SKRIP (gratis, tanpa kirim dana):
  - /start bot (+ referral kalau REF_CODE diisi) + buka Web App
    https://qantum.online/ (initData Telegram kamu sendiri)
  - api init -> collect (klaim penghasilan robot 24 jam) -> rank_claim
    (klaim hadiah milestone power) -> state (saldo + jumlah robot)

YANG TIDAK DILAKUKAN SKRIP (dan jangan dilakukan sembarangan):
  - TIDAK membaca private key, TIDAK mengirim dana apa pun.
  - WD butuh saldo minimal 0,01 GRAM DAN alamat dompet TON kamu sendiri.
    Alamat dompet yang pertama dihubungkan mengunci penarikan 24 jam
    kalau diganti — pastikan alamatnya benar sebelum WD.
  - WD butuh kode 6 digit yang dikirim bot ke chat kamu (skrip membacanya
    otomatis dari chat bot).
  - Upgrade robot bisa bayar dari saldo GRAM (gratis, tanpa top-up) ATAU
    dari dompet TON (berbayar) — skrip ini TIDAK pernah upgrade pakai
    dompet, dan TIDAK pernah top-up.

ANGKA (live dari API, 1 Des 2026):
  - Robot Lv.1: 0,001 GRAM/hari. Klaim tiap 24 jam (penyimpanan penuh
    dalam 24 jam).
  - Undang teman aktif = buka robot baru (maks 10 robot, butuh
    1/3/5/10/25/100/250/500/1000 teman aktif).
  - Upgrade Lv.1 -> Lv.2: 0,01 GRAM dari saldo, hasil 0,002 GRAM/hari.
    Upgrade berlaku 365 hari.
  - Min WD 0,01 GRAM, fee 0,001 GRAM. WD dikirim otomatis 1-5 menit.
  - Payout TERBUKTI BAYAR (1 Des 2026): WD 0,014 GRAM -> 0,013 TON
    landing ke dompet TON dalam 6 detik (tx 7e39a7c1...658893a,
    komen "Qantum W469", terverifikasi di TonAPI).
  - Laju lambat: 1 robot butuh 10 hari ke min WD; 6 robot ~2 hari.

PERINGATAN:
  - JANGAN pakai banyak akun dari 1 IP — 1 akun = 1 IP, atau proxy
    residensial beda per akun. Skrip ini untuk 1 akun saja.
  - Jangan pernah membagikan kode 6 digit WD ke siapa pun.
"""
import asyncio, json, re, sys, urllib.parse, urllib.request

API_ID = 0          # <-- ISI: api_id kamu dari https://my.telegram.org
API_HASH = ""       # <-- ISI: api_hash kamu dari https://my.telegram.org
SESSION_NAME = "qantum_umum"   # file session Telethon kamu
REF_CODE = ""       # <-- ISI kode referral teman, contoh "r_123456789" (boleh kosong)

BOT = "QantumOnline_Bot"
WEBAPP_URL = "https://qantum.online/"
BASE = "https://qantum.online/api.php"
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")
WD_MIN_NANO = 10_000_000  # 0,01 GRAM


def api_call(initdata, action, extra=None):
    body = {"a": action}
    if extra:
        body.update(extra)
    req = urllib.request.Request(
        BASE, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "X-Init-Data": initdata,
                 "User-Agent": UA, "Origin": "https://qantum.online",
                 "Referer": "https://qantum.online/"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"ok": False, "error": "http:" + repr(e)[:200]}


def fmt(nano):
    return f"{int(nano) / 1e9:.9f}".rstrip("0").rstrip(".") or "0"


async def get_initdata():
    from telethon import TelegramClient
    from telethon.tl.functions.messages import RequestWebViewRequest
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    bot = await client.get_entity(BOT)
    if REF_CODE:
        await client.send_message(bot, "/start " + REF_CODE)
    else:
        await client.send_message(bot, "/start")
    await asyncio.sleep(3)
    wv = await client(RequestWebViewRequest(peer=bot, bot=bot, platform="android",
                                           from_bot_menu=False, url=WEBAPP_URL))
    frag = urllib.parse.urlparse(wv.url).fragment
    return urllib.parse.parse_qs(frag).get("tgWebAppData", [None])[0], bot, client


async def daily():
    initdata, _bot, _client = await get_initdata()
    if not initdata:
        print("Gagal ambil initData Web App.")
        return
    ij = api_call(initdata, "init")
    if not ij.get("ok"):
        print("init gagal:", ij.get("error"))
        return
    s = ij.get("s", {})
    print(f"Saldo awal: {fmt(s.get('gram', 0))} GRAM | robot: {len(s.get('robots') or [])} | "
          f"diundang: {s.get('invited')} | aktif: {s.get('active')}")
    cj = api_call(initdata, "collect")
    print("Collect:", "OK dapat", fmt((cj.get("got") or {}).get("amount", 0)), "GRAM"
          if cj.get("ok") else f"gagal {cj.get('error')}")
    rj = api_call(initdata, "rank_claim")
    if rj.get("ok") and rj.get("rank_got"):
        print("Rank claim dapat:", fmt(rj["rank_got"]), "GRAM")
    sj = api_call(initdata, "state")
    s2 = sj.get("s", {})
    print(f"Saldo akhir: {fmt(s2.get('gram', 0))} GRAM | min WD: "
          f"{fmt((s2.get('wd') or {}).get('min', WD_MIN_NANO))} GRAM")


async def check_balance():
    initdata, _bot, _client = await get_initdata()
    if not initdata:
        print("Gagal ambil initData Web App.")
        return
    sj = api_call(initdata, "state")
    s = sj.get("s", {})
    wd = s.get("wd") or {}
    print(f"Saldo: {fmt(s.get('gram', 0))} GRAM | robot: {len(s.get('robots') or [])} | "
          f"diundang: {s.get('invited')} | aktif: {s.get('active')}")
    print(f"Min WD: {fmt(wd.get('min', WD_MIN_NANO))} GRAM | fee: {fmt(wd.get('fee', 0))} GRAM | "
          f"dompet: {s.get('wallet') or '-'}")
    for w in (wd.get("last") or [])[:3]:
        print(f"  WD #{w.get('id')}: {fmt(w.get('amount', 0))} GRAM, status {w.get('status')}, "
              f"tx {str(w.get('tx_hash') or '-')[:16]}")


async def withdraw():
    initdata, bot, client = await get_initdata()
    if not initdata:
        print("Gagal ambil initData Web App.")
        return
    sj = api_call(initdata, "state")
    s = sj.get("s", {})
    gram = int(s.get("gram") or 0)
    print(f"Saldo: {fmt(gram)} GRAM (min WD {fmt(WD_MIN_NANO)} GRAM)")
    if gram < WD_MIN_NANO:
        print("Saldo belum cukup untuk WD.")
        return
    addr = input("Alamat dompet TON kamu (UQ...): ").strip()
    if not addr.startswith("UQ") or len(addr) < 40:
        print("Alamat tidak valid (harus UQ... 48 karakter).")
        return
    amount = input(f"Jumlah GRAM (maks {fmt(gram - 100000)}): ").strip().replace(",", ".")
    try:
        amount_nano = int(float(amount) * 1e9)
    except ValueError:
        print("Jumlah tidak valid.")
        return
    if amount_nano < WD_MIN_NANO or amount_nano > gram - 100000:
        print("Jumlah di luar batas.")
        return
    if (s.get("wallet") or "") != addr:
        wj = api_call(initdata, "wallet", {"address": addr, "app": "Tonkeeper"})
        if not wj.get("ok"):
            print("Gagal hubungkan dompet:", wj.get("error"))
            return
        print("Dompet terhubung:", addr)
    amount_s = f"{amount_nano / 1e9:.9f}".rstrip("0").rstrip(".")
    cj = api_call(initdata, "wd_code", {"amount": amount_s})
    if not cj.get("ok"):
        print("Gagal minta kode WD:", cj.get("error"))
        return
    print("Kode 6 digit dikirim bot ke chat kamu, membacanya...")
    code = None
    for _ in range(10):
        await asyncio.sleep(6)
        async for m in client.iter_messages(bot, limit=3):
            txt = m.message or ""
            mm = re.search(r"(?<!\d)(\d{6})(?!\d)", txt)
            if mm and ("kode" in txt.lower() or amount_s in txt):
                code = mm.group(1)
                break
        if code:
            break
    if not code:
        print("Kode tidak ditemukan. Coba lagi nanti (jangan bagikan kode ke siapa pun).")
        return
    wj2 = api_call(initdata, "withdraw", {"amount": amount_s, "code": code})
    if wj2.get("ok"):
        w = ((wj2.get("s") or {}).get("wd") or {})
        print(f"WD OK: {fmt(amount_nano)} GRAM, fee {fmt((w.get('open') or {}).get('fee', 0))} GRAM, "
              f"status {(w.get('open') or {}).get('status')}")
    else:
        print("WD gagal:", wj2.get("error"))


def menu():
    print("=" * 40)
    print("  QANTUM — SKRIP UMUM (1 AKUN)")
    print("=" * 40)
    while True:
        print("\n[1] Daftar + klaim harian")
        print("[2] Cek saldo")
        print("[3] Withdraw ke dompet TON")
        print("[4] Keluar")
        try:
            pil = input("PILIH MENU >> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBatal.")
            break
        if pil == "1":
            asyncio.run(daily())
        elif pil == "2":
            asyncio.run(check_balance())
        elif pil == "3":
            asyncio.run(withdraw())
        elif pil == "4":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    if not API_ID or not API_HASH:
        print("ISI DULU API_ID & API_HASH di dalam skrip (dari https://my.telegram.org).")
        sys.exit(1)
    menu()
