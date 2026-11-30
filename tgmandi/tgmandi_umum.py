#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TGMANDI — Refer Dapat Akun Telegram (Gratis).
Skrip untuk orang lain. SATU perintah: python3 tgmandi_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Panduan daftar + earn (langkah di bot @TGMandi_bot).
  [02] Hitung target redeem (berapa referral untuk tukar 1 akun).
  [03] Info toko + harga (Server 1 vs Server 2).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA nomor HP/OTP/deposit.

FAKTA (30 Nov 2026, terverifikasi Tim Konoha):
  - Bot: @TGMandi_bot (dukungan: @TGMandiAdmin).
  - Gratis: terima syarat, verifikasi device, masuk menu utama.
  - Earn: 1,50 rupee (Rs1,50) per referral yang join — 100 pertama,
    seterusnya juga Rs1,50. Saldo masuk instan tiap ada yang join.
  - Redeem: saldo ditukar AKUN TELEGRAM di Shop. Termurah ~Rs21
    (1 akun), jadi butuh +-14 referral untuk 1 akun.
  - Server 2 (Good) direkomendasikan; Server 1 (Cheap) berisiko
    tinggi dan TANPA REFUND dalam keadaan apa pun.
  - Bukti tim kami: 27 referral dibayar semua (Rs40,50), sudah
    tukar 1 akun Chile Server 2 seharga Rs21 (receipt RCPT-12595),
    saldo sisa Rs19,50. Akun + file ZIP diterima.
  - JUJUR: reward berupa AKUN TELEGRAM, bukan uang tunai. Tidak ada
    WD uang. Payout uang BELUM ADA — jangan jadikan ini garapan duit.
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

BOT = "@TGMandi_bot"
BOT_URL = "https://t.me/TGMandi_bot"
SUPPORT = "@TGMandiAdmin"
RATE = 1.50          # rupee per referral
MIN_REDEEM = 21.00   # harga akun termurah (Server 2)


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
    center("TGMANDI — REFER DAPAT AKUN", RED)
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
        ("2.", "Tekan START, terima syarat (terms_yes)."),
        ("3.", "Verifikasi device (tombol di bot), masuk menu utama."),
        ("4.", "Buka menu 'Refer & Earn' — di situ ada LINK REF kamu."),
        ("5.", "Bagikan link ref kamu. Tiap teman join + lolos gate,"),
        ("", "   kamu dapat Rs1,50 — masuk instan ke Wallet."),
        ("6.", "Cek saldo di menu 'Wallet'."),
        ("7.", "Tukar di 'Browse Accounts': pilih Server 2, pilih"),
        ("", "   negara, pilih akun, tekan Buy. Akun + file ZIP"),
        ("", "   dikirim bot setelah bayar pakai saldo."),
        ("", ""),
        ("CATATAN:", "Gratis — tanpa HP/OTP/deposit. Jangan bayar apa pun"),
        ("", "di luar saldo referral kamu."),
        ("", "Reward = AKUN TELEGRAM, bukan uang tunai. Server 2"),
        ("", "direkomendasikan; Server 1 TANPA REFUND."),
    ]
    print()
    for num, text in steps:
        print(f"  {RED}{num:<8}{RESET}{W}{text}{RESET}")
    print()
    print(f"  {GRAY}Dukungan bot: {SUPPORT} (jangan kirim data sensitif).{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def hitung():
    banner()
    center("HITUNG TARGET REDEEM", RED)
    line()
    print()
    print(f"  {W}Rate: Rs{RATE:.2f} per referral. Akun termurah: Rs{MIN_REDEEM:.2f}.{RESET}")
    print(f"  {GRAY}1 akun termurah butuh {int(MIN_REDEEM / RATE)} referral (14 x Rs1,50 = Rs21).{RESET}")
    print()
    try:
        raw = input(f"  {G}➤ Jumlah referral kamu sekarang (0 kalau baru) » {W}").strip()
        refs = int(raw) if raw else 0
        if refs < 0:
            raise ValueError("negatif")
    except ValueError:
        print(R + "\n  [!] Masukkan angka bulat, misal 27." + RESET)
        input("\n  Tekan ENTER untuk kembali...")
        return
    saldo = refs * RATE
    bisa = int(saldo // MIN_REDEEM)
    sisa = saldo - bisa * MIN_REDEEM
    kurang = max(0, int(-(-(MIN_REDEEM - saldo) // RATE))) if saldo < MIN_REDEEM else 0
    print()
    print(f"  {G}Saldo kamu: {RESET}{W}Rs{saldo:.2f}{RESET}")
    print(f"  {G}Bisa tukar: {RESET}{W}{bisa} akun termurah{RESET}  {GRAY}(sisa Rs{sisa:.2f}){RESET}")
    if saldo < MIN_REDEEM:
        print(f"  {Y}Kurang {kurang} referral lagi untuk 1 akun (Rs{MIN_REDEEM:.2f}).{RESET}")
    else:
        print(f"  {G}Sudah bisa tukar {bisa} akun — pilih Server 2 di Shop.{RESET}")
    print()
    print(f"  {GRAY}Contoh tim kami: 27 ref = Rs40,50 -> 1 akun Chile Rs21, sisa Rs19,50.{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def info_toko():
    banner()
    center("INFO TOKO + HARGA", RED)
    line()
    print()
    print(f"  {W}Toko: {BOT} -> Browse Accounts -> pilih server.{RESET}")
    print()
    print(f"  {RED}SERVER 1 - CHEAP (HIGH RISK){RESET}")
    print(f"  {W}Harga paling murah, tapi akun bisa logout / kena ban{RESET}")
    print(f"  {W}cepat. NO REFUND dalam keadaan apa pun.{RESET}")
    print()
    print(f"  {G}SERVER 2 - GOOD (RECOMMENDED){RESET}")
    print(f"  {W}Harga lebih tinggi, kualitas lebih bagus, umur lebih{RESET}")
    print(f"  {W}panjang. Akun termurah ~Rs21 (contoh: Chile).{RESET}")
    print()
    print(f"  {GRAY}Harga per negara beda-beda; cek langsung di Shop.{RESET}")
    print(f"  {GRAY}Detail akun yang ditampilkan sebelum beli: negara,{RESET}")
    print(f"  {GRAY}tipe (Registered), asal (Auto-Registered), tanggal{RESET}")
    print(f"  {GRAY}upload, terakhir aktif, Premium, chat, spam block,{RESET}")
    print(f"  {GRAY}2FA, email. Selalu baca detail sebelum tekan Buy.{RESET}")
    print()
    print(f"  {Y}Peringatan: jangan beli dari Server 1 kalau tidak siap{RESET}")
    print(f"  {Y}kehilangan saldo — tidak ada refund.{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def keluar():
    banner()
    loading("SHUTTING DOWN TERMINAL")
    slow("\n  GOODBYE, MEMBER KONOHA ☠", RED)
    print()
    sys.exit(0)


def main():
    banner()
    loading("INITIALIZING TGMANDI TERMINAL")
    slow("\n  [✓] SYSTEM READY", G)
    time.sleep(0.4)

    while True:
        banner()
        print(f"  {G}SYSTEM: ONLINE{RESET}   {W}BOT: {BOT}{RESET}")
        print(f"  {GRAY}Rs1,50 / REF  |  MIN TUKAR ~Rs21  |  REWARD = AKUN TG{RESET}")
        line()
        center("MAIN MENU", RED)
        print()
        menu = [
            ("01", "PANDUAN DAFTAR + EARN"),
            ("02", "HITUNG TARGET REDEEM"),
            ("03", "INFO TOKO + HARGA"),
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
            info_toko()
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
