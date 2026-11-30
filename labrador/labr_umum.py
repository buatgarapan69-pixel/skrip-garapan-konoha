#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LABR ($LABR, @LabradorHashBot) — Misi Harian + Kapsul + Spin (Gratis).
Skrip untuk orang lain. SATU perintah: python3 labr_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Panduan daftar + earn (langkah di bot @LabradorHashBot).
  [02] Hitung target WD (berapa saldo lagi menuju 10.000 $LABR).
  [03] Info gate + WD (verify 0,069 GRAM, min WD, fee WD).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA nomor HP/OTP/deposit. Link ref di skrip ini memakai
ID Telegram KAMU sendiri, bukan ID orang lain.

FAKTA (1 Des 2026, terverifikasi Tim Konoha):
  - Bot: @LabradorHashBot — Mini App di labradorhash.fun.
  - Gratis: /start, buka Mini App, onboarding (captcha
    matematika + terima syarat). Tanpa HP/OTP/deposit.
  - Earn gratis (terverifikasi Naruto hari pertama):
    kapsul kayu gratis +91 $LABR (cooldown 12 jam),
    spin harian +75 $LABR (cooldown ~3 jam), misi
    harian join channel +500 $LABR + react post
    +200 $LABR (reset 24 jam). Total hari pertama:
    866 $LABR.
  - Mining 5,0 $LABR/jam LEVEL 1 — TAPI butuh verify
    wallet 0,069 GRAM sekali (bayar ke wallet admin).
    Tanpa verify, tombol mining menolak.
  - Referral: +1.000 $LABR/teman — TAPI hanya dihitung
    kalau teman itu mulai mining (artinya teman juga
    harus verify 0,069 GRAM dulu).
  - Min WD live: 10.000 $LABR (sekali WD tetap
    10.000). WD kemungkinan butuh verify 0,5 GRAM
    (mode verify WD ada di kode aplikasi, pemicu
    servernya belum terkonfirmasi).
  - Klaim sumber "per reff 0,16 GRAM" TIDAK terbukti
    di aplikasi — yang ada +1.000 $LABR/teman.
  - JUJUR: payout BELUM TERBUKTI — nilai $LABR belum
    diketahui, belum ada WD yang landing. Jangan
    deposit/verify kalau belum yakin.
"""
import sys

MIN_WD = 10000
KAPSUL_PER_12JAM = 91      # terverifikasi 1x (acak 10-100)
SPIN_PER_3JAM = 75         # terverifikasi 1x (acak 75-10.000)
MISI_HARIAN = 700          # join channel 500 + react 200
REF_PER_TEMAN = 1000
VERIFY_GRAM = 0.069
WD_VERIFY_GRAM = 0.5


def panduan():
    print("""
==== [01] PANDUAN DAFTAR + EARN ====
1) Buka @LabradorHashBot di Telegram, kirim /start.
2) Buka Mini App (tombol "Open LABR").
3) Onboarding: jawab captcha matematika, tekan
   Accept & lanjut (tanpa bayar apa-apa).
4) Kapsul kayu GRATIS: menu Capsules -> OPEN FREE
   (+10 sampai 100 $LABR, bisa tiap 12 jam).
5) Spin harian: menu Spin -> tab Daily -> SPIN
   (gratis; hadiah 75-10.000 $LABR, ada juga
   hadiah GRAM 5/10; jackpot butuh 10 Stars,
   JANGAN dibeli).
6) Misi harian: menu Missions -> Daily
   - Join channel @LabradorHash: +500 $LABR
   - React di postingan channel: +200 $LABR
   Klaim tiap 24 jam. Misi "Join" gagal kalau
   kamu belum join channelnya — join dulu.
7) Mining (opsional, BERBAYAR): butuh verify
   wallet 0,069 GRAM sekali. Tanpa verify,
   mining tidak bisa jalan.
8) Bagikan link ref kamu:
   https://t.me/LabradorHashBot/app?startapp=<ID TELEGRAM KAMU>
   Tiap teman yang daftar + mulai mining
   = +1.000 $LABR. Teman yang cuma daftar
   tapi tidak mining = TIDAK dihitung.
9) WD kalau saldo sudah >= 10.000 $LABR:
   menu Wallet -> Withdraw LABR, isi alamat
   wallet tujuan. Siap-siap kemungkinan
   diminta verify WD 0,5 GRAM.
""")


def hitung():
    print("\n==== [02] HITUNG TARGET WD ====")
    try:
        saldo = float(input("Saldo $LABR kamu sekarang: ").strip().replace(",", "."))
    except ValueError:
        print("Masukkan angka, contoh: 866")
        return
    # Perkiraan harian gratis: misi 700 + kapsul 2x91 + spin ~4x75
    harian = MISI_HARIAN + 2 * KAPSUL_PER_12JAM + 4 * SPIN_PER_3JAM
    sisa = MIN_WD - saldo
    if sisa <= 0:
        print(f"Saldo {saldo:.0f} sudah >= min WD {MIN_WD} — bisa WD.")
        print("Ingat: WD kemungkinan butuh verify 0,5 GRAM.")
        return
    hari = sisa / harian
    print(f"Saldo sekarang: {saldo:.0f} $LABR")
    print(f"Perkiraan earn gratis: ~{harian:.0f} $LABR/hari")
    print(f"Sisa menuju WD: {sisa:.0f} $LABR (~{hari:.1f} hari)")
    print("Mining 5,0/jam (+120/hari) butuh verify 0,069 GRAM.")


def info_gate():
    print("""
==== [03] INFO GATE + WD ====
GATE BERBAYAR (terverifikasi dari kode aplikasi):
  - Verify wallet (mining + hitung referral):
    0,069 GRAM sekali, dibayar ke wallet admin
    (TonConnect, transaksi on-chain, lalu server
    cek bukti bayar). Tanpa ini mining menolak
    ("Please verify your wallet to start mining!").
  - Verify WD: mode 0,5 GRAM ada di kode aplikasi
    wallet_connect.php. Pemicu servernya belum
    terkonfirmasi (saldo Tim Konoha belum sampai
    min WD). Siap-siap ada biaya ini saat WD.

MIN WD (live dari menu Wallet):
  - LABR: 10.000 $LABR (sekali WD tetap 10.000)
  - Stars: 1.000 Stars
  - TON: 10 TON

YANG BERBAYAR (JANGAN dibeli kalau cuma coba-coba):
  - Kapsul Iron 1 TON / Gold 3 TON / Diamond 10 TON
  - Paket hash 2-100 TON, skin 2 GRAM, spin
    jackpot 10 Stars.

JUJUR: payout BELUM TERBUKTI. Nilai $LABR belum
diketahui, belum ada WD yang landing dari tim
mana pun yang kami lihat. Jangan verify/deposit
kalau belum yakin — jalur gratis (misi + kapsul
+ spin) tetap jalan tanpa bayar.
""")


def menu():
    print("=" * 46)
    print("  LABR ($LABR) — @LabradorHashBot")
    print("  Misi + Kapsul + Spin (Gratis)")
    print("=" * 46)
    print("  [01] Panduan daftar + earn")
    print("  [02] Hitung target WD")
    print("  [03] Info gate + WD")
    print("  [00] Keluar")
    print("=" * 46)


def main():
    while True:
        menu()
        pilih = input("Pilih [01/02/03/00]: ").strip()
        if pilih in ("01", "1"):
            panduan()
        elif pilih in ("02", "2"):
            hitung()
        elif pilih in ("03", "3"):
            info_gate()
        elif pilih in ("00", "0", "q", "Q", ""):
            print("Selesai. Semoga cuan.")
            break
        else:
            print("Pilihan tidak dikenal.")
        input("\n[Enter untuk kembali ke menu]")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSelesai.")
        sys.exit(0)
