# AUREX MINING — Skrip Umum 1 Akun (Gratis)

Mining + tugas harian di Telegram, dibayar **GRAM (TON)**.
Bot: [@Aurexmine_bot](https://t.me/Aurexmine_bot)

## Fakta (live, 30 Nov 2026)

| Item | Nilai |
|---|---|
| Min WD | **100 AUREX = 0,1 GRAM**, fee 0 |
| Mining | 1 AUREX tiap 4 jam |
| Tugas harian | 18 AUREX/hari (6 tugas valid; 1 tugas rusak: `@EARNXASHIK` tidak bisa diverifikasi bot) |
| Referral | +5 AUREX tiap referral terverifikasi (referral valid setelah start mining + 2 tugas) |
| Deposit | **TIDAK ADA** — tanpa gate deposit, gratis total |
| Payout | **TERBUKTI 1x** — WD #1 0,1 GRAM (= 0,1 TON) landing 29 Nov 2026 00:59 WIB, terverifikasi on-chain |

> WD **hanya ke alamat TON** (format `UQ...`/`EQ...`). Alamat BEP20 `0x...` ditolak aplikasinya — GRAM adalah token TON.

## Cara pakai (Termux / VPS)

```bash
pip install telethon
python3 aurex.py
```

Isi dulu di bagian atas `aurex.py`:

1. `API_ID` / `API_HASH` — dari https://my.telegram.org (milik kamu sendiri)
2. `SESSION_NAME` — nama file sesi, mis. `"akun_saya"` (login pertama minta nomor HP + kode OTP Telegram kamu)
3. `MY_REF` — kosongkan kalau kamu akun utama; isi UID referrer (angka di belakang `ref_` pada link) kalau daftar pakai link teman
4. `TON_ADDRESS` — alamat TON kamu (Tonkeeper) untuk withdraw

Lalu pilih menu di dalam skrip (1 perintah saja):

- `[1]` Daftar + start mining + kerjakan tugas
- `[2]` Cek saldo + status WD
- `[3]` Klaim mining (tiap 4 jam) + tugas harian
- `[4]` Ajukan WD (min live, ke alamat TON)

## Cara kerja

- Token API diambil **langsung dari JS publik Mini App** (`https://aurex-apps.vercel.app`) tiap kali jalan — tidak ada token yang disimpan di skrip ini.
- Registrasi, mining, tugas, dan WD meniru persis alur client Mini App (backend Upstash Redis milik developer Aurex).
- Channel tugas di-join via akun Telegram kamu sendiri (Telethon).
- **Tidak ada** private key, session, password, atau link referral orang lain di skrip ini.

## Peringatan

- Jangan deposit apa pun — garapan ini gratis. Kalau ada yang minta deposit/top-up, itu bukan dari skrip ini.
- WD diproses manual oleh admin; kalau >3 hari tidak landing, anggap scam dan berhenti.
- Config (rate, min WD, bonus referral) dikontrol admin dan bisa berubah sewaktu-waktu — skrip selalu baca config live.
