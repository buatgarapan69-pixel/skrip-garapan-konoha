# GIFTLEE — Free Case & Daily Wheel, WD 0,1 GRAM

Bot: **@Giftleebot** — Mini App di `giftlee.top`.

## Cara daftar (gratis)

1. Buka bot: https://t.me/Giftleebot
2. Buka Mini App, selesaikan tugas awal (subscribe channel + share).
3. Connect wallet TON dari Mini App (di HP) — wajib sebelum WD bisa jalan.

## Cara earn

- **Free Case (harian):** spin gratis 1x/hari, hadiah gift → settle jadi saldo GRAM.
- **Daily Wheel (harian):** spin harian, hadiah GRAM.
- **Referral:** bonus dari teman yang daftar pakai link kamu.

## Syarat tugas (jujur — invite-gate)

- Free Case butuh: subscribe 4 channel + share 3x + **invite 1 teman**.
- Daily Wheel butuh: subscribe channel + **5 teman**.
- **PENTING: tugas invite TIDAK menghitung referral** (diuji 3 Des 2026: pendaftar baru lewat link referral tidak menaikkan progress invite). Spin baru terbuka kalau ada teman yang benar-benar daftar. Jangan buang waktu bikin akun kedua — tidak akan lolos.

## Min WD & syarat (jujur)

- **Min WD: 0,1 GRAM**, ke wallet TON yang sudah terhubung.
- **WD 0,1 GRAM TERBUKTI LANDING (3 Des 2026).**
- WD otomatis oleh skrip hanya jalan kalau saldo ≥ 0,1 GRAM **dan** wallet sudah connect.

## Skrip otomatis

`giftlee_umum.py` — 1 akun (menu + mode `--auto` buat cron):

```bash
pip install telethon
python3 giftlee_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `MY_TG_ID` = Telegram user ID kamu (angka)

Jalankan 1x sehari (cron `--auto`). Skrip ini 1 akun saja — jangan pakai 1 sesi untuk banyak akun. **Tidak ada deposit atau top-up di skrip ini.**
