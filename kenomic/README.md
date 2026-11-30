# KENOMIC AI — Daftar Gratis, Desain Token, Kumpulin Poin

> **Poin TBA, payout BELUM TERBUKTI. Bukan instan. Jangan pernah kirim dana / top-up ke situs ini.**

Kenomic AI (https://app.kenomic.ai) — platform desain token pakai AI (Keni).
Daftar gratis pakai wallet EVM (SIWE login, tanpa deposit), kerjakan quest, kumpulin poin
untuk airdrop di masa depan (belum ada tanggal / nilai).

## Quest (poin)

| Quest | Poin | Syarat |
|---|---|---|
| `wallet_connected` | 50 | Daftar + hubungkan wallet (sekali) |
| `activation` | 100 | Simpan desain token pertama (sekali) |
| `referee_bonus` | 50 | Gabung pakai kode referral + desain pertama (sekali) |
| `referral_activation` | 150 | Per teman yang aktif (desain pertama) |
| `keni_session` | 10 | Per 5 pesan chat ke Keni, maks 3x/hari |
| `generic_share` | 25 | Buka link share, maks 3x/hari |
| `community_x_follow` | 25 | Follow X (sekali) |
| `community_discord` | 25 | Gabung Discord (sekali, manual) |
| `community_telegram` | 25 | Gabung Telegram (sekali, manual) |
| `launch_testnet` | 350 | Per token yang di-launch di testnet |
| `launch_testnet_presale` | 500 | Per token presale di testnet |
| `token_card_share` | 300 | Per token per platform (X/Farcaster) |

Quest harian: `keni_session` (10 poin x 3, butuh 15 chat ke Keni/hari/akun —
lambat, tidak worth it untuk fleet) + `generic_share` (25 poin x 3, link harus
dibuka orang lain — buka sendiri / sesama fleet TIDAK terhitung). Jadi untuk
saat ini TIDAK ada runner harian yang dipasang.

## Cara pakai

```bash
pip install requests eth-account
python3 kenomic.py
```

Menu di dalam skrip (1 perintah):

1. **Probe** — buat wallet baru + daftar + cek poin
2. **Daftar pakai kode referral** — isi kode referral teman
3. **Aktivasi** — desain token pertama (nama + ticker max 5 huruf), Keni yang isi
   detailnya (max supply 1M, harga 0.01, bonding, tanpa buyback/burn/staking)
4. **Cek poin semua akun**

Isi `REF_CODE` di dalam `kenomic.py` kalau mau semua akun otomatis pakai referral kamu.

## Catatan

- 1 akun = 1 wallet. Wallet dibuat fresh per akun, tersimpan di `wallets.json`
  (chmod 600). **JANGAN BAGIKAN file itu — isinya private key.**
- Alokasi platform: 1% bonding curve liquidity / 49,4% Team / 49,4% Treasury
  (+ 0,2% protocol fee). Baris liquidity 1% itu paten dari platform.
- Ticker maksimal 5 karakter.
- Server membatasi login beruntun (~10 login lalu kena rate limit sesaat) —
  skrip sudah ada retry + jeda; kalau login gagal, tunggu beberapa menit.
- Desain token di langkah "basics" bisa nyangkut di field "Launch price"
  (hanya bisa diisi lewat chat Keni) — itu kosmetik, quest activation
  tetap masuk (100 poin) walau wizard belum 100% selesai.

## Hasil tim Konoha (30 Nov 2026)

- Naruto: 4.210 poin (rank #3), token KonohaCoin/KONO, referral 27/27 aktif
- Fleet 27/27 terdaftar pakai referral Naruto, aktivasi 200 poin/akun
  (50 wallet + 100 activation + 50 referee_bonus)
- **Payout BELUM TERBUKTI — ini lottery, bukan duit cepat.**

Donasi (kalau skrip ini bermanfaat): lihat README repo utama.
