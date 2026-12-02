# VELPAY — Earn USDT Gratis di Telegram

Bot: [@VelPayBot](https://t.me/VelPayBot) — Mini App `earn`.
Tugas channel Telegram + nonton iklan + referral, dibayar USDT (BEP20).

## Angka (terverifikasi live, 2 Des 2026)

- Tugas channel: **$0,03 per tugas** (14 tugas channel tersedia)
- Iklan: **$0,005 per iklan, maks 50/hari = $0,25/hari**
- Referral: **$0,03** per teman join + **$0,02** kalau teman selesaikan 3 tugas
- Min WD: **$1,00** (BEP20), WD kebuka setelah **5 tugas** selesai
- Fee WD: **30%** (WD $1,00 → terima $0,70 di postingan channel, ~$0,665 on-chain)
- Payout **TERBUKTI**: 3 WD user lain terverifikasi on-chain (BSC) sebelum eksekusi

## Cara pakai

```bash
pip install telethon
python3 velpay_umum.py klaim    # sekali sehari (mis. cron 07:00)
python3 velpay_umum.py          # menu interaktif
python3 velpay_umum.py status   # cek saldo saja
```

Isi dulu bagian **KONFIG** di `velpay_umum.py`:

1. `API_ID` + `API_HASH` — dari https://my.telegram.org/apps
2. `REF_CODE` — kode referral KAMU SENDIRI (buka Mini App → Friends → salin
   invite link → ambil bagian setelah `startapp=`, contoh `ref0000000000`).
   Kosongkan (`""`) kalau belum punya — tetap bisa earn, cuma tanpa bonus ref.
3. `WD_ADDR` — alamat BEP20 (USDT BSC) KAMU SENDIRI. WD tidak bisa dibatalkan.
4. `SESSION_NAME` — nama file sesi lokal (default `velpay`).

## Catatan

- **Gratis saja** — tanpa deposit/top-up. Jangan bayar apa-apa ke bot ini.
- Tugas jenis *screenshot* (channel WhatsApp, pendaftaran situs luar) TIDAK
  dikerjakan skrip ini — cuma tugas channel Telegram yang diverifikasi otomatis.
- Iklan: server rate-limit kalau terlalu cepat. Skrip sudah pakai jeda 6 detik
  + retry 60 detik kalau kena 429. Jangan dipercepat.
- Saldo per akun mentok ±$0,39 dari tugas channel saja — jalan utama ke min WD
  adalah referral + iklan harian ($0,25/hari, 4 hari → $1,00).
- Min WD / fee / jumlah tugas bisa berubah sepihak oleh admin — skrip selalu
  baca nilai live dari server tiap jalan.
