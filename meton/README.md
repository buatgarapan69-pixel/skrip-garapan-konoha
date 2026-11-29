# METON MINING — Mining MTN Gratis (Token TON Sudah Listing)

Bot: **@MetonMiningBot** (Mini App di meton-project.vercel.app)

## Cara daftar (gratis)

1. Buka bot: https://t.me/MetonMiningBot
2. Tap **🚀 Open miniapp**
3. Join 2 channel: @metonnews + @metonpayments (tugas, masing-masing 1 MTN)
4. Klaim kode promo `MTNCOMUNITY` = **30 MTN** (dari @metonnews, masa berlaku 12 jam — bisa jadi sudah expired saat kamu baca ini)

## Cara earn

- **Mining: 8 MTN/jam**, sesi 2 jam = 16 MTN/sesi. **Wajib hubungkan wallet TON dulu** (di Mini App, lewat Tonkeeper — gratis, tanpa kirim dana).
- **Box: 1–8 MTN sekali main**, maks 8x/hari, cooldown 3 jam.
- **Check-in harian: 3–10 MTN/hari** (hari 1 = 3, naik sampai 10).
- **Tugas: 2 channel = 1 MTN** masing-masing (sekali saja).
- **Referral**: bonus **10 MTN** + komisi **20%** dari penghasilan teman. Komisi masih "pending" sampai teman terverifikasi (wallet + verifikasi 0,07 TON).

## Min WD & syarat (jujur)

- **Min WD: 500 MTN (~$5)** — klaim sumber "300 MTN" itu **salah**, angka live dari API = 500.
- **WD butuh wallet TON + verifikasi 0,07 TON (~$0,17)**. JANGAN bayar verifikasi sebelum ada bukti payout.
- **Payout BELUM TERBUKTI** (belum ada WD yang landing saat skrip ini ditulis, 29 Nov 2026).
- **Tanpa wallet**: box + check-in cuma ~11–18 MTN/hari → WD 500 butuh ~30 hari. **Dengan mining**: ~200 MTN/hari → WD ~3 hari.
- Token MTN sudah listing (~$0,01, FDV ~$300 ribu, likuiditas ~$10 ribu, bisa swap di STON.fi).

## Skrip otomatis (1 akun)

`meton_umum.py` — login Mini App + check-in + box + tugas + coba start mining, sekali jalan.

```bash
pip install telethon requests
python3 meton_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu

**Peringatan:** jangan pakai banyak akun dari 1 IP — pakai 1 akun = 1 IP, atau proxy residensial beda per akun. Skrip ini untuk 1 akun saja.

## Status

- Probe 29 Nov 2026: bot hidup, Mini App + API jalan. Naruto: 36 MTN (box 1 + check-in 3 + tugas 2 + kode 30).
- Fleet 29/29 daftar pakai ref Naruto, total 1.126 MTN, referral Naruto 29 orang, pending komisi 225,2 MTN.
- Konoha: https://t.me/c/3719779597/2416
- Dipantau: WD pertama setelah ada yang mencapai 500 MTN + keputusan verifikasi 0,07 TON.
