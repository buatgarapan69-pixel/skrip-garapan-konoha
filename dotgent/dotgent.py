#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DOTGENT ($DGTG) — skrip pantau / arsip (READ-ONLY).
=====================================================================
WINDOW SUDAH TUTUP 29 Nov 2026 — skrip ini arsip/pantau saja.
JANGAN berharap bisa klaim lagi: jatah free 1.000 unit SUDAH HABIS
(freeSold = 1.000, terverifikasi on-chain 30 Nov 2026, blok 136.484.808)
dan window klaim 26-29 Nov 2026 03:00 WIB sudah lewat.
Skrip ini TIDAK mengirim transaksi apa pun dan TIDAK meminta private key.
=====================================================================

CARA PAKAI (1 perintah, menu di dalam skrip):
  1. pip install web3
  2. python3 dotgent.py  ->  pilih menu di dalam skrip
  3. Masukkan alamat wallet BSC kamu (0x...) saat diminta — alamat saja,
     BUKAN private key / seed phrase. Jangan pernah mengetik private key
     ke skrip mana pun.

YANG DILAKUKAN SKRIP (read-only, via RPC BSC publik):
  - Baca status kontrak: nama, simbol, desimal, totalSupply, freeSold
    (jumlah unit gratis yang sudah diklaim dari 1.000).
  - Cek saldo DGTG sebuah wallet (balanceOf).
  - Cek apakah sebuah wallet sudah pernah klaim free (freeClaimed).

FAKTA (terverifikasi on-chain):
  - Kontrak BSC: 0xA85C24B8f5938aCebE88f8353E071f432EbA0620
  - Token: Dotgent (DGTG), 18 desimal, totalSupply 6.000.000.000 DGTG
    (= 6.000 unit x 1.000.000 DGTG).
  - Free mint: 1.000 unit gratis (1 wallet = 1 unit = 1.000.000 DGTG),
    5.000 unit sisanya 0,0016 BNB — jangan beli yang berbayar.
  - 3 wallet terbukti klaim saat window buka (26 Nov 2026), masing-masing
    1.000.000 DGTG, gas ~0,000004 BNB/klaim, tx:
      1d115ed34f4fc832f5a6f731a0fc91e24fe74b419ebdb8a41c662c04876cfccd
      fe5ecefe060103ba6ae0a49320116d69feb9e56d91bfa823eb5e625935bf9488
      b2c130ca3009dae64de534410de310303ba47c03dd7b5df8fe9cedffdedebb8e
    Saldo ketiganya MASIH 1.000.000 DGTG saat dicek 30 Nov 2026.
  - Token BELUM listing di exchange mana pun, nilai/harga BELUM terbukti.
  - Fungsi freeLeft / freeEnd / freeStart / mintActive TIDAK ADA di kontrak
    (panggilan ke fungsi-fungsi itu revert saat dicek 30 Nov 2026) —
    jadi satu-satunya angka resmi jatah free adalah freeSold (= 1.000 = habis).

RPC default: https://bsc-dataseed.binance.org/ (publik, tanpa API key).
Bisa diganti via env DOTGENT_RPC.
"""
import os
import sys

# ============================== KONFIG ==============================
CONTRACT = "0xA85C24B8f5938aCebE88f8353E071f432EbA0620"
RPC_URL = os.environ.get("DOTGENT_RPC", "https://bsc-dataseed.binance.org/")
FREE_TOTAL = 1000          # total unit gratis (1 unit = 1.000.000 DGTG)
FREE_PER_WALLET = 1000000  # DGTG per wallet
# ====================================================================

ABI = [
    {"constant": True, "inputs": [], "name": "name",
     "outputs": [{"name": "", "type": "string"}], "type": "function"},
    {"constant": True, "inputs": [], "name": "symbol",
     "outputs": [{"name": "", "type": "string"}], "type": "function"},
    {"constant": True, "inputs": [], "name": "decimals",
     "outputs": [{"name": "", "type": "uint8"}], "type": "function"},
    {"constant": True, "inputs": [], "name": "totalSupply",
     "outputs": [{"name": "", "type": "uint256"}], "type": "function"},
    {"constant": True, "inputs": [], "name": "freeSold",
     "outputs": [{"name": "", "type": "uint256"}], "type": "function"},
    {"constant": True, "inputs": [{"name": "a", "type": "address"}],
     "name": "balanceOf", "outputs": [{"name": "", "type": "uint256"}],
     "type": "function"},
    {"constant": True, "inputs": [{"name": "a", "type": "address"}],
     "name": "freeClaimed", "outputs": [{"name": "", "type": "bool"}],
     "type": "function"},
]


def connect():
    try:
        from web3 import Web3
    except ImportError:
        print("web3 belum terinstall. Jalankan: pip install web3")
        sys.exit(1)
    w3 = Web3(Web3.HTTPProvider(RPC_URL, request_kwargs={"timeout": 30}))
    if not w3.is_connected():
        print("Gagal terhubung ke RPC BSC:", RPC_URL)
        sys.exit(1)
    print("Terhubung ke BSC, blok:", w3.eth.block_number)
    contract = w3.eth.contract(address=Web3.to_checksum_address(CONTRACT), abi=ABI)
    return w3, contract


def ask_wallet(w3):
    from web3 import Web3
    addr = input("Alamat wallet BSC (0x...) > ").strip()
    if not Web3.is_address(addr):
        print("Alamat tidak valid.")
        return None
    return Web3.to_checksum_address(addr)


def show_status(w3, c):
    print()
    print("--- STATUS KONTRAK DOTGENT ---")
    try:
        print("Nama        :", c.functions.name().call())
        print("Simbol      :", c.functions.symbol().call())
        dec = c.functions.decimals().call()
        print("Desimal     :", dec)
        total = c.functions.totalSupply().call()
        print("TotalSupply :", total / (10 ** dec), "DGTG")
    except Exception as e:
        print("Gagal baca info token:", repr(e)[:200])
        return
    try:
        sold = c.functions.freeSold().call()
        print("Free terjual :", sold, "/", FREE_TOTAL,
              "(%s)" % ("HABIS — window tutup" if sold >= FREE_TOTAL else "masih ada sisa"))
    except Exception as e:
        print("freeSold tidak bisa dibaca:", repr(e)[:200])
    print("Kontrak     :", CONTRACT)
    print("WINDOW KLAIM SUDAH TUTUP 29 Nov 2026 — ini hanya pantauan.")


def show_balance(w3, c):
    addr = ask_wallet(w3)
    if not addr:
        return
    try:
        dec = c.functions.decimals().call()
        bal = c.functions.balanceOf(addr).call()
        print("Saldo", addr, ":", bal / (10 ** dec), "DGTG")
        claimed = c.functions.freeClaimed(addr).call()
        print("Sudah klaim free:", "YA" if claimed else "TIDAK")
    except Exception as e:
        print("Gagal baca saldo:", repr(e)[:200])


def show_claimed(w3, c):
    addr = ask_wallet(w3)
    if not addr:
        return
    try:
        claimed = c.functions.freeClaimed(addr).call()
        print(addr, "sudah klaim free:" , "YA" if claimed else "TIDAK")
        if claimed:
            dec = c.functions.decimals().call()
            bal = c.functions.balanceOf(addr).call()
            print("Saldo saat ini:", bal / (10 ** dec), "DGTG")
    except Exception as e:
        print("Gagal baca status klaim:", repr(e)[:200])


def menu():
    print()
    print("===== DOTGENT ($DGTG) — PANTAU / ARSIP (read-only) =====")
    print("WINDOW SUDAH TUTUP 29 Nov 2026 — tidak bisa klaim lagi.")
    print("[1] Cek status free mint (freeSold / totalSupply)")
    print("[2] Cek saldo DGTG + status klaim sebuah wallet")
    print("[3] Cek apakah sebuah wallet sudah klaim free")
    print("[0] Keluar")
    return input("Pilih menu > ").strip()


def main():
    w3, c = connect()
    while True:
        pilih = menu()
        if pilih == "0":
            print("Selesai.")
            return
        if pilih == "1":
            show_status(w3, c)
        elif pilih == "2":
            show_balance(w3, c)
        elif pilih == "3":
            show_claimed(w3, c)
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
