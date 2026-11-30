#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MOAI CREW — Free Mint NFT Waitlist (Robinhood Chain).
Skrip untuk orang lain. SATU perintah: python3 moai_crew_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Cek status waitlist (API publik moaicrew.xyz, read-only).
  [02] Submit apply waitlist via API (pakai handle X + wallet EVM
       MILIKMU SENDIRI + link comment & quote X ASLI milikmu).
  [03] Cek referral (lihat status ref code MC-XXXX milikmu).
  [04] Panduan daftar manual (kalau mau isi form di browser).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA referral orang lain. Wallet yang diminta HANYA alamat publik
(0x...), bukan private key.

FAKTA (30 Nov 2026, terverifikasi):
  - Site https://moaicrew.xyz UP, waitlist BUKA, supply 484 NFT.
  - Chain: Robinhood Chain. Free mint, tanggal mint TBA.
  - Tugas X wajib (server-side): follow @moaicrew_rh, like, comment,
    quote postingan kampanye:
    https://x.com/moaicrew_rh/status/2127137793331581049
  - Server MENOLAK apply tanpa commentUrl + quoteUrl ASLI dari
    handle X kamu. JANGAN submit URL palsu — aplikasi bisa ditolak
    saat verifikasi.
  - Anti-bot timing: kirim t ~120 detik sebelum submit (skrip ini
    otomatis pakai t = sekarang - 120 detik).
  - Payout BELUM TERBUKTI. Ini waitlist gratis, bukan janji cuan
    instan. Amankan slot selagi gratis.
"""
import json
import os
import re
import shutil
import sys
import time
import urllib.request
import urllib.error

# ============================== WARNA (Markas Cyber Edition) ==============
R = "\033[91m"
RED = "\033[38;5;196m"
DRED = "\033[38;5;124m"
W = "\033[97m"
G = "\033[92m"
Y = "\033[93m"
C = "\033[96m"
M = "\033[95m"
GRAY = "\033[90m"
BOLD = "\033[1m"
RESET = "\033[0m"

WIDTH = min(shutil.get_terminal_size((80, 24)).columns, 85)

SITE = "https://moaicrew.xyz"
API = "https://moaicrew.xyz/api"
CAMPAIGN_URL = "https://x.com/moaicrew_rh/status/2127137793331581049"
FOLLOW_HANDLE = "moaicrew_rh"
REQUIRED_TASKS = ["follow", "like", "comment", "quote"]
TIMEOUT = 20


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
              "[■■■■■■■□□□]", "[■■■■■■■■□□]", "[■■■■■■■■■□]",
              "[■■■■■■■■■■]"]
    for frame in frames:
        print("\r  " + RED + frame + RESET, end="", flush=True)
        time.sleep(duration / len(frames))
    print(G + "  DONE ✓" + RESET)


def banner():
    clear()
    art = [
        "██╗  ██╗ ██████╗ ███╗   ██╗ ██████╗ ██╗  ██╗ █████╗",
        "██║ ██╔╝██╔═══██╗████╗  ██║██╔═══██╗██║  ██║██╔══██╗",
        "█████╔╝ ██║   ██║██╔██╗ ██║██║   ██║███████║███████║",
        "██╔═██╗ ██║   ██║██║╚██╗██║██║   ██║██╔══██║██╔══██║",
        "██║  ██╗╚██████╔╝██║ ╚████║╚██████╔╝██║  ██║██║  ██║",
        "╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝",
    ]
    print()
    for row in art:
        center(row, RED)
        time.sleep(0.05)
    print()
    center("☠  MARKAS TIM KONOHA  ☠", W)
    center("MOAI CREW — FREE MINT WAITLIST", RED)
    center("[ DARK CYBER NETWORK ]", GRAY)
    print()
    line()


# ============================== API (stdlib) ===============================
def api_get(path):
    req = urllib.request.Request(API + path, headers={
        "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def api_post(path, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(API + path, data=data, headers={
        "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }, method="POST")
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def valid_wallet(addr):
    return re.fullmatch(r"0x[0-9a-fA-F]{40}", addr.strip()) is not None


def valid_x_status_url(url):
    u = url.strip()
    return (u.startswith("https://x.com/") or
            u.startswith("https://twitter.com/")) and "/status/" in u


# ============================== MENU =======================================
def cek_status():
    banner()
    center("STATUS WAITLIST MOAI CREW", RED)
    line()
    try:
        loading("CEK API CONFIG")
        cfg = api_get("/config")
        print(f"\n  {G}Site:{RESET} {W}{SITE}{RESET}")
        print(f"  {G}Waitlist buka:{RESET} {W}{cfg.get('open')}{RESET}")
        print(f"  {G}Sudah berakhir:{RESET} {W}{cfg.get('ended')}{RESET}")
        print(f"  {G}Follow wajib:{RESET} {W}@{cfg.get('followHandle')}{RESET}")
        print(f"  {G}Tugas wajib:{RESET} {W}{', '.join(cfg.get('requiredTasks', []))}{RESET}")
        print(f"  {G}Postingan kampanye:{RESET}\n     {C}{cfg.get('campaignUrl')}{RESET}")
    except Exception as e:
        print(R + f"\n  [!] Gagal baca API config: {e}" + RESET)
        print(GRAY + "      Cek koneksi / buka manual: " + SITE + RESET)
    print()
    print(f"  {GRAY}Supply: 484 NFT, Robinhood Chain, free mint, tanggal TBA.{RESET}")
    print(f"  {GRAY}Payout BELUM TERBUKTI — waitlist gratis, bukan janji cuan.{RESET}")
    h = input(f"\n  {G}Cek status handle/wallet kamu? (kosongkan = lewati){RED} » {W}").strip()
    if h:
        try:
            key = "handle" if not h.startswith("0x") else "wallet"
            st = api_get(f"/status?{key}={h}")
            print(f"\n  {G}Status {key} {h}:{RESET}")
            print("  " + json.dumps(st, indent=2, ensure_ascii=False).replace("\n", "\n  "))
        except Exception as e:
            print(R + f"\n  [!] Gagal cek status: {e}" + RESET)
    input("\n  Tekan ENTER untuk kembali...")


def submit_apply():
    banner()
    center("SUBMIT APPLY WAITLIST", RED)
    line()
    print(f"\n  {Y}⚠ KERJAKAN DULU TUGAS X DI BROWSER/HP:{RESET}")
    print(f"  {W}1. Follow @{FOLLOW_HANDLE}{RESET}")
    print(f"  {W}2. Like postingan kampanye:{RESET}")
    print(f"     {C}{CAMPAIGN_URL}{RESET}")
    print(f"  {W}3. Comment/reply di postingan itu, salin link komentarnya{RESET}")
    print(f"  {W}4. Quote-repost dengan teks:{RESET}")
    print(f"     {GRAY}'Just applied for Moai Crew spot / 484 supply on{RESET}")
    print(f"     {GRAY}Robinhood Chain / Freemint / Apply here: moaicrew.xyz'{RESET}")
    print(f"  {W}5. Salin link quote-nya, lalu isi form di bawah ini.{RESET}")
    print()
    handle = input(f"  {G}Handle X kamu (tanpa @){RED} » {W}").strip().lstrip("@")
    wallet = input(f"  {G}Alamat wallet EVM kamu (0x...){RED} » {W}").strip()
    comment_url = input(f"  {G}Link comment X kamu{RED} » {W}").strip()
    quote_url = input(f"  {G}Link quote X kamu{RED} » {W}").strip()
    ref = input(f"  {G}Kode referral (opsional, kosongkan kalau tidak ada){RED} » {W}").strip()
    if not handle or not valid_wallet(wallet):
        print(R + "\n  [!] Handle kosong atau wallet bukan alamat EVM 0x + 40 hex." + RESET)
        input("\n  Tekan ENTER untuk kembali...")
        return
    if not valid_x_status_url(comment_url) or not valid_x_status_url(quote_url):
        print(R + "\n  [!] Link comment/quote harus URL postingan X asli" + RESET)
        print(R + "      (https://x.com/.../status/<id>). Server menolak URL palsu." + RESET)
        input("\n  Tekan ENTER untuk kembali...")
        return
    payload = {
        "handle": handle,
        "wallet": wallet,
        "tasks": REQUIRED_TASKS,
        "t": int(time.time()) - 120,
        "website": "moaicrew.xyz",
        "commentUrl": comment_url,
        "quoteUrl": quote_url,
    }
    if ref:
        payload["ref"] = ref
    try:
        loading("SUBMIT APPLY KE SERVER")
        res = api_post("/apply", payload)
        print(f"\n  {G}Jawaban server:{RESET}")
        print("  " + json.dumps(res, indent=2, ensure_ascii=False).replace("\n", "\n  "))
        if res.get("ok"):
            print(G + "\n  [✓] APPLY TERKIRIM. Cek ref code kamu:" + RESET)
            try:
                st = api_get(f"/status?wallet={wallet}")
                print("  " + json.dumps(st, indent=2, ensure_ascii=False).replace("\n", "\n  "))
            except Exception as e:
                print(GRAY + f"      (gagal ambil status: {e})" + RESET)
        else:
            print(Y + "\n  [!] Server menolak. Baca pesan error di atas —" + RESET)
            print(Y + "      biasanya karena tugas X belum lengkap / URL tidak" + RESET)
            print(Y + "      terverifikasi. Kerjakan tugas X dulu, lalu coba lagi." + RESET)
    except urllib.error.HTTPError as e:
        print(R + f"\n  [!] HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:500]}" + RESET)
    except Exception as e:
        print(R + f"\n  [!] Gagal submit: {e}" + RESET)
    input("\n  Tekan ENTER untuk kembali...")


def cek_referral():
    banner()
    center("CEK REFERRAL MOAI CREW", RED)
    line()
    code = input(f"\n  {G}Kode referral kamu (format MC-XXXX){RED} » {W}").strip()
    if not code:
        print(Y + "\n  [!] Kode kosong. Dapatkan kode kamu dulu via menu [02]." + RESET)
        input("\n  Tekan ENTER untuk kembali...")
        return
    try:
        loading("CEK REFERRAL")
        res = api_get(f"/ref/{code}")
        print(f"\n  {G}Referral {code}:{RESET}")
        print("  " + json.dumps(res, indent=2, ensure_ascii=False).replace("\n", "\n  "))
    except urllib.error.HTTPError as e:
        print(R + f"\n  [!] HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}" + RESET)
    except Exception as e:
        print(R + f"\n  [!] Gagal cek referral: {e}" + RESET)
    input("\n  Tekan ENTER untuk kembali...")


def panduan_manual():
    banner()
    center("PANDUAN DAFTAR MANUAL", RED)
    line()
    steps = [
        ("1.", f"Buka {SITE} di browser/HP."),
        ("2.", f"Follow @{FOLLOW_HANDLE} di X."),
        ("3.", "Like postingan kampanye:"),
        ("", f"   {CAMPAIGN_URL}"),
        ("4.", "Comment/reply di postingan itu, salin link komentarnya."),
        ("5.", "Quote-repost dengan teks 'Just applied for Moai Crew spot"),
        ("", "   484 supply on Robinhood Chain / Freemint / Apply here: moaicrew.xyz'"),
        ("", "   lalu salin link quote-nya."),
        ("6.", "Isi form di situs: handle X + alamat wallet EVM +"),
        ("", "   tempel commentUrl + quoteUrl, submit."),
        ("7.", "Simpan ref code kamu (format MC-XXXX) — share ke teman"),
        ("", "   buat naik antrean."),
    ]
    print()
    for num, text in steps:
        print(f"  {RED}{num:<3}{RESET}{W}{text}{RESET}")
    print()
    print(f"  {GRAY}Payout BELUM TERBUKTI — waitlist gratis, tanggal mint TBA.{RESET}")
    print(f"  {GRAY}Jangan submit URL X palsu; server memverifikasi semuanya.{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def keluar():
    banner()
    loading("SHUTTING DOWN TERMINAL")
    slow("\n  GOODBYE, MEMBER KONOHA ☠", RED)
    print()
    sys.exit(0)


def main():
    banner()
    loading("INITIALIZING MOAI CREW TERMINAL")
    slow("\n  [✓] SYSTEM READY — API moaicrew.xyz", G)
    time.sleep(0.4)

    while True:
        banner()
        print(f"  {G}SYSTEM: ONLINE{RESET}   {W}SITE: moaicrew.xyz{RESET}")
        print(f"  {GRAY}SUPPLY: 484 NFT  |  CHAIN: ROBINHOOD  |  FREE MINT{RESET}")
        line()
        center("MAIN MENU", RED)
        print()
        menu = [
            ("01", "CEK STATUS WAITLIST"),
            ("02", "SUBMIT APPLY WAITLIST (API)"),
            ("03", "CEK REFERRAL (MC-XXXX)"),
            ("04", "PANDUAN DAFTAR MANUAL"),
            ("05", "KELUAR"),
        ]
        for number, name in menu:
            print(f"  {RED}[{number}]{RESET}  {W}{name}{RESET}")
            time.sleep(0.05)
        print()
        line()
        choice = input(f"\n  {G}➤ PILIH MENU {RED}» {W}").strip()
        if choice in ("1", "01"):
            cek_status()
        elif choice in ("2", "02"):
            submit_apply()
        elif choice in ("3", "03"):
            cek_referral()
        elif choice in ("4", "04"):
            panduan_manual()
        elif choice in ("5", "05"):
            keluar()
        else:
            slow("\n  [!] MENU TIDAK DIKENALI!", R)
            time.sleep(1)


try:
    main()
except KeyboardInterrupt:
    print(RESET + "\n\n  [!] TERMINAL DIHENTIKAN." + R)
    print("  HACKER BY ADMIN KONOHA ☠" + RESET)
