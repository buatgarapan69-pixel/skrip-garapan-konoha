# Earnigram — Daily Claim Otomatis (Solo, Gratis)

Bot: **@Earnigram_Bot** — kerjain tugas PTC (join kanal, kunjungi situs, klik iklan),
klaim bonus harian, tarik saldo jadi TON/USDT.

- **Min WD: $0,20** ke TON/USDT (2.000 unit; 10.000 unit = $1).
- **Daily claim:** hari ke-1 = 5 unit ($0,0005), naik di hari ke-11 (10 unit) dan ke-21 (15 unit).
- **Referral:** 10% penghasilan teman.
- **Payout BELUM TERBUKTI** (per 1 Des 2026).

## Cara pakai

1. Daftar dulu di Telegram: buka **@Earnigram_Bot**, kirim `/start`, buka Mini App-nya.
   Link referral kamu: `https://t.me/Earnigram_Bot/app?startapp=ID_TELEGRAM_KAMU`
   (ganti `ID_TELEGRAM_KAMU` dengan ID Telegram kamu — itu angka, bukan username).
2. Install Python + Telethon: `pip install telethon`
3. Ambil API ID + API Hash di https://my.telegram.org, isi di bagian `CONFIG` paling atas
   file `earnig_daily.py` (juga isi `SESSION_PATH` — file `.session` Telethon kamu).
4. Jalankan sekali: `python3 earnig_daily.py` lalu pilih menu:
   - `[1]` Klaim daily + cek saldo
   - `[2]` Cek saldo saja
   - `[3]` Keluar
5. Buat cron harian biar klaim jalan otomatis: `python3 earnig_daily.py --auto`

## Peringatan

- **SOLO SAJA.** Server Earnigram mendeteksi multi-akun (`403 Multiple accounts detected`).
  Jangan jalankan skrip ini untuk banyak akun dari 1 IP — akun bisa kena flag.
- **Tugas PTC butuh captcha Turnstile**, jadi skrip ini hanya mengotomatisasi daily claim.
  Tugas dikerjakan manual di Mini App.
- **Jangan deposit / top-up apa pun.** WD hanya saat saldo ≥ 2.000 unit, dan skrip ini
  TIDAK menarik otomatis — WD dieksekusi manual setelah alamat wallet TON terverifikasi.
- Jangan pakai jalur FaucetPay kalau akun FaucetPay kamu bermasalah — WD TON/USDT saja.
