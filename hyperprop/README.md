# HYPERPROP ($HPR) — Mining HPR Gratis di TON (Token Sudah Listing)

Bot: **@HyperPropBot** (Mini App di hyperprop-app-production-605fecfb.up.railway.app)

## Cara daftar (gratis)

1. Buka bot: https://t.me/HyperPropBot
2. Tap **🚀 Launch HyperProp Terminal**
3. Mining langsung jalan otomatis 24 jam (siklus 24 jam, Lv.1 Starter = 280 HPR/hari)
4. Join channel @Hyper_Prop + klaim misi (100 HPR + boost 1,15x 12 jam)
5. Check-in harian (20 HPR hari 1, naik sampai 300 di hari 30)

## Cara earn

- **Mining: 280 HPR/hari** (Lv.1 Starter, siklus 24 jam otomatis)
- **Check-in: 20–300 HPR/hari** (streak 30 hari)
- **Misi**: join channel 100 HPR, invite 3 teman qualified 150 HPR, invite 5 teman 250 HPR
- **Referral**: komisi **5%** dari klaim mining teman — tapi cuma dari teman **qualified** (wallet terverifikasi)
- **Tier naik**: Lv.2 Funded 380 HPR/hari (5 teman qualified + hold 100 HPR) sampai Lv.8 Apex Prime 1.800 HPR/hari (hold 5.200 HPR)

## Min WD & syarat (jujur)

- **Min WD: 6.000 HPR (~$92 nominal)** — angka live dari API, bukan dari postingan sumber
- **Klaim mining BUTUH verifikasi wallet 0,05 TON** (kirim ke treasury proyek). Tanpa ini, HPR hasil mining cuma numpuk di "unclaimed" dan tidak bisa diklaim. **JANGAN bayar sebelum ada bukti payout.**
- **WD butuh hold 1.500 HPR on-chain (~$23)** di wallet yang terverifikasi + **fee WD 0,1 TON**. Hold ini harus dibeli di STON.fi (tidak bisa dari saldo app).
- **~21 hari grind Lv.1** untuk mencapai min WD 6.000 HPR (lebih cepat kalau check-in + misi rajin).
- **Payout BELUM TERBUKTI** (belum ada WD yang landing saat skrip ini ditulis, 30 Nov 2026).
- Token HPR sudah listing (~$0,015, FDV ~$1,5 juta, **likuiditas cuma ~$2.444, holder 29**) — harga bisa jatuh saat jual, jangan hitung $92 mentah-mentah.

## Skrip otomatis (1 akun)

`hyperprop_umum.py` — login Mini App + check-in + klaim misi join channel + coba klaim mining, sekali jalan.

```bash
pip install telethon requests
python3 hyperprop_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu

**Peringatan:** jangan pakai banyak akun dari 1 IP — pakai 1 akun = 1 IP, atau proxy residensial beda per akun. Skrip ini untuk 1 akun saja. Skrip ini TIDAK menghubungkan wallet, TIDAK membaca private key, dan TIDAK mengirim dana apa pun.

## Status

- Probe 30 Nov 2026: bot hidup, Mini App + API jalan. Naruto: 120 HPR (check-in 20 + misi join channel 100).
- Fleet 27/30 daftar pakai ref Naruto (3 sesi mati: Might, Orochimaru, Shikamaru), total fleet 3.240 HPR, referral Naruto 27 pending, 0 qualified.
- Konoha: https://t.me/c/3719779597/2451
- Dipantau: runner harian 15:30 WIB (check-in + misi gratis); keputusan verifikasi 0,05 TON + hold 1.500 HPR menunggu bukti payout / keputusan user.
