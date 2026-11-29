# ALLIGATOR — Klaim DOGE Gratis Tiap Jam (Referral 1 DOGE)

Bot: **@AlligatorAppBot**

## Cara daftar (gratis)

1. Buka bot: https://t.me/AlligatorAppBot
2. Join **3 channel**: @AlligatorApp, @Acronummol, @zuzurx, lalu klik **✔️ I'm subscribed**
3. Menu terbuka — selesai, tanpa modal, tanpa deposit

## Cara earn

- **Klaim: 0,25 DOGE/jam** — tekan tombol `Alligator 🐊` di menu, cooldown ~57 menit.
- **Referral: 1 DOGE/teman** yang daftar lewat link kamu. Bonus langsung masuk, ada notif "New referral" + saldo naik.
- **Bonus awal: 0 DOGE** — jadi andalan cuma klaim + referral.

## Min WD & syarat (jujur)

- **Min WD: 20 DOGE** — angka dari channel sumber. Bot menerima jumlah 20 saat WD (langsung minta alamat), jadi konsisten dengan klaim 20.
- **WD butuh alamat DOGE native (awalan `D...`)**. Alamat BEP20 (`0x...`) **DITOLAK** bot: "Invalid DOGE Address!".
- **Payout BELUM TERBUKTI** (belum ada WD yang landing saat README ini ditulis, 29 Nov 2026).
- Menu **Mining** di bot cuma iklan ke bot lain (GiftomaniaBot), bukan fitur Alligator — abaikan.
- Tanpa referral, 20 DOGE butuh 80x klaim (~3,5 hari klaim tiap jam). Dengan referral jauh lebih cepat.

## Skrip otomatis (1 akun)

`alligator_umum.py` — /start + join 3 channel + I'm subscribed + klaim 0,25 DOGE + cek saldo, sekali jalan.

```bash
pip install telethon
python3 alligator_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `MY_REF` = ID Telegram kamu (untuk link referral kamu sendiri, boleh kosong)

**Peringatan:** jangan pakai banyak akun dari 1 IP — pakai 1 akun = 1 IP, atau proxy residensial beda per akun. Skrip ini untuk 1 akun saja.

## Status

- Probe 29 Nov 2026: bot hidup, gate lolos, klaim + referral jalan. Naruto: 28,25 DOGE (klaim 0,25 + 28 referral x 1 DOGE).
- Fleet 28/28 daftar pakai ref Naruto, masing-masing klaim 0,25 DOGE.
- Konoha: https://t.me/c/3719779597/2427
- Dipantau: WD pertama 20 DOGE — menunggu alamat DOGE native (BEP20 ditolak bot).
