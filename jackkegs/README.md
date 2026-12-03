# JACKKEGS — Farming JK Gratis, WD 0,2 GRAM

Bot: **@JackKegsbot** — Mini App di `cryptofarminiapp.online`.

## Cara daftar (gratis)

1. Buka bot: https://t.me/JackKegsbot/app?startapp=ISI_ID_TELEGRAM_KAMU (ganti `ISI_ID_TELEGRAM_KAMU` dengan Telegram user ID kamu untuk link referral sendiri)
2. Start farming (siklus 8 jam), kerjakan tugas yang ada.

## Cara earn

- **Farming: klaim tiap 8 jam** (~400 JK per klaim).
- **Tugas:** subscribe channel dan tugas lain, reward JK.
- **Referral:** bonus dari teman yang daftar pakai link kamu, bisa diklaim berkala.

## Min WD & syarat (jujur)

- **Min WD: 100.000 JK = 0,2 GRAM (fee 25%).** Rate server: 500.000 JK = 1 GRAM.
- **Payout BELUM TERBUKTI** (per 4 Des 2026): belum ada WD yang landing. Jangan deposit — farming gratis tidak butuh modal.

## Skrip otomatis

`jackkegs_umum.py` — 1 akun (menu + mode `--auto` buat cron):

```bash
pip install telethon requests
python3 jackkegs_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `MY_TG_ID` = Telegram user ID kamu (angka)

Skrip: login Mini App → klaim farming (atau start siklus baru) → klaim bonus referral → tampilkan saldo. **Tidak ada pembayaran, top-up, deposit, atau withdraw otomatis di skrip ini.** Jalankan 3x sehari (tiap ~8 jam) supaya farming tidak menganggur.
