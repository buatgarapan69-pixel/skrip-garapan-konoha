# NSNYANGSHICHANG — Prediksi Pasar, Kumpulin Gram Gratis

Bot prediksi pasar TGB (ToNanyang): daftar gratis, check-in harian, tap
mining, dan prediksi event (Fed, BTC, AI, dll) pakai TGB. TGB bisa diklaim
jadi Gram kalau saldo mencapai threshold — tanpa potong TGB.

- Daftar: +500 TGB + 1 Gram (gratis, tanpa deposit)
- Check-in harian: +100 TGB (streak Day 3 +200, Day 7 +600)
- Tap crowd mining: +10 TGB/tap, maks 1.500 TGB/hari
- Mining harian otomatis: 1% saldo tiap 12:00 SGT
- Prediksi: beli Yes/No, harga = probabilitas, menang dibayar 1 TGB/saham
- Klaim Gram (threshold, TANPA potong TGB, 1x per tier):
  saldo ≥2.000 TGB → 1 Gram, ≥10.000 TGB → 5 Gram, ≥50.000 TGB → 10 Gram
- Min WD: 10 Gram, fee 0, WD manual admin max 24 jam ke wallet TON
  (bind 1x, tidak bisa ganti)

> **Jujur:** payout **BELUM TERBUKTI**. Ini garapan grind, bukan instan.
> Perkiraan solo ~1.600 TGB/hari: 10.000 TGB ~6 hari (Gram 7),
> 50.000 TGB ~4 minggu (Gram 17 → WD).

> **PERINGATAN IP:** server membandingkan IP overlap untuk referral
> ("IP 重叠会先挂起复核" — reward ditahan untuk review, abuse = hangus).
> JANGAN daftarkan banyak akun dari 1 IP yang sama untuk referral.
> Skrip ini SATU AKUN SAJA. Fleet referral TIDAK disediakan.

## Cara pakai

```bash
pip install telethon
python3 nsnyang_umum.py
```

1. Isi `MAIN_TG_ID` (ID Telegram akun utamamu, angka — lihat @userinfobot)
   dan `REF_LINK` di atas skrip dengan link referral kamu sendiri (daftar
   dulu sekali di https://t.me/nsnyangshichang_bot — ambil link dari menu
   Agent center di Mini App).
2. Skrip butuh sesi Telethon akun utamamu (`apicred`/`tgsession` dari
   setup masing-masing) untuk mengambil initData Mini App yang segar
   tiap jalan. Tanpa itu, API tidak bisa dipanggil.
3. Menu: `[1]` Status `[2]` Daily run (check-in + tap + claim-all +
   klaim prize) `[3]` Post Konoha + reaksi + komen `[4]` Laporan Markas.
4. Cron daily run (check-in reset tiap 00:00 SGT = 23:00 WIB):
   `0 8 * * * /path/venv/bin/python /path/nsnyang_umum.py --auto`
   (jam 08:00 WIB — setelah check-in harian tersedia).

## Catatan

- Jangan pernah hubungkan wallet berisi dana, jangan deposit/top-up.
- Taruhan prediksi pakai TGB gratis saja; harga pasar sudah mencerminkan
  probabilitas (tidak ada edge gratis — jangan all-in).
- Menu `[3]`–`[4]` (posting + laporan) khusus setup Admin Konoha —
  lewati kalau tidak ada.
