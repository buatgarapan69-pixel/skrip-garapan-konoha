#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KEYSTROKE SYNDICATE — Free Mint NFT Waitlist Chapter 2 (Robinhood Chain).
Skrip untuk orang lain. SATU perintah: python3 keystroke_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Cek situs waitlist (HTTP status + deteksi kata kunci halaman).
  [02] Panduan daftar manual (5 tugas X + form + captcha Turnstile,
       dikerjakan di browser/HP — captcha TIDAK bisa diotomatisasi).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet.
Pendaftaran penuh dilakukan manual di browser karena form memakai
captcha Turnstile.

FAKTA (30 Nov 2026, terverifikasi):
  - Site https://keystrokenft.xyz/wl — WL Chapter 2 dibuka 28 Nov,
    spot terbatas, Robinhood Chain.
  - Free mint buat GTD (pegang 3+ Keystroke). Kartu WL bisa di-share
    ke X.
  - Tugas X wajib: follow, like, repost, komen, quote.
  - Form minta: handle X + alamat wallet EVM + captcha Turnstile.
  - Payout BELUM TERBUKTI. Ini waitlist gratis, bukan janji cuan
    instan. Tanggal mint TBA.
"""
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

SITE = "https://keystrokenft.xyz/wl"
HOME = "https://keystrokenft.xyz"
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
    center("KEYSTROKE — FREE MINT WAITLIST", RED)
    center("[ DARK CYBER NETWORK ]", GRAY)
    print()
    line()


# ============================== MENU =======================================
def cek_situs():
    banner()
    center("CEK SITUS WAITLIST KEYSTROKE", RED)
    line()
    try:
        loading("CEK " + SITE)
        req = urllib.request.Request(SITE, headers={
            "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36",
        })
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            body = r.read().decode("utf-8", "replace")
            print(f"\n  {G}HTTP status:{RESET} {W}{r.status}{RESET}")
            print(f"  {G}URL final:{RESET} {W}{r.geturl()}{RESET}")
            text = re.sub(r"<[^>]+>", " ", body)
            text = re.sub(r"\s+", " ", text)
            low = text.lower()
            for kata in ["chapter 2", "waitlist", "whitelist", "closed",
                         "sold out", "ended", "coming soon", "mint"]:
                if kata in low:
                    idx = low.find(kata)
                    print(f"  {G}[✓]{RESET} {W}'{kata}'{RESET} {GRAY}...{text[max(0, idx-40):idx+80].strip()}...{RESET}")
            print(f"\n  {GRAY}Panjang halaman: {len(body)} byte.{RESET}")
    except urllib.error.HTTPError as e:
        print(R + f"\n  [!] HTTP {e.code} — halaman error / mungkin sudah tutup." + RESET)
    except Exception as e:
        print(R + f"\n  [!] Gagal buka situs: {e}" + RESET)
        print(GRAY + "      Cek koneksi / buka manual: " + SITE + RESET)
    print()
    print(f"  {GRAY}WL Chapter 2 dibuka 28 Nov 2026, spot terbatas.{RESET}")
    print(f"  {GRAY}Payout BELUM TERBUKTI — waitlist gratis, tanggal mint TBA.{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def panduan_manual():
    banner()
    center("PANDUAN DAFTAR MANUAL", RED)
    line()
    steps = [
        ("1.", "Buka di browser/HP:"),
        ("", f"   {SITE}"),
        ("2.", "Kerjakan 5 tugas X: follow, like, repost, komen, quote"),
        ("", "   postingan kampanye Keystroke."),
        ("3.", "Isi form: handle X kamu + alamat wallet EVM kamu."),
        ("4.", "Selesaikan captcha Turnstile (manual, di browser)."),
        ("5.", "Submit — simpan/screenshot kartu WL kamu."),
        ("6.", "Share kartu WL ke X kalau mau (opsional)."),
        ("", ""),
        ("CATATAN:", "Free mint buat GTD (pegang 3+ Keystroke)."),
        ("", "Spot terbatas, Robinhood Chain, tanggal mint TBA."),
        ("", "Jangan bayar apa pun — pendaftaran ini GRATIS."),
    ]
    print()
    for num, text in steps:
        print(f"  {RED}{num:<8}{RESET}{W}{text}{RESET}")
    print()
    print(f"  {GRAY}Payout BELUM TERBUKTI — waitlist gratis, bukan janji cuan.{RESET}")
    print(f"  {GRAY}Jangan pernah kirim private key / seed phrase ke form apa pun.{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def keluar():
    banner()
    loading("SHUTTING DOWN TERMINAL")
    slow("\n  GOODBYE, MEMBER KONOHA ☠", RED)
    print()
    sys.exit(0)


def main():
    banner()
    loading("INITIALIZING KEYSTROKE TERMINAL")
    slow("\n  [✓] SYSTEM READY", G)
    time.sleep(0.4)

    while True:
        banner()
        print(f"  {G}SYSTEM: ONLINE{RESET}   {W}SITE: keystrokenft.xyz/wl{RESET}")
        print(f"  {GRAY}WL CHAPTER 2  |  ROBINHOOD CHAIN  |  FREE MINT{RESET}")
        line()
        center("MAIN MENU", RED)
        print()
        menu = [
            ("01", "CEK SITUS WAITLIST"),
            ("02", "PANDUAN DAFTAR MANUAL"),
            ("03", "KELUAR"),
        ]
        for number, name in menu:
            print(f"  {RED}[{number}]{RESET}  {W}{name}{RESET}")
            time.sleep(0.05)
        print()
        line()
        choice = input(f"\n  {G}➤ PILIH MENU {RED}» {W}").strip()
        if choice in ("1", "01"):
            cek_situs()
        elif choice in ("2", "02"):
            panduan_manual()
        elif choice in ("3", "03"):
            keluar()
        else:
            slow("\n  [!] MENU TIDAK DIKENALI!", R)
            time.sleep(1)


try:
    main()
except KeyboardInterrupt:
    print(RESET + "\n\n  [!] TERMINAL DIHENTIKAN." + R)
    print("  HACKER BY ADMIN KONOHA ☠" + RESET)
