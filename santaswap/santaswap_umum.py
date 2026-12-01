#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SANTASWAP — Airdrop Instan, Bonus 25 SANTA (Gratis).
Skrip untuk orang lain. SATU perintah: python3 santaswap_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Panduan daftar + earn (langkah di bot @SantaSwapAirdropRobot).
  [02] Hitung target WD (berapa referral lagi menuju min WD 50 SANTA).
  [03] Info WD + status payout (jujur: BELUM TERBUKTI).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA nomor HP/OTP/deposit. Link ref di skrip ini memakai
ID Telegram KAMU sendiri, bukan ID orang lain.

FAKTA (1 Des 2026, terverifikasi Tim Konoha):
  - Bot: @SantaSwapAirdropRobot — bot Telegram biasa.
  - Gratis: /start, join 4 channel, Submit Details,
    kirim username X, kirim alamat BEP20 (Trust Wallet).
  - Bonus daftar: 25 SANTA (~$24,68 klaim bot).
  - Referral: 18 SANTA per teman yang daftar pakai
    link kamu.
  - Min WD live: 50 SANTA, WD ke alamat BEP20 yang
    kamu daftarkan. Tanpa fee yang diminta bot.
  - Terbukti jalan: 28 akun Tim Konoha masing-masing
    25 SANTA; akun utama 511 SANTA (25 + 27x18 ref);
    WD 511 SANTA sudah diajukan, ETA 30 menit.
  - JUJUR: payout BELUM TERBUKTI — WD pertama masih
    menunggu, belum ada tx hash / landing on-chain.
    Token SANTA (BSC) harga $0,00. Jangan deposit
    untuk mempercepat WD (tidak ada yang meminta).
"""
import sys

BONUS_DAFTAR = 25
PER_REF = 18
MIN_WD = 50


def panduan():
    print("""
==== [01] PANDUAN DAFTAR + EARN ====
1) Buka @SantaSwapAirdropRobot di Telegram.
2) Kirim /start pakai link ref temanmu (atau /start
   biasa kalau daftar sendiri).
3) Join 4 channel: @SantaSwapCoin, @SantaSwapChat,
   @AirdropFindTeam, @Airdrop_Fam, lalu klik Continue.
4) Klik [Submit Details].
5) Kirim username X kamu (contoh: @namakamu).
   Tugas Like/Retweet X + Like/Comment postingan
   Fam dikerjakan manual dari HP.
6) Kirim alamat BNB BEP-20 kamu (Trust Wallet).
7) Cek saldo: tombol Balance di menu bot.
   Bonus 25 SANTA langsung masuk.
8) Bagikan link ref kamu:
   https://t.me/SantaSwapAirdropRobot?start=Bot<ID TELEGRAM KAMU>
   Tiap teman yang daftar = 18 SANTA buat kamu.
9) WD kalau saldo sudah >= 50 SANTA: tombol
   Withdraw, masukkan jumlah, tunggu ~30 menit.
""")


def hitung():
    print("""
==== [02] HITUNG TARGET WD ====
Bonus daftar: 25 SANTA. Min WD: 50 SANTA.
Kamu butuh 25 SANTA lagi = 2 referral (2 x 18 = 36).
""")
    try:
        saldo = float(input("Saldo SANTA kamu sekarang (contoh 25): ").strip() or "25")
    except ValueError:
        print("Input bukan angka. Pakai 25.")
        saldo = 25
    kurang = MIN_WD - saldo
    if kurang <= 0:
        print("Saldo %.0f SANTA: SUDAH bisa WD (>= 50). Ajukan via tombol Withdraw." % saldo)
    else:
        import math
        ref = math.ceil(kurang / PER_REF)
        print("Saldo %.0f SANTA: kurang %.0f SANTA lagi." % (saldo, kurang))
        print("Butuh sekitar %d referral lagi (18 SANTA/ref)." % ref)


def info_wd():
    print("""
==== [03] INFO WD + STATUS PAYOUT ====
- Min WD: 50 SANTA (live, dari tombol Withdraw bot).
- Tujuan WD: alamat BEP-20 yang kamu kirim saat daftar.
- Estimasi bot: 30 menit.
- Fee: tidak ada fee yang diminta bot saat WD diajukan.
- Status payout (1 Des 2026): BELUM TERBUKTI.
  WD 511 SANTA Tim Konoha sudah diajukan dan saldo
  bot jadi 0, tapi token belum landing on-chain.
  Token SANTA (BSC) harga $0,00 — nilai dolar di
  bot adalah klaim bot, bukan harga pasar.
- JANGAN deposit / bayar fee WD dari kantong.
  Kalau bot tiba-tiba minta deposit, STOP dan
  anggap garapan ini gagal.
""")


def menu():
    while True:
        print("""
===== SANTASWAP — MENU =====
[01] Panduan daftar + earn
[02] Hitung target WD (berapa ref lagi)
[03] Info WD + status payout
[00] Keluar
""")
        p = input("Pilih: ").strip()
        if p in ("01", "1"):
            panduan()
        elif p in ("02", "2"):
            hitung()
        elif p in ("03", "3"):
            info_wd()
        elif p in ("00", "0", "q", "keluar"):
            print("Selesai. Semoga cuan!")
            sys.exit(0)
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    menu()
