# MULLE — Early Access Waitlist (mulle.io)

Kumpulin poin gratis di waitlist early access Mulle. Daftar pakai wallet
EVM kosong (tanpa dana), sign-in SIWE tanpa gas, tanpa deposit, tanpa email.

- Join waitlist: 10 poin (sekali)
- Quiz harian: 3 poin/hari (3 soal, reset 00:00 UTC)
- Discover: 10 poin (butuh guided tour di halaman products — belum otomatis)
- Follow @MulleProtocol: 20 poin, Repost: 30 poin (butuh akun X)
- Referral: pengundang dapat 50 poin per referral yang qualified
  (referral connect X + verifikasi follow), maks 5 referral = 250 poin

> **Jujur:** situsnya sendiri bilang _"Points do not promise a token
> allocation or a cash value."_ Payout **BELUM TERBUKTI**. Ini garapan
> waitlist/poin, bukan instan.

## Cara pakai

```bash
pip install requests eth_account telethon
python3 mulle_umum.py
```

1. Isi `NARUTO_WALLET` dan `NARUTO_INVITE` di atas skrip dengan wallet +
   kode referral kamu sendiri (daftar dulu sekali di
   https://mulle.io/en/points — ambil kode referral dari halaman Points).
   Wallet harus wallet kosong yang baru di-generate, JANGAN wallet berisi dana.
2. Private key tiap akun disimpan di `mulle_wallets_PRIVATE.json`
   (permission 600) — JANGAN dibagikan ke siapa pun.
3. Menu: `[1]` Status `[2]` Quiz harian `[3]` Post Konoha + reaksi +
   komen `[4]` Laporan Markas `[5]` Fleet signup.
4. Cron quiz harian (setelah reset 00:00 UTC = 07:00 WIB):
   `30 7 * * * /path/venv/bin/python /path/mulle_umum.py --auto`

## Catatan

- Proxy: skrip jalan direct. Kalau punya proxy, tambahkan sendiri per akun.
- Akun yang dipakai buat posting Telegram (menu 3–4) butuh sesi Telethon
  + `apicred`/`tgsession` dari setup masing-masing — bagian itu khusus
  setup Admin Konoha, lewati kalau tidak ada.
- Jangan pernah hubungkan wallet berisi dana, jangan deposit/testnet
  deposit (100 poin) kalau tidak rela kehilangan dana.
