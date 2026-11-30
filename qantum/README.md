# QANTUM — Robot Mining GRAM Gratis (Min WD 0,01 GRAM)

Bot: **@QantumOnline_Bot** (Web App di qantum.online)

Sumber: channel @musharof789 msg 16830, scan 1 Des 2026 01:59 WIB.

## Cara daftar (gratis)

1. Buka bot: https://t.me/QantumOnline_Bot
2. Tap **Buka Qantum** (Web App)
3. Robot pertama langsung jalan, kumpulkan GRAM tiap hari
4. Klaim tiap 24 jam (penyimpanan penuh dalam 24 jam)

## Cara earn

- **Robot Lv.1: 0,001 GRAM/hari** (klaim manual tiap 24 jam)
- **Undang teman aktif = buka robot baru** (maks 10 robot; butuh 1/3/5/10/25/100/250/500/1000 teman aktif)
- **Upgrade robot dari saldo GRAM** (Lv.1 → Lv.2: 0,01 GRAM, hasil 0,002 GRAM/hari; berlaku 365 hari)
- **Rank reward**: power 3 → 0,003 GRAM, power 6 → 0,01 GRAM, dan seterusnya
- **Kontes harian**: pool 11 GRAM untuk 100 pemain teratas (poin dari teman yang upgrade robot)
- **Kontes bulanan**: pool 10 GRAM

## Min WD & syarat (jujur)

- **Min WD: 0,01 GRAM (fee 0,001 GRAM)** — angka live dari API, bukan dari postingan sumber (channel bilang "WD 0,01 TON", ternyata 0,01 GRAM)
- **WD ke dompet TON** (TonConnect). Alamat dompet yang diganti mengunci penarikan 24 jam
- WD butuh **kode 6 digit** yang dikirim bot ke chat kamu
- WD dikirim otomatis dalam 1–5 menit
- **Payout TERBUKTI BAYAR (1 Des 2026)**: WD 0,014 GRAM → 0,013 TON landing ke dompet TON dalam 6 detik (tx `7e39a7c1…658893a`, komen "Qantum W469", terverifikasi di TonAPI)
- **Laju lambat**: 1 robot butuh 10 hari ke min WD; 6 robot ~2 hari. Bukan instan.

## Skrip otomatis (1 akun)

`qantum_umum.py` — daftar + klaim harian + cek saldo + withdraw, sekali jalan.

```bash
pip install telethon
python3 qantum_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `REF_CODE` = kode referral teman (contoh `"r_123456789"`), boleh kosong

**Peringatan:** jangan pakai banyak akun dari 1 IP — pakai 1 akun = 1 IP, atau proxy residensial beda per akun. Skrip ini untuk 1 akun saja. Skrip ini TIDAK membaca private key dan TIDAK mengirim dana apa pun; WD hanya ke alamat dompet TON yang kamu ketik sendiri.

## Status (Tim Konoha, 1 Des 2026)

- Probe Naruto: daftar gratis, robot Lv.1 jalan, klaim pertama 0,001 GRAM masuk. Tidak ada cek IP di API.
- Fleet 27/27 daftar pakai ref Naruto, aktif 27/27; Naruto buka 6 robot (0,006 GRAM/hari); rank claim 0,013 GRAM.
- WD #1 Naruto: 0,014 GRAM → 0,013 TON LANDING (tx di atas). Saldo Naruto sisa 0,000038 GRAM.
- Konoha: https://t.me/c/3719779597/2480 (update WD: reply 37356)
- LAPORAN Markas: #274 (msg 738)
- Runner harian 03:30 WIB (klaim + auto-WD Naruto kalau saldo ≥ min WD).
