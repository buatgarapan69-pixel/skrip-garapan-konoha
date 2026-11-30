# LUMETRA (LMTR) — Mining LMTR Gratis di TON

Bot: **@LUMETRAS_BOT** — Mini App di `web.lumetramine.com`, API `api.lumetramine.com`.

## Cara daftar (gratis)

1. Buka bot: https://t.me/LUMETRAS_BOT/App?startapp=ref_123456789 (ganti `123456789` dengan Telegram user ID kamu untuk link referral sendiri)
2. Check-in harian + klaim tugas sosmed (website, X, YouTube, channel).
3. Join channel LumeTRA (tugas 50 LMTR).

## Cara earn

- **Check-in harian: 5 LMTR** (streak naik s.d. 15 LMTR/hari ke-7).
- **Tugas sosmed: 5–50 LMTR sekali klaim** (total ~110 LMTR).
- **Mining: 0,2 LMTR/jam, siklus 24 jam** — TAPI butuh verifikasi wallet dulu (lihat bawah).
- **Referral: 500 LMTR per referral qualified** — syarat: referral level 10 + pool min 200 (berat).

## Min WD & syarat (jujur)

- **Min WD: 500 LMTR (~$0,10), fee 70 LMTR.** Harga live ~$0,000206/LMTR.
- **Mining & WD BUTUH verifikasi wallet 0,05 TON** — server menolak mining dengan `422 "Verify your account before mining"`. Kami TIDAK membayar gate ini. Jalur gratis = check-in + tugas saja (±5 LMTR/hari → min WD ±77 hari dari nol).
- **Token LMTR terverifikasi di Toncenter** (jetton `EQDnOgbUjNbEmpaVOFIr8lcXS5UmuxlkRTMTTBpsGeHC_PUo`, 9 desimal, total supply 10 miliar), tapi token ini **sempat berlabel "Scam/Unverified"** di screenshot wallet user.
- **Payout BELUM TERBUKTI** (per 30 Nov 2026). Jangan bayar verifikasi sebelum ada bukti WD landing.

## Skrip otomatis

`lumetra_umum.py` — 1 akun (menu + mode `--auto` buat cron):

```bash
pip install telethon
python3 lumetra_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `REF_UID` = Telegram user ID kamu (angka) — untuk link referral

Skrip: login Mini App → klaim check-in + tugas gratis → coba mining/start (gagal 422 kalau belum verifikasi, dicatat) → tampilkan saldo pool. **Tidak ada pembayaran, top-up, deposit, atau withdraw otomatis di skrip ini.**
