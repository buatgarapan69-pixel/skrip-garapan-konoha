# LIFETIME ENERGY — Mining GRAM Gratis, Klaim Tiap 4 Jam

Bot: **@lifetime_energy_bot** — Mini App di `app.miniempire.app` (platform Mini Empire, tenant tid=5).

## Cara daftar (gratis)

1. Mulai dulu **@LUMETRAS_BOT** (`/start`) — ini syarat membership.
2. Buka bot: https://t.me/lifetime_energy_bot?start=123456789 (ganti `123456789` dengan Telegram user ID kamu untuk link referral sendiri)
3. Klik **Verify Membership** (kadang perlu 2x klik), lalu buka Mini App.
4. Klaim **welcome bonus 100 WATTS** + tekan **Start Production** (sesi 4 jam).

## Cara earn

- **Produksi: 100 WATTS = 2 hash/hari.** Sesi produksi 4 jam, klaim hash tiap sesi habis.
- **Referral valid: +3.000 WATTS per referral.**
- **Tugas: s.d. 100 WATTS/tugas** (kebanyakan tugas promo — daftar bot lain).

## Min WD & syarat (jujur)

- **Min swap: 500 hash (= 0,0072 GRAM).** Rate: 1 hash = 0,0000144 TON.
- **Nilai SANGAT kecil.** Dari bonus 100 WATTS saja butuh ~250 hari ke min swap tanpa referral/tugas tambahan. Ini grind maraton.
- **JANGAN multi-akun:** platform Mini Empire punya **anticheat multiakun eksplisit** (device fingerprint + error `multiaccount_blocked` saat WD). Skrip ini memang 1 akun saja.
- **JANGAN deposit** — channel resminya sendiri menulis: *"Use it only for free and Never Deposit"*. Shop mulai 0,085 TON.
- **Payout BELUM TERBUKTI** (per 30 Nov 2026) untuk tenant ini. Feed WD platform (719 GRAM / 5.754 WD) belum diverifikasi on-chain.

## Skrip otomatis

`lifetime_umum.py` — 1 akun (menu + mode `--auto` buat cron):

```bash
pip install telethon
python3 lifetime_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `REF_UID` = Telegram user ID kamu (angka) — untuk link referral

Skrip: lewati gate membership → klaim welcome bonus → sinkron hash → start produksi kalau sesi sudah habis. **Tidak ada pembayaran, top-up, deposit, atau withdraw otomatis di skrip ini.** Jalankan 4x sehari (tiap ~4 jam) supaya sesi produksi tidak menganggur.
