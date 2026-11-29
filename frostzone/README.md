# FROSTZONE — @FrostZone_app

Bot Telegram gratis: mining token $FROST di TON, tanpa deposit.
Token sudah listing di STON.fi.

## Cara pakai (Termux)

```bash
pkg install git python -y
git clone https://github.com/buatgarapan69-pixel/skrip-garapan-konoha.git
cd skrip-garapan-konoha/frostzone
pip install telethon python-socks
python3 frostzone_probe1.py
```

Isi dulu di bagian `KONFIG` dalam tiap skrip:

- `API_ID` + `API_HASH` — ambil di https://my.telegram.org/apps
- `REF_UID` (di `frostzone_daily.py` + `frostzone_fleet.py`) — ID Telegram
  akun utama kamu (angka saja). Akun fleet daftar pakai ref ini.
- `CHANNEL` + `MSG_ID` (di `frostzone_post.py` /
  `frostzone_react_comment.py`) — ID channel/grup + ID pesan postingan
  kamu, kalau mau pakai skrip posting/reaksi.
- `proxy.txt` (opsional, satu baris) — `http://user:pass@gate.aeonproxy.com:7000`.
  Kalau tidak ada, skrip jalan DIRECT (risiko flag lebih tinggi).

Sesi Telegram (`.session`) taruh di folder `sessions/` (satu file per akun,
nama file = nama akun di daftar `ACCOUNTS`). Saat pertama jalan, login
pakai nomor HP Telegram kamu + kode yang dikirim Telegram.

## Urutan pakai

1. `python3 frostzone_probe1.py` — probe bot (read-only, tanpa WD).
2. `python3 frostzone_fleet.py` — daftarkan akun fleet di bawah ref kamu
   (join 3 channel + klaim mining + daily check-in).
3. `python3 frostzone_daily.py` — klaim harian semua akun (menu bernomor),
   atau `python3 frostzone_daily.py --auto` untuk cron.
4. `python3 frostzone_post.py` — posting 1x ke channel kamu
   (foto + caption sudah disiapkan, link ref pakai ID kamu).
   Foto tidak ikut di repo: simpan foto profil bot FrostZone
   sebagai `frostzone_bot.jpg` di folder ini kalau mau posting
   pakai foto; kalau tidak ada, skrip posting teks saja.
5. `python3 frostzone_react_comment.py` — reaksi + komentar fleet di
   postingan kamu (isi dulu `CHANNEL_ID` + `MSG_ID`).

## Yang didapat (hasil probe Tim Konoha, 29 Nov 2026)

- Daftar gratis: `/start` bot, join 3 channel (@FrostZoneOfficial,
  @FrostZonePay, @FrostZoneChat), buka Mini App, start mining
- Mining: **300 FROST/hari** | Tugas join channel: **20 FROST** |
  Daily check-in: **5 FROST/hari** | Referral: komisi **5%**
- Min WD: **10.000 FROST (~$52)** | Fee WD: **5%** |
  Syarat WD: umur akun min 7 hari
- Saldo Tim Konoha saat probe: akun utama 29 referral terverifikasi
  server, fleet 29/29 daftar

## Status payout — BACA DULU

**BELUM TERBUKTI (29 Nov 2026).** Channel payout bot masih kosong,
WD pertama belum pernah landing. Grind ke min WD sekitar **33 hari** —
bukan instan. Dipantau 3 hari sejak WD pertama diajukan: kalau >3 hari
tidak landing, garapan ini kami nyatakan scam dan skrip dihentikan.

Jangan pernah membayar apa pun ke bot ini (deposit/fee tambahan).
Kalau bot minta bayaran untuk WD, berhenti — itu penipuan.

Tiap akun pakai User-Agent acak + device ID unik + sesi proxy sendiri
supaya tidak dianggap satu orang. File sesi (`.session`) JANGAN
dibagikan ke siapa pun.
