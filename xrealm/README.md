# MINER XREALM — Mining GRAM Gratis, Klaim Tiap Jam

Bot: **@MinerXRealmBot** — Mini App di `minerxrealm.zekobusiness0.workers.dev` (Cloudflare Worker).

## Cara daftar (gratis)

1. Buka bot: https://t.me/MinerXRealmBot/app?startapp=ref_123456789 (ganti `123456789` dengan Telegram user ID kamu untuk link referral sendiri)
2. Start mining (siklus 1 jam, maks 5 siklus/hari).
3. Klaim game harian: streak, spin, chest, dice, plinko, gift pick, check-in.

## Cara earn

- **Mining: klaim tiap 1 jam** (5 siklus/hari). Start mining gratis, tanpa iklan.
- **Game harian: 25–50 koin + hadiah GRAM** (dice/plinko bisa kasih GRAM langsung). Semua bisa diklaim via API tanpa nonton iklan.
- **Referral: 20 koin per referral** + milestone (10 ref = 3.000 koin, 25 ref = 10.000 koin, dst).
- **Tugas subscribe channel: 5 koin/tugas** (33 tugas).

## Min WD & syarat (jujur)

- **Min WD: 0,1 GRAM (fee 5%).** Rate: 1.000 koin = 0,01 GRAM.
- **WD BUTUH 1 referral AKTIF + 20 iklan ditonton/hari.** Referral aktif = referral yang nonton 10 iklan + join channel. **Iklan TIDAK bisa ditonton via API** (butuh SDK Adsgram/GigaPub beneran) — jadi WD masih TERKENDALA sampai iklan ditonton manual dari HP.
- Milestone referral juga butuh referral AKTIF.
- **Payout BELUM TERBUKTI** (per 30 Nov 2026): bukti payout yang beredar cuma screenshot, belum ada WD landing on-chain. Jangan deposit (min deposit 2 GRAM tidak dibutuhkan untuk mining gratis).

## Skrip otomatis

`xrealm_umum.py` — 1 akun (menu + mode `--auto` buat cron):

```bash
pip install telethon
python3 xrealm_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu
- `REF_UID` = Telegram user ID kamu (angka) — untuk link referral

Skrip: login Mini App → klaim mining (atau start siklus baru) → klaim semua game harian → tampilkan saldo. **Tidak ada pembayaran, top-up, deposit, atau withdraw otomatis di skrip ini.** Jalankan 5x sehari (tiap ~2–4 jam) supaya siklus mining tidak menganggur.
