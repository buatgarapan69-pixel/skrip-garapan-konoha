# PUNK MINER — Gali PUNK Gratis (Min WD 500 PUNK ~2,6 TON)

Bot: **@PUNK_Miner_bot** (Telegram Mini App, punk.kozow.com)

Sumber: Winner_Airdrop msg 42277 + FtomyshareProject msg 26403, scan buru 1 Des 2026 22:35 WIB.

## Cara daftar (gratis)

1. Buka bot: https://t.me/PUNK_Miner_bot
2. Tap **Open PUNK Miner** (Mini App)
3. Konek wallet TON kamu
4. Start mining — tanpa join channel, tanpa HP/OTP/deposit

## Cara earn

- **Mining: 1 PUNK/jam**, sesi 4 jam = 4 PUNK per klaim
- **Referral: 5 PUNK** per teman yang konek wallet sendiri
- Harga live di app: 1 TON = ~192 PUNK

## Min WD & syarat (jujur)

- **Min WD: 500 PUNK (~2,6 TON)**, ke wallet TON
- Verifikasi 0,5 TON itu **opsional** (required=false) — jangan dibayar
- **Payout BELUM TERBUKTI (1 Des 2026)**: saldo probe masih 0, WD pertama baru bisa diajukan ~21 hari lagi (klaim rutin tiap 4 jam). Belum ada bukti WD landing on-chain. Jangan harap uang cepat.
- **Laju**: 4 PUNK per sesi 4 jam = maksimal 24 PUNK/hari per akun.

## Peringatan penting

- **SATU WALLET UNTUK SATU TEMAN**: aturan server (r3) — satu alamat wallet hanya dihitung untuk satu teman referral. Kalau temanmu pakai wallet yang sama dengan orang lain, bonusnya tidak dihitung.
- Bot ini menyatakan diri "independent service, not affiliated with the Punk project".
- Shop di app jual item 1–1000 TON — **JANGAN dibeli**, mining gratis saja.
- Skrip ini TIDAK PERNAH deposit/top-up. JANGAN kirim dana ke siapa pun.
- File sesi (punkminer_umum.session) JANGAN dibagikan ke siapa pun.

## Cara pakai skrip

1. `pip install telethon requests`
2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
3. Isi bagian KONFIG di `punkminer_umum.py` (API_ID, API_HASH, REF_CODE kode referral pengundang — boleh kosong, TON_WALLET alamat TON kamu untuk WD)
4. Jalankan: `python3 punkminer_umum.py`
   - Login pakai nomor HP Telegram kamu + kode yang dikirim Telegram
   - Skrip /start bot, daftar di Mini App, konek wallet TON, mulai mining, lalu tampilkan saldo + link referral kamu
5. Ulangi tiap 4 jam untuk klaim mining (4 PUNK) + mulai sesi baru.
