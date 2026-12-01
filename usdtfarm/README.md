# USDT FARM — Panen USDT Gratis (Mini App Telegram)

Bot: **@usdtfarm_app_bot** (Mini App "farm") — channel resmi: **@usdtfarmofficial**

## Cara daftar (gratis)

1. Buka bot: https://t.me/usdtfarm_app_bot
2. Tap **🌱 Buka Farm**, klaim bonus sambutan **0,05 USDT**
3. Panen tiap 2 jam + klaim harian + tugas gratis

## Cara earn

- **Farm: 0,002 USDT/jam** (level 0), storage **2 jam**, panen minimal **0,0005 USDT**. Upgrade farm/storage pakai saldo (level 0 → 1 cuma 0,02 USDT).
- **Daily: 0,001–0,01 USDT/hari** (streak 7 hari, hari 1 = 0,001).
- **Tugas gratis: gabung channel @usdtfarmofficial +0,01 USDT** (sekali saja).
- **Referral: +0,05 USDT/teman** — TAPI bonus referral + bonus milestone **TERKUNCI** (cuma bisa dipakai buat upgrade, **TIDAK bisa ditarik**). Yang bisa ditarik cuma hasil panen + tugas gratis.
- Ada juga tugas deposit (deposit 50 USDT dapat bonus 10) dan paket investasi — **SKIP, jangan dibeli**.

## Min WD & syarat (JUJUR)

- **Min WD: 5 USDT (TRC20), fee 1 USDT** (jadi WD 5 terima 4 USDT). Akun minimal umur 2 jam.
- **Payout BELUM TERBUKTI** (per 30 Nov 2026). Server pernah klaim 1 payout 0,3 USDT (20 Nov), tapi angka itu **di bawah min WD 5** dan tx-nya tidak bisa diverifikasi (Tronscan 429 saat dicek) — itu **ANOMALI, bukan bukti bayar**.
- **WD butuh grind BERBULAN-BULAN, bukan instan.** Hitungan kasar level 0: 0,002 USDT/jam × 24 jam ≈ 0,048 USDT/hari (kalau panen tiap 2 jam tanpa putus) + daily ~0,001–0,01 → 5 USDT butuh ~3–4 bulan. Upgrade mempercepat, tapi upgrade pakai saldo yang juga dari grind.
- Bukti internal kami (30 Nov 2026): probe Naruto lolos (bot hidup, Mini App + API jalan), fleet 29/29 daftar pakai referral, saldo Naruto 2,61 USDT tapi yang **bisa ditarik cuma 0,011 USDT** — sisanya bonus terkunci. Konoha: https://t.me/ikhtiarch/2419

## Skrip otomatis

### 1 akun — `usdtfarm_umum.py`

```bash
pip install telethon requests
python3 usdtfarm_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `REF_CODE` opsional — kode referral kamu sendiri (contoh `ref_123456789`), kosong = tanpa referral

Menu di dalam skrip: cek saldo, klaim daily + harvest + tugas channel, cek config, klaim milestone referral. Skrip **TIDAK** deposit, **TIDAK** withdraw.

### Multi-akun — `usdtfarm_fleet.py`

```bash
pip install telethon requests
python3 usdtfarm_fleet.py
```

- Buat `akun.txt` (1 nama akun per baris — contoh ada di file itu), tiap akun login sekali (nomor HP + OTP) dan session tersimpan di folder `sesi/`.
- Isi `API_ID` & `API_HASH` dan `REF_CODE` akun utama kamu di dalam skrip.
- Akun dijalankan **satu per satu (berurutan)** — jangan jalankan 2 runner bersamaan memakai session yang sama, sesi bisa mati permanen.

## Proxy (opsional)

Kedua skrip jalan **DIRECT** tanpa proxy. Kalau kamu punya proxy sendiri:

```bash
export USDTFARM_PROXY="http://user:pass@host:port"
```

Jangan pernah menaruh password proxy di dalam file skrip. Untuk multi-akun, idealnya tiap akun keluar dari IP berbeda.

## Status

- 29 Nov 2026: bot hidup, probe Naruto + fleet 29/29 lolos, cron harian jalan (panen + klaim).
- Yang dipantau: WD pertama yang landing (butuh 5 USDT withdrawable dulu).
- Jangan deposit dulu sebelum ada bukti WD landing dari orang lain.
