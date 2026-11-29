#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROJECT OPTIMUS (OPM) — skrip umum 1 akun (versi publik, disanitasi).
Gamification gratis: daftar username+email, kerjakan 3 quiz, kumpulin poin OPM.
Poin dikonversi ke token $OPM saat TGE 10 Desember 2026 (pool $60.000 OPM).

CARA PAKAI (Termux / Linux):
  python3 optimus.py
  -> pilih menu di dalam skrip (1 perintah saja).

  [1] Daftar akun baru + kerjakan quiz (isi username, email, password,
      dan kode referral teman kalau ada — kosong juga bisa)
  [2] Cek status akun (login, lihat poin + referral)
  [3] Kerjakan quiz (login dulu)

PERINGATAN JUJUR:
- Payout BELUM TERBUKTI. TGE 10 Des 2026, distribusi token belum terjadi.
- Bot Telegram @optimusalpha_bot minta DEPOSIT $200+ (investasi).
  JANGAN deposit. Skrip ini HANYA main bagian website gratisnya.
- Daily task di website tercatat server tapi sejauh ini TIDAK menambah poin;
  poin hanya dari quiz (260 poin untuk 3 quiz).
- Jangan pakai password yang sama dengan akun penting lainnya.

HANYA stdlib Python (tanpa install tambahan). Tanpa proxy, tanpa API key.
"""
import json
import time
import urllib.request
import urllib.error

API = "https://api.optimusrl.live"
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")


def req(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json", "User-Agent": UA}
    if token:
        headers["Authorization"] = "Bearer " + token
    r = urllib.request.Request(API + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"error": "unparseable"}


def do_quizzes(token):
    """Ambil daftar quiz + jawab benar semua. Return total poin quiz."""
    st, q = req("GET", "/api/quizzes", token=token)
    if st != 200:
        print("  [!] Gagal ambil quiz:", st, q)
        return 0
    total = 0
    for quiz in q.get("quizzes", []):
        answers = [qq["correct"] for qq in quiz["questions"]]
        st2, sub = req("POST", "/api/quizzes/submit",
                       {"quiz_id": quiz["id"], "answers": answers,
                        "time_spent": 60}, token=token)
        if st2 == 200 and sub.get("success"):
            print(f"  [+] {quiz['id']}: skor {sub.get('score')} "
                  f"+{sub.get('points')} poin")
            total += sub.get("points", 0)
        else:
            print(f"  [!] {quiz['id']}: {st2} {sub}")
        time.sleep(1)
    return total


def sync_daily_tasks(token, user_id, username):
    """Kirim event 6 daily task (login, sync, quiz, prediksi, share).
    Server mencatat statistiknya; poin task sejauh ini 0 (hanya quiz
    yang menambah poin). Tetap dikirim supaya streak tercatat."""
    today = time.strftime("%Y-%m-%d", time.gmtime())
    tasks = [("daily_login", 10), ("neural_sync_basic", 25),
             ("neural_sync_advanced", 50), ("quick_quiz", 30),
             ("market_prediction", 40), ("social_share", 20)]
    events = [{"event": "task_complete",
               "meta": {"task_id": tid, "task_name": tid,
                        "points_earned": pts, "multiplier": 1},
               "ts": int(time.time() * 1000)} for tid, pts in tasks]
    cs = {"completedTasks": [f"{tid}_{today}" for tid, _ in tasks],
          "completedQuizzes": [],
          "stats": {"streak": 1, "lastActive": today,
                    "dailyTasksCompleted": len(tasks),
                    "quizzesTaken": 3, "quizScore": 0},
          "user_id": user_id, "username": username}
    st, s = req("POST", "/api/sync", {"events": events, "client_state": cs},
                token=token)
    print("  [i] Sync daily task:", st, "poin server:", s.get("points"))


def menu_daftar():
    print("\n--- DAFTAR AKUN BARU (gratis) ---")
    username = input("Username (min 3 huruf): ").strip()
    email = input("Email: ").strip()
    password = input("Password (min 6 karakter): ").strip()
    ref = input("Kode referral (opsional, contoh OPT123...): ").strip()
    st, res = req("POST", "/api/auth/signup",
                  {"username": username, "email": email, "password": password,
                   "referral_code": ref, "recaptcha_token": ""})
    if st not in (200, 201) or not res.get("jwt"):
        print("[!] Daftar gagal:", st, res)
        return
    user = res.get("user", {})
    print(f"[+] Terdaftar! Username: {user.get('username')}")
    print(f"    User ID: {user.get('id')}")
    print(f"    Link referral kamu: "
          f"https://optimusrl.live?ref=OPT{str(user.get('id')).upper()}")
    print("    SIMPAN password kamu sendiri — skrip ini tidak menyimpannya.")
    token = res["jwt"]
    pts = do_quizzes(token)
    print(f"[+] Quiz selesai, +{pts} poin")
    sync_daily_tasks(token, user.get("id"), user.get("username"))
    st, gs = req("POST", "/api/get_state", {}, token=token)
    print(f"[i] Poin sekarang: {gs.get('points')}")


def menu_status():
    print("\n--- CEK STATUS AKUN ---")
    ident = input("Username / email: ").strip()
    password = input("Password: ").strip()
    st, res = req("POST", "/api/auth/login",
                  {"identifier": ident, "password": password})
    if st != 200 or not res.get("jwt"):
        print("[!] Login gagal:", st, res)
        return
    token = res["jwt"]
    st, gs = req("POST", "/api/get_state", {}, token=token)
    print(f"[i] Poin: {gs.get('points')} | Allocation: {gs.get('allocation')}")
    st, rs = req("POST", "/api/referral_stats", {}, token=token)
    print(f"[i] Referral: {rs.get('count')} orang, rank {rs.get('rank')}, "
          f"earnings {rs.get('earnings')}")


def menu_quiz():
    print("\n--- KERJAKAN QUIZ ---")
    ident = input("Username / email: ").strip()
    password = input("Password: ").strip()
    st, res = req("POST", "/api/auth/login",
                  {"identifier": ident, "password": password})
    if st != 200 or not res.get("jwt"):
        print("[!] Login gagal:", st, res)
        return
    token = res["jwt"]
    pts = do_quizzes(token)
    print(f"[+] Quiz selesai, +{pts} poin")
    st, gs = req("POST", "/api/get_state", {}, token=token)
    print(f"[i] Poin sekarang: {gs.get('points')}")


def main():
    print("=" * 42)
    print("  PROJECT OPTIMUS (OPM) — skrip umum")
    print("  Gratis | TGE 10 Des 2026 | Payout BELUM TERBUKTI")
    print("  JANGAN deposit $200+ di bot investasi!")
    print("=" * 42)
    print("[1] Daftar akun baru + kerjakan quiz")
    print("[2] Cek status akun (poin + referral)")
    print("[3] Kerjakan quiz (akun sudah ada)")
    print("[0] Keluar")
    pilih = input("➤ PILIH MENU » ").strip()
    if pilih == "1":
        menu_daftar()
    elif pilih == "2":
        menu_status()
    elif pilih == "3":
        menu_quiz()
    else:
        print("Keluar.")


if __name__ == "__main__":
    main()
