# GRAMBITE — Nonton Iklan Dapat TON (Gratis)

Bot: **@GrambiteaiBot** (bot Telegram biasa, PremiumBCreatorBot — bukan Mini App)

## Cara daftar (gratis)

1. Buka bot: https://t.me/GrambiteaiBot?start=123456789 (ganti `123456789` dengan Telegram user ID kamu untuk link referral sendiri)
2. Join 7 channel syarat: @Coming2040, @pandalooker20, @cryptotechdealss, @opayeagle, @LordFoxUpdate, @Comings7oon + Dev Channel (invite `t.me/+nG6MeUR6-YhjOGM0`)
3. **Dev Channel butuh approve admin** — request join dikirim, approve bisa makan waktu berjam-jam (akun utama: ~3 jam). Selama belum di-approve, menu terkunci.
4. Klik **CHECK** → tonton iklan → klik **CHECK AGAIN** → menu terbuka.

## Cara earn

- **Nonton iklan (Watch and Earn): 100 iklan = 1 TON.** Progress per akun tersimpan (contoh: 10/100).
- **Iklan WD (menu AutoPay Ton Withdrawal): tonton 10 iklan LEWAT MENU INI untuk membuka kunci WD.** Counter ini TERPISAH dari counter Watch and Earn — iklan earn tidak menambah progress WD.
- **Referral: 0,04 Gram per referral** (GRAM di bot ini = TON, sesuai janji bot).
- **Daily Tasks: 1 tugas, Kashiva +0,05 Gram** — butuh daftar di situs Kashiva + kirim screenshot dashboard secara MANUAL. Tidak otomatis di skrip ini.
- **JANGAN klik tombol "Claim 0.1 Gram" di My Profile**: itu cross-promo ke bot lain (GitcoinMiningBot), bukan bagian Grambite.

## Min WD & syarat (jujur)

- **Min WD: BELUM TERKONFIRMASI.** Bot tidak pernah menampilkan angka min WD di menu mana pun. WD terkunci sampai 10 iklan WD ditonton; setelah terbuka, menu hanya bilang "No balance to withdraw!" tanpa angka. Jangan WD sebelum saldo cukup & angka min WD terlihat.
- **WD butuh alamat TON** (menu "Set Ton Address", format EQ/UQ 48 karakter). Isi alamat TON kamu sendiri — jangan pakai alamat orang lain.
- **Payout BELUM TERBUKTI** (per 29 Nov 2026): channel Payment Proof bot ini mencurigakan — banyak pesan "Payment Failed — Wallet not saved" tapi saldo tetap terpotong. Belum ada WD yang landing on-chain. Jangan anggap pasti bayar.
- **Referral dihitung setelah yang diajak lolos gate**: 29 akun fleet sudah `/start` pakai ref utama, tapi Total Referrals akun utama masih 0 karena semua akun fleet masih tertahan di gate Dev Channel (menunggu approve admin). Referral baru terhitung setelah akun yang diajak lolos gate.

## Skrip otomatis

`grambite_umum.py` — 1 akun (menu + mode `--auto` buat cron):

```bash
pip install telethon
python3 grambite_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu (taruh di `./sessions/`)
- `REF_UID` = Telegram user ID kamu (angka) — untuk link referral

Menu: [01] daftar + lewati gate · [02] My Profile · [03] tonton iklan earn · [04] tonton iklan WD · [05] cek menu WD + profil · [06] keluar.

`grambite_fleet.py` — banyak akun sekaligus (paralel, 5 akun bersamaan):

```bash
pip install telethon python-socks
python3 grambite_fleet.py
```

- Semua session di `./sessions/` (kecuali akun utama) ikut fleet.
- Proxy OPSIONAL via `proxy.txt` (1 baris `http://user:pass@host:port`). Kalau proxy mati/tidak ada → DIRECT + dicatat. Tiap akun pakai sesi proxy sendiri.
- **Pelajaran proxy**: sid proxy TIDAK BOLEH mengandung tanda dash — pakai uuid hex TANPA dash, kalau tidak proxy menolak auth (407).
- **Pelajaran channel**: access hash channel itu PER-SESSION (bukan global) — tiap akun WAJIB resolve sendiri via `get_entity()` sebelum join, kalau tidak `ChannelInvalid`.
- Fleet JANGAN WD (hanya akun utama yang WD, kalau sudah memenuhi syarat).

`grambite_post.py` — posting 1x ke channel Telegram (foto profil bot + caption). Isi `CHANNEL` + `REF_LINK` di KONFIG.

`grambite_react_comment.py` — komentar + reaction di postingan channel (pakai akun-akun fleet). Isi `CHANNEL` + `POST_ID` di KONFIG. Reaction hanya dari set aman (10–11 jenis, tanpa 🚀 💰 🥳 😂).

**Peringatan:** jangan pakai banyak akun dari 1 IP tanpa proxy — pakai 1 akun = 1 sesi proxy, atau jalankan direct dengan risiko sendiri. Bot ini murni Bot API (backend hanya terima Telegram user ID, tidak ada Mini App/API) sehingga IP-compare tidak mungkin secara arsitektur — tapi tetap patuhi aturan main bot.

## Status

- Probe 29 Nov 2026: bot hidup, gate lolos (akun utama), menu lengkap.
- Naruto: 10/100 iklan earn, 10/10 iklan WD (WD TERBUKA), saldo 0,00 Gram, referral 0 (fleet masih gate).
- Fleet 29/29 daftar pakai ref Naruto, join 8/8 channel (6 publik + 2 extra: @smartupdate011, @xyronwallet), request Dev Channel terkirim semua — semua GATED (menunggu approve admin Dev Channel). Retry CHECK harian via cron.
- Konoha: https://t.me/c/3719779597/2420
- Dipantau: approve Dev Channel fleet → referral Naruto naik? → saldo fleet → min WD (kalau bot menampilkannya setelah ada saldo) → WD pertama + bukti on-chain.
