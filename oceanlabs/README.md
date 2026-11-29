# OCEANLABSAI — Starter Deal Gratis, WD Instan USDT BEP20

Bot: **@OceanLabsAI_bot** ("OCEAN LABS | 🧠AI"), Mini App `oceanlabs.biz`, channel `@OceanLabs_EN`.

## Cara daftar (gratis)

1. Buka bot: https://t.me/OceanLabsAI_bot?start=ref_123456789 (ganti `123456789` dengan Telegram user ID kamu untuk link referral sendiri)
2. Join channel `@OceanLabs_EN`
3. Buka Mini App → klaim **starter deal** (profit ~0.021–0.024 USDT, sekali klaim)
4. WD instan ke alamat BEP20 kamu (mode auto)

## Cara earn

- **Starter deal: profit ~0.021–0.024 USDT, SEKALI klaim.** Itu saja yang gratis.
- **TIDAK ADA klaim harian.** `/api/daily-deals` mengembalikan `deals_per_day: 0`, `claimable_count: 0`, `next_due_at_ms: null`. Setelah starter diklaim + WD, garapan ini SELESAI buat akun itu — jangan harap penghasilan berulang.
- **Referral:** ada (link `ref_<user-id>`), tapi bonus referral bukan fokus skrip ini.
- **Investasi ("hingga 10% profit/hari") adalah UPSELL.** Tidak dibutuhkan, tidak dipromosikan di sini. **Jangan top-up / deposit.**

## Min WD & syarat (jujur)

- **Min WD: ~0.021 USDT** (saldo withdrawable dari starter deal langsung di atas min WD — tidak ada angka min WD eksplisit di server, tapi WD 0.021–0.024 USDT berhasil).
- **WD instan ke BEP20**, tanpa deposit, tanpa fee deposit. WD butuh **captcha slider** — skrip mengambil token + target dari `/api/withdraws/captcha` lalu mengirim gerakan slider ke `/api/withdraws/usdt/create`. Kalau captcha gagal, ulangi saja.
- **Payout TERBUKTI (30 Nov 2026):** WD 0.024 USDT landing on-chain (BSC), tx `0x2073e1d7...48ade`, block 136473727. Fleet 27 akun: **27/27 WD sukses, total ~$0,65**. BUKTI BUKAN JANJI — tapi ingat: starter cuma sekali per akun.

## Skrip otomatis

`oceanlabs_umum.py` — 1 akun (menu bernomor, 1 perintah):

```bash
pip install telethon
python3 oceanlabs_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org/apps
- `SESSION_NAME` = nama file session Telethon kamu (taruh di `./sessions/`)
- `REF_UID` = Telegram user ID kamu (angka) — untuk link referral
- `WALLET_BEP20` = alamat BEP20 (0x...) kamu untuk terima USDT
- Proxy opsional: env `AEONPROXY_USER` + `AEONPROXY_PASS` (kosong = direct)

Menu: [01] daftar + join channel + klaim starter · [02] WD starter ke BEP20 · [03] cek saldo/status · [04] keluar.

`oceanlabs_fleet.py` — banyak akun sekaligus (paralel, 3 akun bersamaan):

```bash
pip install telethon python-socks
python3 oceanlabs_fleet.py
```

- Semua session di `./sessions/` ikut fleet. Satu akun = satu wallet BEP20 yang sama di skrip ini (ganti `WALLET_BEP20` dengan alamat kamu).
- Tiap akun pakai fakerandom UA + device ID acak + sesi proxy sendiri (kalau proxy diisi).

## Donasi

Kalau skrip ini membantu, dukung lewat:

- QRIS / e-wallet: lihat [donasi di repo utama](https://github.com/buatgarapan69-pixel/skrip-garapan-konoha)
- EVM: `0xeD16208263f0Bba61aD01163d636B490C292881A`
- SOL: `J8tBGxKYX3tTVVzKM32xwrTShpiANf1GsAG6NU4mVyYD`
- TON: `UQDxwZWjzFKA2BOwCMwCYJFgTHOwiR7Y_3G12ToL33J8Ciyg`
