# VERSEX MINNER — Egg Empire Free Mining (Mini Empire)

Telegram chain: [@versex_minner_bot](https://t.me/versex_minner_bot) → [@ainovum2bot](https://t.me/ainovum2bot) → [@egg_empire_gram_bot](https://t.me/egg_empire_gram_bot) — the working miner is **Egg Empire** (Mini Empire tenant tid=3).

## Angka terverifikasi (probe 3 Des 2026, live)

- Daftar gratis, join 2 channel + start 1 bot gate (nama bot gate **rotasi**, baca pesan gate saat itu) + Verify
- Welcome bonus: **+25 power** (CHICKEN), produksi 6 jam/sesi
- 25 power = **1.875 EGGS/hari** (75 EGGS per power per hari)
- Daily dice (2x): **+1–50 power** per roll (server-granted, tanpa verifikasi iklan eksternal)
- Referral: **+200 power** per teman valid (power berlaku 7 hari)
- Konversi: 1 EGGS = 0,0000001 TON
- **Min WD: 500.000 EGGS = 0,05 GRAM (TON)**, ke wallet TON
- Feed platform: 876 WD, total 238 GRAM; 1 tx orang lain terverifikasi on-chain (0,08636629 GRAM, 24 Okt 2026)
- **Payout probe ini BELUM TERBUKTI** (saldo probe 35,2 EGGS, jauh di bawah min WD)

## Yang TIDAK usah dibeli / dihindari

- Tenant **VerseX Minner (tid 5615)** sendiri TIDAK ada jalur GRAM gratis: mining/welcome/claim ditolak server (`wrong_template`), 0 payout. Jangan buang waktu di sana — miner-nya Egg Empire.
- Tenant **Ai Novum 2 (tid 2050)** adalah aplikasi **deposit** (yield berbasis setoran) — jangan deposit tanpa riset sendiri.
- Jangan beli power pakai TON (shop tier mulai 0,05 TON) sebelum WD gratis pertama terbukti cair.

## Peringatan referral

- Probe 3 Des: 2 referral dari **IP VPS yang sama** dinilai server sebagai **invalid** (`valid_refs 0/2`, `power_from_refs 0`). Referral kemungkinan dibandingkan IP/device — daftar dari IP/device berbeda per orang, jangan multi-akun 1 IP.

## Cara pakai

1. `pip install telethon requests`
2. Isi `API_ID` / `API_HASH` (https://my.telegram.org), `SESSION_NAME`, dan `WALLET_TON` (alamat TON kamu) di `versex_umum.py`
3. `python3 versex_umum.py` → pilih menu 1 (klaim harian)
4. Jalankan tiap 6 jam (cron `--auto`) supaya sesi produksi 6 jam tidak putus

Skrip ini 1 akun saja — jangan pakai 1 sesi untuk banyak akun.
