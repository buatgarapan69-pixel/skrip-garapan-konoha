# NOTX MINER — Mining NOTCOIN (Gratis)

Bot Telegram mining NOT: nonton iklan + tugas + referral. Gratis, tanpa deposit.

- Bot: https://t.me/NOTX_MINER_BOT
- Earn: **iklan Server 2 +2 NOT** (auto-klaim 30 detik, cooldown ~5 menit,
  max 10/hari), **tugas +2 NOT** (1 tugas +3 NOT, total 17 NOT),
  **Daily Bonus +0,05 NOT/24 jam**, **mining 0,05 NOT/jam per GH**
  (sesi 6 jam), **referral +1 GH/teman**.
- **Min WD live: 70 NOT** (max 500 NOT, fee 2 NOT) ke wallet TON.
  Angka 70 ini dari menu Help bot — klaim channel (70 NOT) KEBETULAN
  sama, tapi yang dipakai patokan adalah menu bot.
- Mining + Withdrawal **terkunci sampai nonton 30 iklan**.
- **Payout BELUM terbukti cair.** WD direview manual oleh admin bot.

## Cara daftar

1. Buka https://t.me/NOTX_MINER_BOT (pakai link referral temanmu kalau ada:
   `https://t.me/NOTX_MINER_BOT?start=<user-id-teman>`).
2. Join 2 channel (NOTX WITHDRAW + NOTX AIRDROP), klik **I have joined - Verify**.
3. Klaim **Daily Bonus**, selesaikan **8 tugas** (join channel + Verify & claim).
4. Nonton **30 iklan Server 2** (menu Watch Ad) buat buka Mining + Withdrawal.
   Server 1 (+0,2 NOT) butuh buka link di browser Telegram HP — tidak bisa
   lewat skrip/VPS, jadi skrip ini hanya pakai Server 2.

## Cara pakai skrip (1 perintah)

```bash
python3 notxminer_umum.py
```

Lalu pilih menu di dalam: `[1]` Daftar + join channel, `[2]` Klaim Daily Bonus,
`[3]` Selesaikan semua tugas, `[4]` Nonton iklan Server 2, `[5]` Start mining,
`[6]` Cek saldo + stats, `[7]` Info Withdraw, `[0]` Keluar.

**Butuh:** `pip install telethon`, lalu buat `apicred.json` di folder yang
sama dengan `api_id`/`api_hash` kamu dari https://my.telegram.org:

```json
{"api_id": 12345678, "api_hash": "abc123..."}
```

Saat pertama jalan, masukkan nomor HP + kode login Telegram. Sesi login
tersimpan di `notxminer.session` — **JANGAN dibagikan ke siapa pun**.

## Hitungan kasar

- Hari pertama: bonus 0,05 + tugas 17 + iklan 10 × 2 = **~37 NOT**.
- Setelah 30 iklan (3 hari): mining 1 GH = 1,2 NOT/hari; tiap teman +1 GH.
- 70 NOT tercapai sekitar hari ke-3–4 (solo) — lebih cepat kalau banyak referral.
- Jangan kirim withdraw dari skrip: isi alamat wallet TON kamu sendiri di
  bot kalau saldo sudah ≥ 70 NOT (WD direview manual).
