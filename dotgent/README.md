# DOTGENT ($DGTG) — Free Mint BSC [ARSIP — WINDOW SUDAH TUTUP]

> ⚠️ **WINDOW KLAIM SUDAH TUTUP 29 Nov 2026 03:00 WIB. Jatah free 1.000 unit SUDAH HABIS (freeSold = 1.000/1.000, terverifikasi on-chain 30 Nov 2026). Skrip di repo ini hanya untuk pantau/arsip — TIDAK BISA klaim lagi. Jangan kirim dana ke siapa pun yang mengaku masih bisa klaimkan.**

## Fakta (terverifikasi on-chain)

- **Kontrak BSC:** `0xA85C24B8f5938aCebE88f8353E071f432EbA0620`
- **Token:** Dotgent (DGTG), 18 desimal, totalSupply **6.000.000.000 DGTG** (= 6.000 unit × 1.000.000 DGTG)
- **Free mint:** 1.000 unit gratis (1 wallet = 1 unit = 1.000.000 DGTG), 5.000 unit sisanya 0,0016 BNB — **jangan beli yang berbayar**.
- **Window:** 26–29 Nov 2026 03:00 WIB — **sudah lewat**.
- **Status 30 Nov 2026 (blok BSC 136.484.808):** `freeSold = 1000` — jatah gratis **habis**. Fungsi `freeLeft` / `freeEnd` / `freeStart` / `mintActive` **tidak ada** di kontrak (panggilannya revert), jadi `freeSold` adalah satu-satunya angka resmi jatah free.
- **3 wallet terbukti klaim saat window buka** (26 Nov 2026), masing-masing 1.000.000 DGTG, gas ~0,000004 BNB/klaim:
  - `1d115ed34f4fc832f5a6f731a0fc91e24fe74b419ebdb8a41c662c04876cfccd` (blok 135752022)
  - `fe5ecefe060103ba6ae0a49320116d69feb9e56d91bfa823eb5e625935bf9488` (blok 135752028)
  - `b2c130ca3009dae64de534410de310303ba47c03dd7b5df8fe9cedffdedebb8e` (blok 135752035)
  - Saldo ketiganya **masih 1.000.000 DGTG** saat dicek 30 Nov 2026.
- **Token BELUM listing di exchange mana pun, nilai/harga BELUM terbukti.**

## Cara klaim dulu (ARSIP — sudah tidak bisa)

Dulu, saat window masih buka, caranya: buka https://dotgent.xyz → connect wallet jaringan BSC → klik klaim free → konfirmasi transaksi (gas ~0,000004 BNB). Fungsi `claimFree()` bersih — cuma mint, tanpa approval/transfer dana. **Jangan ikuti langkah ini lagi — window sudah tutup dan jatah sudah habis.**

## Skrip pantau — `dotgent.py` (read-only)

```bash
pip install web3
python3 dotgent.py
```

Menu di dalam skrip:
1. Cek status free mint (`freeSold` / `totalSupply`)
2. Cek saldo DGTG + status klaim sebuah wallet
3. Cek apakah sebuah wallet sudah klaim free

Skrip **hanya membaca** kontrak via RPC BSC publik (`https://bsc-dataseed.binance.org/`, bisa diganti via env `DOTGENT_RPC`). Skrip **TIDAK** mengirim transaksi dan **TIDAK** meminta private key / seed phrase — yang diminta hanya alamat wallet (`0x...`) untuk dicek saldonya. Jangan pernah mengetik private key ke skrip mana pun.

## Status

- 26 Nov 2026: 3 klaim free terverifikasi on-chain, freeSold 177/1.000 saat itu.
- 30 Nov 2026: freeSold 1.000/1.000 — jatah habis, window tutup. Token belum listing, nilai belum terbukti. Yang dipantau: listing / harga DGTG kalau nanti ada.
