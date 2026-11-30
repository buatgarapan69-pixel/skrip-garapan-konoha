# Moai Crew — Free Mint NFT Waitlist

Waitlist free mint NFT **Moai Crew** — supply cuma 484 NFT di
**Robinhood Chain**, gratis, tanpa deposit. Tanggal mint TBA.

## Cara pakai (Termux / Linux, Python 3 stdlib saja)

```bash
python3 moai_crew_umum.py
```

Pilih menu di dalam skrip:

- **[01] Cek status waitlist** — baca API config + status handle/wallet
  (read-only, tanpa login).
- **[02] Submit apply waitlist (API)** — kirim pendaftaran via API
  dengan handle X + alamat wallet EVM **milikmu sendiri** + link
  comment & quote X **asli milikmu**.
- **[03] Cek referral (MC-XXXX)** — lihat status ref code milikmu.
- **[04] Panduan daftar manual** — langkah isi form di browser.

## Cara daftar (tugas X wajib, diverifikasi server)

1. Buka https://moaicrew.xyz
2. Follow `@moaicrew_rh` di X.
3. Like postingan kampanye:
   https://x.com/moaicrew_rh/status/2127137793331581049
4. Comment/reply di postingan itu, salin link komentarnya.
5. Quote-repost dengan teks:
   `Just applied for Moai Crew spot / 484 supply on Robinhood Chain /
   Freemint / Apply here: moaicrew.xyz` — salin link quote-nya.
6. Isi form: handle X + alamat wallet EVM + tempel commentUrl +
   quoteUrl, submit. Atau pakai menu [02] di skrip ini.
7. Simpan ref code kamu (format `MC-XXXX`) — share ke teman buat
   naik antrean.

## Catatan penting

- Server **menolak** apply tanpa commentUrl + quoteUrl asli dari
  handle X kamu. **Jangan submit URL palsu** — aplikasi bisa ditolak
  saat verifikasi.
- Anti-bot timing: server menolak submit yang terlalu cepat
  ("That was quick..."). Skrip ini otomatis kirim `t` 120 detik
  sebelum submit.
- Payout **BELUM TERBUKTI**. Ini waitlist gratis, bukan janji cuan
  instan. Status 30 Nov 2026: waitlist buka, Naruto (Tim Konoha)
  belum terdaftar karena masih menunggu langkah X manual.
- Skrip ini **tidak** meminta private key / seed phrase / sesi
  Telegram. Yang diminta hanya alamat wallet publik (0x...).

## File

- `moai_crew_umum.py` — skrip panduan + submit apply (satu perintah, menu di dalam)
- `README.md` — file ini
