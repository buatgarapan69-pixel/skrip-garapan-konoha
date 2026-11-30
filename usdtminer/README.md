# USDTMINER — Game Mining USDT, Gratis (Referral 3%/2%/1%)

Bot: **@usdtmrnbot**

## Cara daftar (gratis)

1. Buka bot: https://t.me/usdtmrnbot
2. Tap **🎮 Play now**, selesaikan tutorial (dapat 3 GPU gratis: 2x free_1 lalu merge jadi free_2 + free_3)
3. Klaim login harian + tap Scrapyard tiap hari — selesai, tanpa modal, tanpa deposit

## Cara earn

- **Mining: ~1.500 gram/hari** (3 GPU starter) — mining jalan 24/7, klaim tiap 2 jam, siklus room 8 jam.
- **Tugas harian: 200–2.500 Gold** — login 200, collect 400, taps 300, video 1.000, claimfree 300, upgrade 300; bonus 1.500 Gold kalau semua selesai.
- **Scrapyard: Gold s.d. 25.000/hari** — tap (energi 100, regen tiap 3 menit), Scrap diubah jadi Gold.
- **Crate: 10.000 Gold** — beli box GPU, merge 2 GPU sama jadi tier lebih tinggi (sukses 90% di tier 1).
- **Referral: komisi 3%/2%/1%** dari gram teman (3 level) + 10.000 Gold kalau teman capai level 15.

## Min WD & syarat (jujur)

- **Min WD: 1 USDT = 1.000.000.000 gram** — angka dari API live (wallet state), bukan dari postingan channel.
- **WD ke wallet TON, fee WD 0** (live).
- **GRATIS tapi laju SANGAT lambat**: ~1.500 gram/hari berarti min WD 1 USDT butuh ~665.000 hari per akun gratisan. Room gratis hidup 90 hari.
- **Payout BELUM TERBUKTI** (belum ada WD yang landing saat README ini ditulis, 30 Nov 2026).
- Room berbayar (0,35 USDT dst.) TIDAK disarankan sebelum ada bukti payout — jangan deposit dulu.

## Skrip otomatis (1 akun)

`usdtminer_umum.py` — /start + buka Mini App + tutorial 1–23 + merge + klaim login + tap Scrapyard 10x + tampilkan saldo & laju, sekali jalan.

```bash
pip install telethon
python3 usdtminer_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `MY_REF_CODE` = kode ref kamu sendiri (opsional, lihat di menu Friends di game)

**Peringatan:** jangan pakai banyak akun dari 1 IP — pakai 1 akun = 1 IP, atau proxy residensial beda per akun. Skrip ini untuk 1 akun saja.

## Status

- Probe 30 Nov 2026: bot hidup, gate lolos, tutorial + merge + klaim jalan. Naruto: tutorial selesai (tut 99), GPU free_3 + free_2, Gold 200, gram 0, laju 1.503 gram/hari.
- Fleet 27/27 daftar pakai ref Naruto, semua tutorial selesai, masing-masing laju 1.503 gram/hari. Friends Naruto: 27.
- Konoha: https://t.me/c/3719779597/2447
- Dipantau: klaim mining pertama (~13:04 WIB 30 Nov) + WD pertama 1 USDT — menunggu saldo cukup (sangat lama).
