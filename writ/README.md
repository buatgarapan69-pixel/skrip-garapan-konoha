# WRIT FI — Testnet Opsi BTC (GIWA Sepolia)

Testnet trading opsi BTC di GIWA L2: https://writ.fi — gratis, tanpa deposit.

## Angka terverifikasi (probe 3 Des 2026)

- Daftar gratis (SIWE sign-in), dapat **100 WP**, rank 845/845 saat probe
- Klaim test USDC/BTC dari faucet kontrak + tulis opsi pertama
- Quest sosial/kuis via API (follow/repost/like X, baca opsi) — sebagian butuh connect X dari browser
- Gas: butuh ETH GIWA Sepolia dari faucet https://faucet.giwa.io (captcha browser) — **tanpa gas, transaksi on-chain tidak bisa jalan**
- **Payout BELUM TERBUKTI** (testnet, token belum diumumkan)

## Cara pakai

1. `pip install requests web3 eth-account`
2. Buat wallet TESTNET baru (JANGAN wallet berisi dana nyata)
3. Isi `WALLET` di `writ_probe_sanitized.py` dengan alamat wallet testnet itu
4. `export WRIT_PRIVATE_KEY="0x..."` (private key wallet testnet itu saja)
5. Klaim gas ETH GIWA Sepolia di https://faucet.giwa.io (captcha browser)
6. Connect X di https://writ.fi (dari browser) untuk quest sosial
7. `python3 writ_probe_sanitized.py`

Skrip ini 1 akun saja. JANGAN PERNAH pakai private key wallet berisi dana nyata di skrip apa pun.
