# MINER WOOLY — Grow Wool, Shear $WOOL (Min WD 1000 WOOL ~$1,4)

Bot: **@WoolyOgBot** (Telegram Mini App, app.wooly.site)

Sumber: AirdropRangerPink msg 58606 + AirdropLahat msg 15229, 1 Des 2026.

## Cara daftar (gratis)

1. Buka bot: https://t.me/WoolyOgBot/app
2. Buka Mini App, klaim **reward OG** (dari umur akun Telegram kamu — Naruto: 2 tahun = 20 WOOL)
3. Check-in harian + join 3 channel (WoolyNews, WoolWithdrawal, BoosWooly)
4. Konek wallet TON di Mini App (dari HP) supaya mining jalan

## Cara earn

- **OG reward**: sekali, dari umur akun Telegram (Naruto: +20 WOOL)
- **Check-in harian**: 5–11 WOOL/hari (hari 1 = 5)
- **Tugas channel**: 25 WOOL/hari (WoolyNews 10 + WoolWithdrawal 10 + BoosWooly 5), bisa diulang tiap hari
- **Mining**: 6,25 WOOL/hari — TAPI paused sampai wallet TON dikonek
- **Referral**: 100 WOOL per teman — HANYA kalau temanmu verifikasi wallet juga (+10% dari wool yang mereka hasilkan, selamanya)
- **Shop**: miner 3–30 GRAM (berbayar, jangan dibeli dulu)

## Min WD & syarat (jujur)

- **Min WD: 1000 WOOL (~$1,4)**, fee 70 WOOL, maks 10000, 1x/hari, ke wallet TON
- **WD BUTUH verifikasi wallet 0,05 GRAM** (sekali bayar, ~$0,13). Jangan bayar kalau belum yakin.
- **Payout ORANG LAIN terverifikasi (2 Des 2026)**: 3 WD di feed publik app ($1,34–$1,51), 1 tx dicek on-chain — sukses, dari wallet Wooly. **WD kami sendiri BELUM** (saldo Naruto baru 50/1000).
- **Laju gratisan**: check-in + tugas ~30 WOOL/hari → min WD ~30 hari kalau klaim rutin (lebih cepat kalau wallet dikonek: +6,25/hari).
- Token $WOOL jetton TON: `EQBZv_-0ryTN0RoUOBvsHJOGJeA2CIl6iemkna3ThRtA1bEB`, harga live ~$0,0014.

## Peringatan penting

- **FLEET / TUYUL TIDAK JALAN**: referral cuma dihitung kalau teman verifikasi wallet (0,05 GRAM per akun). 30 akun × 0,05 = 1,5 TON biayanya, lebih besar dari baliknya (3000 WOOL ~$4,3). Jangan tuyul.
- **Mining butuh konek wallet dari HP** (TonConnect + tanda tangan). Tidak bisa dari VPS/skrip.
- Server punya proteksi multi-akun (fingerprint perangkat). Satu perangkat, satu akun.
- Skrip ini TIDAK meminta seed phrase / private key — jangan pernah isi itu di mana pun.

## Cara pakai skrip

1. `pip install telethon requests`
2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
3. Isi KONFIG di `wooly_umum.py` (API_ID, API_HASH, SESSION_FILE)
4. `python3 wooly_umum.py` — pilih menu, atau `python3 wooly_umum.py klaim` buat cron harian
