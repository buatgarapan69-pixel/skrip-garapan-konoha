#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BLACK DRAGONE — Mining GRAM Gratis (Panduan + Kalkulator).
Skrip untuk orang lain. SATU perintah: python3 blackdragone_umum.py,
lalu pilih menu di dalam. Python 3 stdlib saja.

Yang dilakukan skrip ini:
  [01] Panduan daftar + earn (langkah di bot @BlackDragone_bot).
  [02] Hitung hari menuju Dragon NFT (syarat WD ke-6+).
  [03] Hitung kesiapan WD (saldo vs min WD).
  [04] Info WD + syarat + bukti payout.
  [05] Buat link referral KAMU (pakai ID Telegram kamu sendiri).

TANPA private key, TANPA seed phrase, TANPA sesi Telegram/fleet,
TANPA nomor HP/OTP/deposit. Link ref di skrip ini memakai
ID Telegram KAMU sendiri, bukan ID orang lain.

FAKTA (2 Des 2026, terverifikasi Tim Konoha):
  - Bot: @BlackDragone_bot — Mini App di
    black-dragon-miniapp-six.vercel.app.
  - Gratis: /start, buka Mini App, join 3 channel
    (@blackdragonearn, @blackdragonpay, @DoraemoeQ).
  - Earn: task 3 channel = 0,022 GRAM sekali;
    bonus Telegram = 0,10 GRAM sekali;
    mining maks 0,05 GRAM/hari (klaim tiap 8 jam,
    rate 0,002083 GRAM/jam, cap 8 jam).
  - Min WD live: 0,05 GRAM (fee 0, verify 0),
    WD ke alamat GRAM/TON kamu.
  - 5 WD pertama GRATIS dari gate NFT. WD ke-6 dan
    seterusnya WAJIB punya Dragon NFT (termurah
    Common 2 GRAM, boost mining +250%).
  - Referral: 0 GRAM untuk ref gratis. Bonus ref
    0,05 GRAM HANYA kalau ref kamu deposit.
    Jangan percaya klaim "$0,05/ref".
  - 1 akun per IP (IP-lock). Jangan multi-akun
    dari 1 IP — akun ke-2 di-ban otomatis.
  - Payout TERBUKTI: 20 WD orang lain (total
    1,2858 GRAM); 2 tx diverifikasi on-chain TON
    (0,112 + 0,25 GRAM). WD dibayar admin
    per batch — 51 WD masih antre saat dicek.
  - JUJUR: ini grind lambat. Saldo awal 0,122 GRAM,
    ke NFT 2 GRAM butuh ~38 hari mining. WD
    pertama Naruto (0,122 GRAM) masih PENDING
    saat panduan ini ditulis.
"""

RATE_PER_HARI = 0.05
SALDO_AWAL = 0.122
NFT_TERMURAH = 2.0
MIN_WD = 0.05
WD_GRATIS = 5


def panduan():
    print("""
==== [01] PANDUAN DAFTAR + EARN ====
1) Buka @BlackDragone_bot di Telegram, kirim /start.
2) Buka Mini App (tombol di bot).
3) Join 3 channel: @blackdragonearn,
   @blackdragonpay, @DoraemoeQ.
4) Di menu Tasks, klaim 3 task itu
   (total 0,022 GRAM).
5) Klaim bonus Telegram +0,10 GRAM
   (tombol Join our Telegram channel).
6) Nyalakan mining (tombol Start Mining).
7) Klaim hasil mining tiap 8 jam
   (cap 8 jam — jangan telat klaim).
8) WD pertama: begitu saldo >= 0,05 GRAM,
   isi alamat GRAM/TON kamu, ajukan WD.
   5 WD pertama tidak butuh NFT.
9) Nabung sampai 2 GRAM, beli Dragon NFT
   Common (boost +250%) supaya WD ke-6+
   tetap bisa jalan.
""")


def hari_ke_nft():
    try:
        bal = float(input("Saldo GRAM kamu sekarang (contoh 0.122): ").strip() or "0")
    except ValueError:
        print("Input bukan angka.")
        return
    kurang = NFT_TERMURAH - bal
    if kurang <= 0:
        print("Saldo %.4f GRAM sudah cukup buat NFT Common (2 GRAM). Beli di menu NFT." % bal)
        return
    hari = kurang / RATE_PER_HARI
    print("Kurang %.4f GRAM lagi." % kurang)
    print("Mining maks %.2f GRAM/hari -> ~%.0f hari lagi (klaim tiap 8 jam, jangan telat)." % (RATE_PER_HARI, hari + 0.999))
    print("Setelah NFT kebeli, rate jadi 3,5x lipat (0,175 GRAM/hari).")


def siap_wd():
    try:
        bal = float(input("Saldo GRAM kamu sekarang (contoh 0.122): ").strip() or "0")
    except ValueError:
        print("Input bukan angka.")
        return
    try:
        wd_ke = int(input("WD ke berapa yang mau diajukan (1-5 gratis, 6+ butuh NFT)? ").strip() or "1")
    except ValueError:
        wd_ke = 1
    if bal < MIN_WD:
        print("Belum bisa WD: saldo %.4f < min WD %.2f GRAM." % (bal, MIN_WD))
        print("Kekurangan %.4f GRAM (~%.0f hari mining)." % (MIN_WD - bal, (MIN_WD - bal) / RATE_PER_HARI + 0.999))
        return
    if wd_ke > WD_GRATIS:
        print("WD ke-%d butuh Dragon NFT (2 GRAM)." % wd_ke)
        print("Saldo %.4f GRAM — %s." % (bal, "cukup, beli NFT dulu di menu NFT." if bal >= NFT_TERMURAH else "belum cukup buat NFT, nabung dulu."))
        return
    print("SIAP WD: %.4f GRAM (min %.2f, fee 0)." % (bal, MIN_WD))
    print("Isi alamat GRAM/TON kamu di menu Withdraw, ajukan, lalu tunggu batch admin.")


def info_wd():
    print("""
==== [04] INFO WD + SYARAT + BUKTI ====
- Min WD: 0,05 GRAM. Fee WD: 0. Verify fee: 0.
- WD ke alamat GRAM (TON) saja.
- 5 WD pertama: tanpa syarat NFT/deposit.
- WD ke-6+: wajib punya Dragon NFT.
  Termurah Common 2 GRAM (+250% mining).
  Premium 5 GRAM (+500%), Epic 15 GRAM (+1500%).
- 1 WD pending dalam satu waktu (tidak bisa
  ajukan WD baru sebelum yang lama beres).
- WD dibayar admin per batch (bukan instan).
  Saat dicek 2 Des: 20 WD sudah dibayar
  (total 1,2858 GRAM), 51 WD masih antre.
- Bukti on-chain (TON, terverifikasi):
  0,112 GRAM + 0,25 GRAM, dua tx sukses.
- WD pertama Tim Konoha (Naruto, 0,122 GRAM)
  masih PENDING saat panduan ini ditulis.
""")


def link_ref():
    uid = input("ID Telegram kamu (angka, contoh 123456789): ").strip()
    if not uid.isdigit():
        print("ID harus angka.")
        return
    print("Link referral kamu:")
    print("https://t.me/BlackDragone_bot?startapp=ref_%s" % uid)
    print("Catatan: referral gratis = 0 GRAM. Bonus 0,05 GRAM")
    print("hanya kalau temanmu itu deposit. Jangan sebar")
    print("janji $0,05/ref ke orang lain.")


def menu():
    print("=== BLACK DRAGONE — Panduan + Kalkulator ===")
    print("1. Panduan daftar + earn")
    print("2. Hitung hari menuju NFT 2 GRAM")
    print("3. Hitung kesiapan WD")
    print("4. Info WD + syarat + bukti payout")
    print("5. Buat link referral kamu")
    print("0. Keluar")
    return input("Pilih: ").strip()


if __name__ == "__main__":
    while True:
        ch = menu()
        if ch == "1":
            panduan()
        elif ch == "2":
            hari_ke_nft()
        elif ch == "3":
            siap_wd()
        elif ch == "4":
            info_wd()
        elif ch == "5":
            link_ref()
        elif ch == "0":
            break
        else:
            print("Pilihan tidak dikenal")
