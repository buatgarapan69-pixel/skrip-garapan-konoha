#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CYNEARN — Kerjain Tugas, Dapat USDT (Gratis).
Skrip untuk orang lain. SATU perintah: python3 cynearn_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Panduan daftar + earn (langkah di bot @cynearnbot).
  [02] Hitung target WD (berapa saldo lagi menuju $1 USDT).
  [03] Info WD + fee (jaringan, fee, nominal bersih).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA nomor HP/OTP/deposit. Link ref di skrip ini memakai
ID Telegram KAMU sendiri, bukan ID orang lain.

FAKTA (30 Nov 2026, terverifikasi Tim Konoha):
  - Bot: @cynearnbot — Mini App di cynearn.novislab.dev.
  - Gratis: /start, buka Mini App, onboarding (join kanal
    @CYN_Updates + @CYN_Payouts, lalu verify).
  - Earn: check-in $0,002/hari (bonus streak $0,005,
    milestone 7 hari); iklan watch-earn 2 jenis, $0,002
    dan $0,0015 per klaim; referral $0,065 per teman yang
    daftar + onboarding (langsung masuk saldo).
  - Terbukti jalan: 6 klaim iklan/hari = $0,0105 + check-in
    $0,002 = $0,0125/hari/akun. Klaim iklan di atas itu
    masih diuji Tim Konoha (server yang menentukan batas).
  - Min WD live: $1 USDT (fee 20%, terima $0,80) via
    BEP20 / TRC20 / TON / SOL / ERC20.
  - JUJUR: payout BELUM TERBUKTI — WD pertama Tim Konoha
    ($1, ref WD-0CCYALNR4DTO) masih PENDING, belum ada
    tx hash / landing on-chain. Jangan deposit untuk
    mempercepat WD (min deposit $10, tidak perlu).
"""
import sys

REF_PER_TEMAN = 0.065
CHECKIN = 0.002
IKLAN_PER_HARI_TERVERIFIKASI = 0.0105  # 3x $0,002 + 3x $0,0015
MIN_WD = 1.0
FEE_PERSEN = 20


def panduan():
    print("""
==== [01] PANDUAN DAFTAR + EARN ====
1) Buka @cynearnbot di Telegram, kirim /start.
2) Buka Mini App (tombol di bot).
3) Onboarding: join @CYN_Updates + @CYN_Payouts,
   lalu tekan Verify di Mini App.
4) Klaim check-in harian ($0,002).
5) Klaim iklan watch-earn (2 jenis) — klaim API
   langsung dari Mini App, tanpa perlu nonton penuh.
6) Bagikan link ref kamu:
   https://t.me/cynearnbot?startapp=<ID TELEGRAM KAMU>
   Tiap teman yang daftar + onboarding = $0,065.
7) WD kalau saldo sudah >= $1: menu Withdraw,
   pilih jaringan (BEP20 paling murah), isi alamat
   wallet USDT kamu, ajukan $1 (terima $0,80).
""")


def hitung():
    print("\n==== [02] HITUNG TARGET WD ====")
    try:
        saldo = float(input("Saldo USDT kamu sekarang: ").strip().replace(",", "."))
    except ValueError:
        print("Masukkan angka, contoh: 0.35")
        return
    try:
        rate = input("Earn per hari (kosongkan = 0,0125 terverifikasi): ").strip().replace(",", ".")
        harian = float(rate) if rate else IKLAN_PER_HARI_TERVERIFIKASI + CHECKIN
    except ValueError:
        print("Masukkan angka.")
        return
    sisa = MIN_WD - saldo
    if sisa <= 0:
        print(f"Saldo ${saldo:.4f} sudah >= min WD ${MIN_WD:.0f} — bisa WD, terima ${MIN_WD * 0.8:.2f}.")
        return
    hari = sisa / harian if harian > 0 else float("inf")
    print(f"Sisa menuju WD: ${sisa:.4f}")
    print(f"Perkiraan: {hari:.0f} hari lagi (rate ${harian:.4f}/hari).")
    print("Referral mempercepat: tiap teman onboarding = $0,065.")


def info_wd():
    print("""
==== [03] INFO WD + FEE ====
- Min WD: $1 USDT (semua jaringan).
- Fee: 20% dari jumlah WD.
- WD $1 -> fee $0,20 -> terima $0,80.
- Jaringan: BEP20 (BSC), TRC20 (TRON), TON,
  SOL (Solana), ERC20 (Ethereum).
- Status WD pertama Tim Konoha: PENDING
  (ref WD-0CCYALNR4DTO, diajukan 30 Nov 2026).
- Payout BELUM TERBUKTI sampai ada tx hash
  + saldo USDT masuk ke wallet.
- JANGAN deposit ($10) untuk mempercepat WD.
""")


def menu():
    while True:
        print("\n==== CYNEARN — SKRIP UMUM ====")
        print("[01] Panduan daftar + earn")
        print("[02] Hitung target WD")
        print("[03] Info WD + fee")
        print("[04] Keluar")
        pil = input("Pilih [01-04]: ").strip()
        if pil in ("1", "01"):
            panduan()
        elif pil in ("2", "02"):
            hitung()
        elif pil in ("3", "03"):
            info_wd()
        elif pil in ("4", "04"):
            print("Keluar.")
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    menu()
