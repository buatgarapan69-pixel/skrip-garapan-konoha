# AVEDROP — Stake AVE Gratis, Dapat USDT Harian

Bot: **@AveDrop_Bot** — Mini App di `bigod.adveralink.online`.

## Cara daftar (gratis)

1. Buka bot: https://t.me/AveDrop_Bot
2. Buka Mini App, klaim **welcome bonus 90,91 AVE** (Genesis Airdrop) — menu 2 di skrip, atau dari aplikasi. Kalau gagal, selesaikan dulu tugas awal di aplikasi (join channel @Avedropchannel + buka website).
3. Stake **18,2 AVE Starter** (menu 3 di skrip, atau dari aplikasi) — dapat **0,02 USDT/hari**, lock **30 hari**.

## Cara earn

- **Check-in harian + spin + collect profit stake** (menu 1 di skrip, 1x/hari).
- **Referral:** bonus dari teman yang daftar pakai link kamu.

## Min WD & syarat (jujur)

- **Min WD: 1 USDT (fee 5%)**, terverifikasi live dari API.
- **Payout BELUM TERBUKTI** (per 4 Des 2026): belum ada WD yang landing.
- **AVE HANYA bisa di-swap setelah stake selesai (lock 30 hari)** — bukan instan. Saldo USDT masih kecil, butuh ~50 hari kolek sampai min WD.
- Listing Desember (Solana + TON), tanggal belum ada.

## Skrip otomatis

`avedrop_umum.py` — 1 akun (menu + mode `--auto` buat cron):

```bash
pip install telethon requests
python3 avedrop_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `MY_TG_ID` = Telegram user ID kamu (angka)
- `REF` = kode referral pengundang (boleh kosong)

**Tidak ada deposit, top-up, atau withdraw otomatis di skrip ini.** WD dilakukan manual dari aplikasi setelah saldo USDT mencapai min WD — dan jangan pernah hubungkan wallet yang berisi dana.
