#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TREASURE HUNT — Mining USDT Gratis Tiap 2 Jam.
Skrip untuk orang lain. SATU perintah: python3 treasurehunt_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Panduan daftar + earn (langkah di bot @treasure_hunt12_bot).
  [02] Kalkulator koin -> USDT + target min WD.
  [03] Info referral + milestone undang teman.
  [04] Info WD + peringatan wallet TON terkunci permanen.

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA nomor HP/OTP/deposit.

FAKTA (30 Nov 2026, terverifikasi Tim Konoha):
  - Bot: @treasure_hunt12_bot, Mini App "Play" (treasuremine.fun).
  - Gratis: mining + check-in + misi + iklan, tanpa deposit.
  - Mining: 80 koin / 2 jam (Lv.1) — klaim tiap 2 jam.
  - Check-in: 5 koin / hari. Misi: 10 koin / misi. Iklan: 15 koin.
  - Kurs: 1 koin = $0,00003 USDT -> 1.000 koin = ~$0,03.
  - Min WD: 1.000 koin (~$0,03 USDT via TON).
  - WD butuh alamat wallet TON, dan alamat itu TERKUNCI PERMANEN
    begitu WD pertama diajukan (tidak bisa diganti). Pastikan
    alamatnya benar sebelum WD pertama!
  - Referral: 100 koin per teman yang join lewat link kamu.
    Milestone: 5 teman = 100 koin, 10 = 200, 25 = 500, 50 = 1.500.
  - Bukti tim kami: Naruto 2.795 koin (~$0,08), 27 referral,
    fleet 27/27 terdaftar, total saldo fleet 7.015 koin.
  - JUJUR: payout BELUM TERBUKTI (belum ada WD yang landing).
    Min WD rendah, tapi jangan anggap duit sampai terbukti cair.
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
G = "\033[1;38;5;46m"
Y = "\033[93m"
B = "\033[1;38;5;27m"
WHITE = "\033[1;38;5;231m"
GRAY = "\033[38;5;240m"
BOLD = "\033[1m"
RESET = "\033[0m"

WIDTH = min(shutil.get_terminal_size((80, 24)).columns, 85)

BOT = "@treasure_hunt12_bot"
BOT_URL = "https://t.me/treasure_hunt12_bot"
APP_URL = "https://t.me/treasure_hunt12_bot/Play"
RATE = 0.00003        # USDT per koin
MIN_WD = 1000         # koin
MINE_PER_2H = 80      # koin per klaim mining Lv.1
CHECKIN_PER_DAY = 5   # koin
MISSION = 10          # koin per misi
AD = 15               # koin per iklan
REF_PER_JOIN = 100    # koin per referral join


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
        "████████╗██████╗ ███████╗ █████╗ ███████╗██╗   ██╗██████╗ ███████╗",
        "╚══██╔══╝██╔══██╗██╔════╝██╔══██╗██╔════╝██║   ██║██╔══██╗██╔════╝",
        "   ██║   ██████╔╝█████╗  ███████║███████╗██║   ██║██████╔╝█████╗  ",
        "   ██║   ██╔══██╗██╔══╝  ██╔══██║╚════██║██║   ██║██╔══██╗██╔══╝  ",
        "   ██║   ██║  ██║███████╗██║  ██║███████║╚██████╔╝██║  ██║███████╗",
        "   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝",
    ]
    print()
    for row in art:
        center(row, RED)
    print()
    center("H U N T", Y)
    center("MINING USDT GRATIS TIAP 2 JAM", WHITE)
    print()
    line("─", DRED)


def pause():
    input(GRAY + "\n  [Enter untuk kembali ke menu] " + RESET)


def menu_panduan():
    clear()
    banner()
    print(WHITE + "\n  [01] PANDUAN DAFTAR + EARN" + RESET)
    print(GRAY + "  Bot: @treasure_hunt12_bot — Mini App \"Play\"" + RESET)
    print()
    slow("  1. Buka " + BOT_URL + " , tekan START.", W)
    slow("  2. Tekan tombol \"Play Treasure Hunt\" untuk buka Mini App.", W)
    slow("  3. Klaim mining tiap 2 jam (80 koin / klaim, Lv.1).", W)
    slow("  4. Klaim check-in harian (5 koin / hari).", W)
    slow("  5. Kerjakan misi (10 koin / misi) + tonton iklan (15 koin).", W)
    slow("  6. Undang teman: 100 koin per join + bonus milestone.", W)
    print()
    print(Y + "  Earn per hari (rajin klaim tiap 2 jam):" + RESET)
    print(W + "    Mining  : 12 klaim x 80  = 960 koin" + RESET)
    print(W + "    Check-in: 5 koin" + RESET)
    print(W + "    Misi    : 10 koin / misi (13-15 misi tersedia)" + RESET)
    print(W + "    Iklan   : 15 koin / iklan" + RESET)
    print()
    print(R + "  JUJUR: payout BELUM TERBUKTI. Min WD rendah (~$0,03)," + RESET)
    print(R + "  tapi jangan anggap duit sampai ada WD yang landing." + RESET)
    pause()


def menu_kalkulator():
    clear()
    banner()
    print(WHITE + "\n  [02] KALKULATOR KOIN -> USDT + TARGET WD" + RESET)
    print(GRAY + f"  Kurs: 1 koin = ${RATE} USDT | Min WD: {MIN_WD} koin (~${MIN_WD * RATE:.2f})" + RESET)
    print()
    try:
        saldo = float(input(W + "  Saldo koin kamu sekarang: " + RESET).strip() or "0")
    except ValueError:
        print(R + "  Input bukan angka." + RESET)
        pause()
        return
    usdt = saldo * RATE
    print()
    print(G + f"  Saldo kamu: {saldo:,.0f} koin = ${usdt:.4f} USDT" + RESET)
    if saldo >= MIN_WD:
        print(G + f"  SUDAH BISA WD! Lebih {saldo - MIN_WD:,.0f} koin di atas min WD." + RESET)
    else:
        sisa = MIN_WD - saldo
        print(Y + f"  Kurang {sisa:,.0f} koin lagi ke min WD." + RESET)
        klaim = sisa / MINE_PER_2H
        print(W + f"  = ~{klaim:.1f} klaim mining (tiap 2 jam, Lv.1)." + RESET)
        print(W + f"  = ~{klaim * 2:.0f} jam mining saja (optimis, tanpa misi/iklan)." + RESET)
        print(W + f"  Check-in saja (5/hari): ~{sisa / CHECKIN_PER_DAY:.0f} hari — lambat!" + RESET)
        print(W + "  Tips: misi + iklan + referral jauh lebih cepat." + RESET)
    print()
    print(GRAY + "  Contoh: 2.795 koin = $0,08 | 7.015 koin = $0,21 | 10.000 koin = $0,30" + RESET)
    pause()


def menu_referral():
    clear()
    banner()
    print(WHITE + "\n  [03] REFERRAL + MILESTONE" + RESET)
    print()
    slow("  Link ref kamu ada di dalam Mini App (menu undang teman).", W)
    slow("  Tiap teman join lewat link kamu: +100 koin.", W)
    print()
    print(Y + "  Bonus milestone (klaim di menu referral):" + RESET)
    print(W + "    5 teman  -> +100 koin" + RESET)
    print(W + "    10 teman -> +200 koin" + RESET)
    print(W + "    25 teman -> +500 koin" + RESET)
    print(W + "    50 teman -> +1.500 koin" + RESET)
    print()
    print(G + "  Bukti tim kami (30 Nov 2026): 27 referral = 2.700 koin." + RESET)
    print(GRAY + "  Catatan: referral aktif 0 — bonus masuk saat join, bukan" + RESET)
    print(GRAY + "  saat temanmu mining. Milestone tetap bisa diklaim." + RESET)
    pause()


def menu_wd():
    clear()
    banner()
    print(WHITE + "\n  [04] INFO WD + PERINGATAN WALLET" + RESET)
    print()
    print(G + f"  Min WD: {MIN_WD} koin (~${MIN_WD * RATE:.2f} USDT via TON)." + RESET)
    print()
    slow("  1. Buka menu Withdraw di Mini App.", W)
    slow("  2. Masukkan alamat wallet TON kamu (untuk terima USDT).", W)
    slow("  3. WD jumlah minimal dulu (1.000 koin) untuk tes.", W)
    print()
    print(R + "  ⚠️  PERINGATAN PENTING:" + RESET)
    print(R + "  Alamat wallet TON TERKUNCI PERMANEN begitu WD pertama" + RESET)
    print(R + "  diajukan — TIDAK BISA DIGANTI. Cek huruf demi huruf" + RESET)
    print(R + "  sebelum submit. Salah alamat = saldo hilang." + RESET)
    print()
    print(Y + "  Status payout: BELUM TERBUKTI (30 Nov 2026)." + RESET)
    print(Y + "  Belum ada WD tim kami yang landing. WD pertama = tes." + RESET)
    pause()


def menu():
    while True:
        banner()
        print()
        print(WHITE + "  [01] Panduan daftar + earn" + RESET)
        print(WHITE + "  [02] Kalkulator koin -> USDT + target WD" + RESET)
        print(WHITE + "  [03] Info referral + milestone" + RESET)
        print(WHITE + "  [04] Info WD + peringatan wallet" + RESET)
        print(GRAY + "  [05] Keluar" + RESET)
        print()
        line("─", DRED)
        try:
            pil = input(W + "\n  Pilih [1-5]: " + RESET).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if pil == "1":
            menu_panduan()
        elif pil == "2":
            menu_kalkulator()
        elif pil == "3":
            menu_referral()
        elif pil == "4":
            menu_wd()
        elif pil == "5":
            print(G + "\n  Sampai jumpa, happy hunting! ⛏️" + RESET)
            break
        else:
            print(R + "  Pilihan tidak dikenal, coba 1-5." + RESET)
            time.sleep(1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print("Pakai: python3 treasurehunt_umum.py  (lalu pilih menu di dalam)")
        sys.exit(0)
    loading("Memuat panduan Treasure Hunt")
    menu()
