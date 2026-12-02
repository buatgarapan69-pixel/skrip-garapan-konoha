# VOLTIX — Mining VLX Gratis (Min WD 0,15 USDT)

Bot: **@VoltixNftbot** (Telegram Mini App, miniapp-chi-kohl.vercel.app, token VLX)

Sumber: @AirdropPandaa msg 10611, 2 Des 2026 11:15 UTC ("VOLTIX MIRIP TAVORA").

## Cara daftar (gratis)

1. Buka bot: https://t.me/VoltixNftbot
2. Tap Mini App, join channel @VoltixOffical
3. Check-in + spin harian, beli Node S gratis (50 VLX awal)
4. Tanpa HP/OTP/deposit

## Cara earn

- **Node S: 1 VLX/hari x 200 hari** (dibeli gratis dari 50 VLX locked awal)
- **Check-in: +0,1 VLX/hari**, **spin gratis 1x/hari** (0,2–0,5 VLX)
- **Task join channel: +0,01 USDT** (sekali)
- **Referral: 10% komisi** mining teman + 1 spin per teman terverifikasi (teman selesai 1 task)
- Harga di app: 1 VLX = ~0,099991 USDT

## Min WD & syarat (jujur)

- **Min WD: 0,15 USDT (BEP20/TON), fee 0** — nilai LIVE, dibaca skrip tiap jalan
- **Payout TERBUKTI UNTUK USER LAIN (2 Des 2026)**: 3 WD (0,10 / 0,15 / 0,16 USDT) terverifikasi landing on-chain BSC. WD akun probe sendiri BELUM landing — WD pertama baru bisa diajukan ~hari ke-2/3 (butuh ~1,5 VLX). Bukan jaminan WD kamu langsung cair.
- **Laju**: ~1,35 VLX/hari per akun (node 1 + check-in 0,1 + spin ~0,25) = ~0,135 USDT/hari. WD pertama ~hari ke-2/3, lalu WD tiap ~1–2 hari.

## Peringatan penting

- **ADMIN AKTIF UBAH SETTING**: min WD naik 0,1 → 0,15 dan hadiah spin turun 0,3 → 0,2 dalam satu hari (2 Des 2026). Selalu cek min WD live sebelum WD.
- **Deposit min 1 USDT (BEP20) / GRAM — TIDAK PERLU, jangan deposit.** Jalur gratis sudah cukup sampai WD pertama.
- DB app saat probe: 28 WD pending vs 4 approved — admin bayar bertahap, pantau channel @voltixpayment.
- Skrip ini TIDAK PERNAH deposit/top-up. JANGAN kirim dana ke siapa pun.
- File sesi (voltix_umum.session) JANGAN dibagikan ke siapa pun.

## Cara pakai skrip

1. `pip install telethon requests`
2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
3. Isi bagian KONFIG di `voltix_umum.py` (API_ID, API_HASH, REF_CODE kode referral pengundang — boleh kosong, WD_ADDR alamat BEP20 kamu)
4. Jalankan: `python3 voltix_umum.py`
   - Login pakai nomor HP Telegram kamu + kode yang dikirim Telegram
   - Skrip /start bot, daftar di Mini App, join channel, klaim check-in + spin + task, beli Node S, lalu tampilkan saldo + link referral kamu
5. Ulangi tiap hari untuk klaim node + check-in + spin + swap. WD otomatis hanya kalau `AUTO_WD = True` dan saldo >= min WD.
