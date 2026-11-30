#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SURF & EARN — Kerjain Tugas, Dapat TON (Gratis).
Skrip untuk orang lain. SATU perintah: python3 surfearn_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Panduan daftar + earn (langkah di bot @surf_earn_bot).
  [02] Hitung target WD (berapa koin untuk 0,05 TON / $1 USDT).
  [03] Info WD + fee (TON, USDT, Stars, hadiah).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA nomor HP/OTP/deposit.

FAKTA (30 Nov 2026, terverifikasi Tim Konoha):
  - Bot: @surf_earn_bot — Mini App di surf-earn.top.
  - Gratis: /start, buka Mini App, klaim bonus harian + tugas.
  - Earn: tugas +100 koin (join kanal, situs, game), iklan
    harian 10x = +1.000 koin, bonus harian +20 koin (hari 1),
    referral 100% penghasilan teman dari tugas.
  - Kurs: 1.000.000 koin = 1 TON (saldo 300 koin = 0,0003 TON).
  - Min WD live: 0,05 TON (fee 0,02 TON, terima 0,03 TON)
    atau $1 USDT (fee $0,10, terima $0,90).
  - Daily yang bisa diulang: bonus + 4 daily task = 1.220
    koin/hari (1.000 iklan + 100 share + 100 cek update +
    20 bonus; invite 1 teman +1.000 lagi).
  - JUJUR: payout BELUM TERBUKTI — WD pertama masih menunggu
    saldo cukup (50.000 koin) + landing on-chain.
  - Tugas sekali pakai (join kanal, game) cuma bisa diklaim
    1x — jangan harap bisa diulang tiap hari.
"""
import os
import shutil
import sys
import time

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

BOT = "@surf_earn_bot"
BOT_URL = "https://t.me/surf_earn_bot"
APP_URL = "https://t.me/surf_earn_bot/app"
RATE = 1_000_000       # koin per 1 TON
MIN_WD_COINS = 50_000  # 0,05 TON
MIN_WD_TON = 0.05
FEE_TON = 0.02
MIN_WD_USDT = 1.0
FEE_USDT = 0.10
DAILY_COINS = 1_220    # bonus 20 + daily1 1.000 + daily2 100 + daily4 100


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
        "███████╗██╗   ██╗██████╗ ███████╗",
        "██╔════╝██║   ██║██╔══██╗██╔════╝",
        "███████╗██║   ██║██████╔╝█████╗  ",
        "╚════██║██║   ██║██╔══██╗██╔══╝  ",
        "███████║╚██████╔╝██║  ██║██║     ",
        "╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝     ",
    ]
    print()
    for row in art:
        center(row, RED)
        time.sleep(0.05)
    print()
    center("☠  MARKAS TIM KONOHA  ☠", W)
    center("SURF & EARN — TUGAS DAPAT TON", RED)
    center("[ DARK CYBER NETWORK ]", GRAY)
    print()
    line()


# ============================== MENU =======================================
def panduan():
    banner()
    center("PANDUAN DAFTAR + EARN", RED)
    line()
    steps = [
        ("1.", "Buka bot di Telegram:"),
        ("", f"   {BOT_URL}"),
        ("2.", "Tekan START, lalu buka Mini App (tombol di bot)."),
        ("3.", "Klaim bonus harian (Hari 1 = +20 koin)."),
        ("4.", "Kerjakan daily task: tonton 10 iklan (+1.000),"),
        ("", "   bagikan ke teman (+100), cek pembaruan (+100)."),
        ("5.", "Kerjakan tugas sekali pakai: join kanal (+100),"),
        ("", "   kunjungi situs (+100), tugas game (+100)."),
        ("6.", "Buka menu Teman — di situ ada LINK REF kamu."),
        ("7.", "Bagikan link ref kamu. Kamu dapat 100% dari"),
        ("", "   penghasilan tugas temanmu — mereka tidak"),
        ("", "   kehilangan apa pun."),
        ("8.", "Cek saldo di menu Wallet. Tukar koin -> TON"),
        ("", "   kalau sudah 50.000 koin (0,05 TON)."),
        ("", ""),
        ("CATATAN:", "Gratis — tanpa HP/OTP/deposit. Jangan bayar apa pun"),
        ("", "di luar aplikasi. Tugas yang minta deposit (misal"),
        ("", "isi saldo 0,10 TON) JANGAN diambil."),
        ("", "Payout BELUM TERBUKTI — WD pertama masih ditunggu."),
    ]
    print()
    for num, text in steps:
        print(f"  {RED}{num:<8}{RESET}{W}{text}{RESET}")
    print()
    print(f"  {GRAY}Link ref kamu: {APP_URL}?startapp=r_<ID-TELEGRAM-KAMU>{RESET}")
    print(f"  {GRAY}(Ganti <ID-TELEGRAM-KAMU> dengan ID Telegram kamu.){RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def hitung():
    banner()
    center("HITUNG TARGET WD", RED)
    line()
    print()
    print(f"  {W}Kurs: {RATE:,} koin = 1 TON. Min WD: {MIN_WD_COINS:,} koin (0,05 TON).{RESET}")
    print(f"  {GRAY}Daily yang bisa diulang: {DAILY_COINS:,} koin/hari (bonus + 4 daily task).{RESET}")
    print()
    try:
        raw = input(f"  {G}➤ Saldo koin kamu sekarang (0 kalau baru) » {W}").strip()
        saldo = int(raw) if raw else 0
        if saldo < 0:
            raise ValueError("negatif")
    except ValueError:
        print(R + "\n  [!] Masukkan angka bulat, misal 3120." + RESET)
        input("\n  Tekan ENTER untuk kembali...")
        return
    ton = saldo / RATE
    kurang = max(0, MIN_WD_COINS - saldo)
    hari = -(-kurang // DAILY_COINS) if kurang else 0
    terima_ton = max(0.0, MIN_WD_TON - FEE_TON)
    print()
    print(f"  {G}Saldo kamu: {RESET}{W}{saldo:,} koin (≈ {ton:.4f} TON){RESET}")
    if saldo >= MIN_WD_COINS:
        print(f"  {G}Sudah bisa WD 0,05 TON! Terima bersih {terima_ton:.2f} TON (fee 0,02).{RESET}")
        print(f"  {G}Atau WD $1 USDT, terima bersih ${MIN_WD_USDT - FEE_USDT:.2f} (fee $0,10).{RESET}")
    else:
        print(f"  {Y}Kurang {kurang:,} koin lagi ke min WD.{RESET}")
        print(f"  {Y}Dengan {DAILY_COINS:,} koin/hari: sekitar {hari} hari lagi (daily saja).{RESET}")
        print(f"  {GRAY}Referral mempercepat: tiap teman aktif +1.200 koin/hari ke kamu.{RESET}")
    print()
    print(f"  {GRAY}Contoh tim kami: 39.020 koin (3.120 earn + 34.900 referral + 1.000 daily).{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def info_wd():
    banner()
    center("INFO WD + FEE", RED)
    line()
    print()
    print(f"  {W}Tukar koin -> TON / USDT / Stars / hadiah di menu Wallet.{RESET}")
    print()
    print(f"  {RED}TON{RESET}")
    print(f"  {W}Min WD: 0,05 TON — fee 0,02 TON — terima 0,03 TON.{RESET}")
    print(f"  {W}Butuh 50.000 koin. WD ke alamat wallet TON kamu.{RESET}")
    print()
    print(f"  {G}USDT{RESET}")
    print(f"  {W}Min WD: $1 USDT — fee $0,10 — terima $0,90.{RESET}")
    print()
    print(f"  {Y}STARS / HADIAH{RESET}")
    print(f"  {W}Koin juga bisa ditukar Stars atau hadiah Telegram.{RESET}")
    print(f"  {W}Cek langsung di menu Wallet untuk harga saat ini.{RESET}")
    print()
    print(f"  {Y}Peringatan: payout BELUM TERBUKTI. WD pertama kami{RESET}")
    print(f"  {Y}masih menunggu landing on-chain. Jangan deposit untuk{RESET}")
    print(f"  {Y}mempercepat WD — tidak ada jalan pintas berbayar.{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def keluar():
    banner()
    loading("SHUTTING DOWN TERMINAL")
    slow("\n  GOODBYE, MEMBER KONOHA ☠", RED)
    print()
    sys.exit(0)


def main():
    banner()
    loading("INITIALIZING SURF & EARN TERMINAL")
    slow("\n  [✓] SYSTEM READY", G)
    time.sleep(0.4)

    while True:
        banner()
        print(f"  {G}SYSTEM: ONLINE{RESET}   {W}BOT: {BOT}{RESET}")
        print(f"  {GRAY}1 jt koin = 1 TON  |  MIN WD 0,05 TON  |  PAYOUT BELUM TERBUKTI{RESET}")
        line()
        center("MAIN MENU", RED)
        print()
        menu = [
            ("01", "PANDUAN DAFTAR + EARN"),
            ("02", "HITUNG TARGET WD"),
            ("03", "INFO WD + FEE"),
            ("04", "KELUAR"),
        ]
        for number, name in menu:
            print(f"  {RED}[{number}]{RESET}  {W}{name}{RESET}")
            time.sleep(0.05)
        print()
        line()
        choice = input(f"\n  {G}➤ PILIH MENU {RED}» {W}").strip()
        if choice in ("1", "01"):
            panduan()
        elif choice in ("2", "02"):
            hitung()
        elif choice in ("3", "03"):
            info_wd()
        elif choice in ("4", "04"):
            keluar()
        else:
            slow("\n  [!] MENU TIDAK DIKENALI!", R)
            time.sleep(1)


try:
    main()
except KeyboardInterrupt:
    print(RESET + "\n\n  [!] TERMINAL DIHENTIKAN." + R)
    print("  HACKER BY ADMIN KONOHA ☠" + RESET)
