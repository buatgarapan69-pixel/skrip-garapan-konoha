# TREASURE HUNT — Mining USDT Gratis Tiap 2 Jam (Min WD 1.000 Koin ~$0,03)

Bot: **@treasure_hunt12_bot** (Mini App di treasuremine.fun)

## Cara daftar (gratis)

1. Buka bot: https://t.me/treasure_hunt12_bot
2. Tap **🤝 Play Treasure Hunt** (Mini App "Play")
3. Bonus daftar **50 koin** langsung masuk
4. Klaim mining + check-in harian + kerjakan misi

## Cara earn

- **Mining: 80 koin / 2 jam** (Lv.1 Starter, klaim manual tiap 2 jam)
- **Check-in: 5 koin / hari**
- **Misi: 10 koin/misi** (sebagian bisa klaim langsung; 2 misi butuh join channel @AMMM4444 dan @item_zone dulu)
- **Iklan: 15 koin/iklan** (limit 15 iklan/hari, butuh nonton iklan beneran via Adsgram/Gigapub)
- **Referral: 100 koin/rekrut baru** — tapi rekrut dihitung AKTIF cuma kalau sudah nonton 30 iklan
- **Spin**: butuh tiket (dari iklan / referral), hadiah 10–30 koin per putaran

## Min WD & syarat (jujur)

- **Min WD: 1.000 koin (~$0,03 USDT via TON)** — angka live dari API, bukan dari postingan sumber (rate 0,00003 USDT/koin)
- **WD butuh alamat wallet TON** (USDT di jaringan TON). Alamat wallet **TERKUNCI PERMANEN** saat WD pertama — pastikan alamatnya benar sebelum WD.
- Ada **verifikasi identitas kode 4 digit** via bot (dikirim ke chat bot).
- **~2 hari grind Lv.1** untuk mencapai min WD 1.000 koin (bonus daftar 50 + mining 80/2 jam + check-in + misi).
- **Payout BELUM TERBUKTI** (belum ada WD yang landing saat skrip ini ditulis, 30 Nov 2026).

## Skrip otomatis (1 akun)

`treasurehunt_umum.py` — login Mini App + check-in + klaim mining + klaim misi gratis, sekali jalan.

```bash
pip install telethon
python3 treasurehunt_umum.py
```

Isi dulu di dalam skrip:
- `API_ID` & `API_HASH` dari https://my.telegram.org (akun Telegram kamu sendiri)
- `SESSION_NAME` = nama file session Telethon kamu

**Peringatan:** jangan pakai banyak akun dari 1 IP — pakai 1 akun = 1 IP, atau proxy residensial beda per akun. Skrip ini untuk 1 akun saja. Skrip ini TIDAK menghubungkan wallet, TIDAK membaca private key, dan TIDAK mengirim dana apa pun.

## Status

- Probe 30 Nov 2026: bot hidup, Mini App + API jalan. Naruto: 95 koin (check-in 5 + mining 80 + 1 misi 10).
- Fleet 27/27 daftar pakai ref Naruto, saldo fleet total 7.015 koin, referral Naruto 27 rekrut (+2.700 koin), aktif 0, 0 pelanggaran device, 0 penalti.
- Konoha: https://t.me/c/3719779597/2459
- Dipantau: runner harian tiap 2 jam (cron 25 */2 * * *, check-in + klaim mining + misi gratis); keputusan bind wallet TON + WD menunggu bukti payout / keputusan user.
