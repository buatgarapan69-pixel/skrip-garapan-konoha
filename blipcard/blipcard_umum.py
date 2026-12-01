#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Blip Cards — SATU perintah, pilih opsi di dalam.
Jalanin:  python3 blipcard_umum.py

  1. Daftar whitelist (email + password sendiri, ref opsional)
  2. Cek status (saldo, bonus, referral)
  3. Keluar

GRATIS saja: daftar whitelist pakai email, bonus signup $3 SOL,
$2 per referral + 50% top-up referral. Reward cair SETELAH launch
(tanggal TBA) — payout BELUM TERBUKTI. JANGAN bayar kartu virtual
$15 / fisik $75, JANGAN deposit/top-up, JANGAN hubungkan wallet
berisi dana, JANGAN KYC. Kartu gratis untuk 500 pendaftar pertama.

Kunci di bawah ini adalah kunci klien WEB PUBLIK dari bundle resmi
blipcards.app (bisa dibaca siapa saja) — bukan rahasia akun.
Kredensial akunmu tersimpan lokal di blipcard_account.json,
jangan dibagikan.
"""
import json
import os
import random
import re
import string
import sys
import time

import requests

BASE = os.path.dirname(os.path.abspath(__file__))
ACCT_FILE = os.path.join(BASE, "blipcard_account.json")

# Kunci klien web publik (dari bundle resmi blipcards.app).
SUPABASE_URL = "https://c--1c150028-eec8-4763-b460-4f3bf105925c-prod.lovable.cloud"
APIKEY = "sb_publishable_2kqFkUMZpDfWFTKMJ1HD7g_4Y7LVu2V"

# Skema warna DANGER HACKER v15
RED = "\033[91m"
DRED = "\033[31m"
GOLD = "\033[93m"
BOLD = "\033[1m"
GREEN = "\033[1;38;5;46m"
BLUE = "\033[1;38;5;27m"
GRAY = "\033[38;5;240m"
RESET = "\033[0m"

UAS = [
    "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; Redmi Note 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36",
]

def banner():
    print(f"{BOLD}{RED}{'#' * 60}{RESET}")
    print(f"{BOLD}{RED}  BLIP CARDS — WHITELIST KARTU SOLANA{RESET}")
    print(f"{GOLD}  ⚠ GRATIS — JANGAN BAYAR KARTU / DEPOSIT ⚠{RESET}")
    print(f"{BOLD}{RED}{'#' * 60}{RESET}")

def load_acct():
    if os.path.exists(ACCT_FILE):
        return json.load(open(ACCT_FILE))
    return {}

def save_acct(a):
    json.dump(a, open(ACCT_FILE, "w"), indent=2)

def headers(sess=None):
    h = {"apikey": APIKEY, "Content-Type": "application/json",
         "User-Agent": random.choice(UAS)}
    if sess:
        h["Authorization"] = "Bearer " + sess["access_token"]
    return h

def dashboard(sess):
    r = requests.post(SUPABASE_URL + "/rest/v1/rpc/blip_member_dashboard",
                      headers=headers(sess), json={}, timeout=30)
    if r.status_code != 200:
        print(f"{RED}dashboard gagal HTTP {r.status_code}: {r.text[:150]}{RESET}")
        return None
    return r.json()

def daftar():
    acct = load_acct()
    if acct.get("ref_code"):
        print(f"{GREEN}Sudah terdaftar: {acct.get('ref_link')}{RESET}")
        return acct
    email = input("Email kamu: ").strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$", email):
        print(f"{RED}Email tidak valid.{RESET}")
        return None
    import getpass
    password = getpass.getpass("Password (min 8 karakter, buat baru): ").strip()
    if len(password) < 8:
        print(f"{RED}Password minimal 8 karakter.{RESET}")
        return None
    ref = input("Kode referral (opsional, kosongkan kalau tidak ada): ").strip().upper()
    body = {"email": email, "password": password}
    if re.match(r"^[A-Z0-9]{6}$", ref):
        body["data"] = {"blip_ref": ref}
    r = requests.post(SUPABASE_URL + "/auth/v1/signup", headers=headers(),
                      json=body, timeout=30)
    print("signup HTTP", r.status_code)
    if r.status_code not in (200, 201):
        print(f"{RED}Gagal: {r.text[:300]}{RESET}")
        return None
    data = r.json()
    sess = data.get("session")
    if not sess and data.get("access_token"):
        sess = {"access_token": data["access_token"],
                "refresh_token": data.get("refresh_token")}
    if not sess:
        print(f"{RED}Signup tanpa session — cek email kamu untuk kode verifikasi, lalu daftar ulang dengan password yang sama.{RESET}")
        return None
    d = dashboard(sess)
    acct = {"email": email, "password": password, "session": sess}
    if d:
        acct["ref_code"] = d["member"]["ref_code"]
        acct["ref_link"] = "https://blipcards.app/" + d["member"]["ref_code"]
        acct["balance"] = d.get("balance")
        print(f"{GREEN}Berhasil! Bonus signup: ${d.get('balance')}{RESET}")
        print(f"{GREEN}Link referral kamu: {acct['ref_link']}{RESET}")
    save_acct(acct)
    return acct

def status():
    acct = load_acct()
    if not acct.get("session"):
        print(f"{RED}Belum daftar — pilih opsi 1 dulu.{RESET}")
        return
    d = dashboard(acct["session"])
    if not d:
        return
    print(f"{BOLD}Email: {d['member']['email']}{RESET}")
    print(f"Ref link: https://blipcards.app/{d['member']['ref_code']}")
    print(f"Saldo: ${d.get('balance')}")
    print(f"Referral: {len(d.get('referrals', []))} orang")
    for e in d.get("entries", []):
        print(f" - {e['type']}: ${e['amount']} ({e.get('note','')})")
    print(f"{GRAY}Reward cair setelah launch (tanggal TBA). Payout belum terbukti.{RESET}")

def main():
    banner()
    print("1. Daftar whitelist (email + password sendiri)")
    print("2. Cek status (saldo, bonus, referral)")
    print("0. Keluar")
    p = input("Pilih [1/2/0]: ").strip()
    if p == "1":
        daftar()
    elif p == "2":
        status()
    else:
        print("batal")

if __name__ == "__main__":
    main()
