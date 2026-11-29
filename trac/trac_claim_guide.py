#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRAC NETWORK — Panduan klaim faucet testnet (untuk orang lain).
SATU perintah: python3 trac_claim_guide.py, lalu pilih menu di dalam.

Yang dilakukan skrip ini:
  [01] Buat wallet testtrac BARU (keypair segar, acak, milikmu sendiri)
       + tampilkan langkah klaim faucet 5 TNK via browser (captcha manual).
  [02] Lihat wallet testtrac yang sudah tersimpan di file lokal.
  [03] Panduan klaim faucet (tanpa buat wallet baru).

TANPA private key siapa pun, TANPA referral, TANPA sesi Telegram/fleet.
Alamat testtrac = bech32m, HRP "testtrac", witness v1, payload 32-byte
x-only pubkey (Taproot-style, BIP-350). Kode bech32m di sini murni
stdlib + self-test vektor BIP-350 saat start (gagal = skrip berhenti).

CARA PAKAI (Termux / Linux):
  python3 trac_claim_guide.py
  -> pilih [01], simpan file trac_wallet.json baik-baik.
  -> buka https://www.tracsystems.io/tap-wallet di browser,
     import / buat wallet dengan key yang sama (atau pakai alamat
     testtrac dari skrip ini), lalu klaim di https://faucet.trac.network
     (5 TNK / 24 jam, captcha 1 klik, tunggu beberapa menit).
  -> Hold TNK sampai Trac Network Upgrade Challenge live.

PERINGATAN: ini TESTNET. Token TNK testnet belum ada nilai, reward
challenge belum diumumkan, payout BELUM TERBUKTI. Jangan kirim dana
asli / mainnet ke alamat testtrac. JANGAN bagikan private key ke siapa pun.
"""
import json
import os
import secrets
import shutil
import sys
import time
from pathlib import Path

# ============================== WARNA (Markas Cyber Edition) ==============
R = "\033[91m"
RED = "\033[38;5;196m"
DRED = "\033[38;5;124m"
W = "\033[97m"
G = "\033[92m"
Y = "\033[93m"
C = "\033[96m"
M = "\033[95m"
GRAY = "\033[90m"
BOLD = "\033[1m"
RESET = "\033[0m"

WIDTH = min(shutil.get_terminal_size((80, 24)).columns, 85)
WALLET_FILE = Path("trac_wallet.json")

FAUCET_URL = "https://faucet.trac.network"
TAP_WALLET_URL = "https://www.tracsystems.io/tap-wallet"


def clear():
    os.system("clear")


def line(char="━", color=RED):
    print(color + char * WIDTH + RESET)


def center(text, color=R):
    print(color + text.center(WIDTH) + RESET)


def slow(text, color=W, delay=0.015):
    for ch in text:
        print(color + ch + RESET, end="", flush=True)
        time.sleep(delay)
    print()


def loading(text, duration=1.2):
    print(R + "\n  [*] " + W + text + RESET)
    frames = ["[■□□□□□□□□□]", "[■■□□□□□□□□]", "[■■■□□□□□□□]",
              "[■■■■□□□□□□]", "[■■■■■□□□□□]", "[■■■■■■□□□□]",
              "[■■■■■■■□□□]", "[■■■■■■■■□□]", "[■■■■■■■■■□]",
              "[■■■■■■■■■■]"]
    for frame in frames:
        print("\r  " + RED + frame + RESET, end="", flush=True)
        time.sleep(duration / len(frames))
    print(G + "  DONE ✓" + RESET)


def banner():
    clear()
    art = [
        "████████╗██████╗  █████╗  ██████╗",
        "╚══██╔══╝██╔══██╗██╔══██╗██╔════╝",
        "   ██║   ██████╔╝███████║██║     ",
        "   ██║   ██╔══██╗██╔══██║██║     ",
        "   ██║   ██║  ██║██║  ██║╚██████╗",
        "   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝",
    ]
    print()
    for row in art:
        center(row, RED)
        time.sleep(0.05)
    print()
    center("☠  MARKAS TIM KONOHA  ☠", W)
    center("TRAC NETWORK — TESTNET FAUCET GUIDE", RED)
    center("[ DARK CYBER NETWORK ]", GRAY)
    print()
    line()


# ============================== BECH32M (BIP-350, murni stdlib) ===========
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
_BECH32M_CONST = 0x2bc830a3


def _polymod(vals):
    chk = 1
    gen = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    for v in vals:
        top = chk >> 25
        chk = ((chk & 0x1ffffff) << 5) ^ v
        for i in range(5):
            if (top >> i) & 1:
                chk ^= gen[i]
    return chk


def _hrp_expand(hrp):
    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]


def _convertbits(data, frombits, tobits, pad=True):
    acc, bits, ret = 0, 0, []
    maxv = (1 << tobits) - 1
    for v in data:
        if v < 0 or v >> frombits:
            return None
        acc = (acc << frombits) | v
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if pad:
        if bits:
            ret.append((acc << (tobits - bits)) & maxv)
    elif bits >= frombits or ((acc << (tobits - bits)) & maxv):
        return None
    return ret


def bech32m_encode(hrp, data):
    pm = _polymod(_hrp_expand(hrp) + data + [0] * 6) ^ _BECH32M_CONST
    combined = data + [(pm >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + "1" + "".join(CHARSET[d] for d in combined)


def bech32m_verify(s):
    if s.lower() != s and s.upper() != s:
        return False
    s = s.lower()
    pos = s.rfind("1")
    if pos < 1 or pos + 7 > len(s) or len(s) > 90:
        return False
    hrp, part = s[:pos], s[pos + 1:]
    if any(c not in CHARSET for c in part):
        return False
    data = [CHARSET.find(c) for c in part]
    return _polymod(_hrp_expand(hrp) + data) == _BECH32M_CONST


def self_test_bech32m():
    # Vektor bech32m valid (BIP-350) — terverifikasi live 29 Nov 2026.
    for v in ["A1LQFN3A", "a1lqfn3a",
              "11llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllludsr8"]:
        assert bech32m_verify(v), "self-test bech32m gagal: " + v
    # "A12UEL5L" itu bech32 (BIP-173), BUKAN bech32m — harus ditolak.
    assert not bech32m_verify("A12UEL5L"), "self-test negatif gagal"
    # Round-trip: encode lalu verify.
    assert bech32m_verify(bech32m_encode("testtrac", [1] + [0] * 52))


# ============================== SECP256K1 (murni stdlib) ==================
_P = 2**256 - 2**32 - 977
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
_GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8


def _ec_add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    x1, y1 = p
    x2, y2 = q
    if x1 == x2 and (y1 + y2) % _P == 0:
        return None
    if p == q:
        lam = (3 * x1 * x1) * pow(2 * y1, -1, _P) % _P
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, _P) % _P
    x3 = (lam * lam - x1 - x2) % _P
    return (x3, (lam * (x1 - x3) - y1) % _P)


def _ec_mul(k, point=(_GX, _GY)):
    res = None
    add = point
    while k:
        if k & 1:
            res = _ec_add(res, add)
        add = _ec_add(add, add)
        k >>= 1
    return res


def keypair_to_testtrac_address(secret_bytes):
    """32-byte secret -> (alamat testtrac, x-only pubkey 32 byte).

    BIP-340: kalau y pubkey ganjil, secret dinegasi (N - secret) supaya
    x-only pubkey selalu ber-y genap. Alamat = bech32m, HRP testtrac,
    witness v1, payload x-only pubkey (P2TR-style)."""
    assert len(secret_bytes) == 32
    secret = int.from_bytes(secret_bytes, "big")
    assert 1 <= secret < _N, "secret di luar range"
    x, y = _ec_mul(secret)
    if y % 2 == 1:
        secret = _N - secret
        x, y = _ec_mul(secret)
    xonly = x.to_bytes(32, "big")
    prog5 = _convertbits(xonly, 8, 5)
    addr = bech32m_encode("testtrac", [1] + prog5)
    assert addr.startswith("testtrac1p") and len(addr) == 68
    assert bech32m_verify(addr)
    return addr, xonly, secret


# ============================== MENU =======================================
def buat_wallet_baru():
    banner()
    center("BUAT WALLET TESTTRAC BARU", RED)
    line()
    secret = secrets.token_bytes(32)
    addr, xonly, eff_secret = keypair_to_testtrac_address(secret)
    data = {
        "network": "trac-testnet",
        "address": addr,
        "xonly_pubkey_hex": xonly.hex(),
        "secret_hex": eff_secret.to_bytes(32, "big").hex(),
        "note": "TESTNET ONLY. Jangan kirim dana mainnet ke alamat ini.",
    }
    if WALLET_FILE.exists():
        print(Y + "\n  [!] File trac_wallet.json SUDAH ADA — tidak ditimpa." + RESET)
        print(W + "      Hapus dulu kalau mau buat wallet baru, atau pakai menu [02]." + RESET)
        input("\n  Tekan ENTER untuk kembali...")
        return
    WALLET_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.chmod(WALLET_FILE, 0o600)
    loading("GENERATE KEYPAIR + ALAMAT TESTTRAC")
    print()
    print(f"  {G}Alamat testtrac:{RESET} {W}{addr}{RESET}")
    print(f"  {GRAY}X-only pubkey: {xonly.hex()}{RESET}")
    print(f"  {G}File tersimpan:{RESET} {W}{WALLET_FILE.resolve()}{RESET} (mode 600)")
    print()
    print(R + "  [!] SIMPAN PRIVATE KEY (secret_hex) BAIK-BAIK." + RESET)
    print(R + "      Jangan dibagikan ke siapa pun. Hilang = wallet hilang." + RESET)
    print()
    panduan_klaim()
    input("\n  Tekan ENTER untuk kembali...")


def lihat_wallet():
    banner()
    center("WALLET TESTTRAC TERSIMPAN", RED)
    line()
    if not WALLET_FILE.exists():
        print(Y + "\n  [!] Belum ada wallet. Pilih menu [01] dulu." + RESET)
    else:
        data = json.loads(WALLET_FILE.read_text(encoding="utf-8"))
        print(f"\n  {G}Alamat testtrac:{RESET} {W}{data['address']}{RESET}")
        print(f"  {GRAY}X-only pubkey: {data['xonly_pubkey_hex']}{RESET}")
        print(f"  {GRAY}Secret tersimpan di file (tidak ditampilkan di sini).{RESET}")
        print(f"  {GRAY}File: {WALLET_FILE.resolve()}{RESET}")
    input("\n  Tekan ENTER untuk kembali...")


def panduan_klaim():
    print()
    print(f"  {Y}📌 CARA KLAIM FAUCET (5 TNK / 24 JAM):{RESET}")
    print(f"  {W}1. Buka TAP Wallet di browser:{RESET}")
    print(f"     {C}{TAP_WALLET_URL}{RESET}")
    print(f"  {W}2. Buat / import wallet pakai key dari menu [01].{RESET}")
    print(f"  {W}3. Buka faucet di browser:{RESET}")
    print(f"     {C}{FAUCET_URL}{RESET}")
    print(f"  {W}4. Tempel alamat testtrac, selesaikan captcha (1 klik).{RESET}")
    print(f"  {W}5. TNK tiba beberapa menit. Klaim lagi tiap 24 jam.{RESET}")
    print(f"  {W}6. Hold TNK sampai Trac Network Upgrade Challenge live.{RESET}")
    print()
    print(f"  {GRAY}Status 29 Nov 2026: faucet hidup, saldo ~10 jt TNK.{RESET}")
    print(f"  {GRAY}Reward challenge belum diumumkan, payout BELUM TERBUKTI.{RESET}")


def panduan_saja():
    banner()
    center("PANDUAN KLAIM FAUCET", RED)
    line()
    panduan_klaim()
    input("\n  Tekan ENTER untuk kembali...")


def keluar():
    banner()
    loading("SHUTTING DOWN TERMINAL")
    slow("\n  GOODBYE, MEMBER KONOHA ☠", RED)
    print()
    sys.exit(0)


def main():
    try:
        self_test_bech32m()
    except AssertionError as e:
        print(R + f"\n  [!] SELF-TEST KRIPTO GAGAL: {e}" + RESET)
        print(R + "      Jangan pakai skrip ini sebelum diperbaiki." + RESET)
        sys.exit(1)
    banner()
    loading("INITIALIZING TRAC GUIDE")
    loading("SELF-TEST BECH32M BIP-350")
    slow("\n  [✓] SYSTEM READY — bech32m OK", G)
    time.sleep(0.4)

    while True:
        banner()
        print(f"  {G}SYSTEM: ONLINE{RESET}   {W}NETWORK: TRAC TESTNET{RESET}")
        print(f"  {GRAY}FAUCET: {FAUCET_URL}{RESET}")
        line()
        center("MAIN MENU", RED)
        print()
        menu = [
            ("01", "BUAT WALLET TESTTRAC BARU + PANDUAN KLAIM"),
            ("02", "LIHAT WALLET TERSIMPAN"),
            ("03", "PANDUAN KLAIM FAUCET SAJA"),
            ("04", "KELUAR"),
        ]
        for number, name in menu:
            print(f"  {RED}[{number}]{RESET}  {W}{name}{RESET}")
            time.sleep(0.05)
        print()
        line()
        choice = input(f"\n  {G}➤ PILIH MENU {RED}» {W}").strip()
        if choice in ("1", "01"):
            buat_wallet_baru()
        elif choice in ("2", "02"):
            lihat_wallet()
        elif choice in ("3", "03"):
            panduan_saja()
        elif choice in ("4", "04"):
            keluar()
        else:
            slow("\n  [!] MENU TIDAK DIKENALI!", R)
            time.sleep(1)


try:
    main()
except KeyboardInterrupt:
    print(RESET + "\n\n  [!] TERMINAL DIHENTIKAN." + R)
    print("  HACKER BY ADMIN KONOHA ☠" + RESET)
