# Trac Network — Testnet Faucet Guide

Skrip panduan klaim faucet Trac Network testnet (TAP Protocol, Bitcoin DeFi).
Gratis, tanpa deposit, tanpa referral.

## Cara pakai (Termux / Linux, Python 3 stdlib saja)

```bash
python3 trac_claim_guide.py
```

Pilih menu di dalam skrip:

- **[01] Buat wallet testtrac baru + panduan klaim** — generate keypair segar
  (acak, milikmu sendiri), simpan ke `trac_wallet.json` (mode 600),
  lalu ikuti langkah klaim faucet.
- **[02] Lihat wallet tersimpan** — tampilkan alamat testtrac dari file lokal.
- **[03] Panduan klaim faucet saja.**

## Cara klaim faucet (5 TNK / 24 jam)

1. Buka TAP Wallet di browser: https://www.tracsystems.io/tap-wallet
2. Buat / import wallet pakai key dari menu [01].
3. Buka faucet: https://faucet.trac.network
4. Tempel alamat testtrac, selesaikan captcha (1 klik).
5. TNK tiba beberapa menit. Klaim lagi tiap 24 jam.
6. Hold TNK sampai Trac Network Upgrade Challenge live.

## Catatan

- Alamat testtrac = bech32m (BIP-350), HRP `testtrac`, witness v1,
  payload 32-byte x-only pubkey (Taproot-style). Skrip menjalankan
  self-test vektor BIP-350 saat start; gagal = skrip berhenti.
- Ini **TESTNET**. Token TNK testnet belum ada nilai, reward challenge
  belum diumumkan, payout **BELUM TERBUKTI**. Jangan kirim dana asli /
  mainnet ke alamat testtrac. Jangan bagikan private key ke siapa pun.
- Faucet terpantau hidup 29 Nov 2026 (saldo ~10 jt TNK).

## File

- `trac_claim_guide.py` — skrip panduan (satu perintah, menu di dalam)
- `README.md` — file ini
