# GRAMFEED / FeedCat — Rawat Kucing, Dapat USDT (Free)

Mini App Telegram: [@gramfeed_bot](https://t.me/gramfeed_bot/feedcat) — rawat kucing, kerjakan tugas, kumpulkan koin, tukar jadi USDT.

## Angka terverifikasi (probe 5 Des 2026, live)

- Daftar gratis, join 5 channel, klaim bonus login harian
- 18 tugas gratis (sekali jalan): **~445 koin** total
- Bonus login harian: **20–150 koin/hari** (naik per streak 7 hari)
- Kasih makan kucing: nonton iklan, +2,5% fullness/iklan, maks 40 iklan/hari, fullness penuh = **~600 koin/hari** dari feed
- Referral: **20% dari penghasilan IKLAN teman** (bukan dari tugas/login)
- Konversi: 1.300 koin = 0,01 USDT (min tukar 130 koin)
- **Min WD: 0,1 USDT = 13.000 koin**, via TON, dana tiba 1 detik–24 jam
- WD butuh connect wallet TON (TonConnect, dari HP)
- **Payout BELUM TERBUKTI** (belum ada WD yang landing)

## Jujur soal laju

Feed (nonton iklan) adalah sumber koin utama, tapi **tidak bisa jalan headless** — harus buka aplikasi dari HP dan tonton iklannya. Yang jalan headless: login harian + tugas sekali jalan + klaim daily. Jadi kalau cuma pakai skrip ini, min WD 13.000 koin butuh waktu lama (bulanan). Buka aplikasinya dari HP dan tonton iklan kalau mau cepat.

## Yang TIDAK usah dibeli

- Extra VPN trial berbayar (tugas 1.000 koin, bayar Rp10) — SKIP, jalurnya tidak gratis.

## Cara pakai

1. `pip install telethon requests`
2. Buat sesi Telethon + isi `API_ID` / `API_HASH` (https://my.telegram.org) dan `REF` (kode referral pengundang, boleh kosong) di `gramfeed_umum.py`
3. `python3 gramfeed_umum.py` → pilih menu 1 (klaim harian)

Jalankan 1x sehari (cron `--auto`). Skrip ini 1 akun saja — jangan pakai 1 sesi untuk banyak akun.
