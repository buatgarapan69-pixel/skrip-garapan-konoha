#!/usr/bin/env python3
"""OFC / OneFootball FanPass — SATU perintah, pilih opsi di dalam.
Jalanin:  python3 ofc_umum.py

  1. Daftar akun baru (email + password sendiri)
  2. Check-in + misi Advent hari ini
  3. Lihat status (progress, FanScore, reward)
  4. Keluar

GRATIS saja: tanpa deposit/top-up, tanpa hubungkan wallet berisi dana.
Kunci di bawah ini adalah kunci klien WEB PUBLIK dari bundle resmi
fanpass.onefootball.com (bisa dibaca siapa saja) — bukan rahasia akun.
Kredensial akunmu tersimpan lokal di ofc_account.json, jangan dibagikan.
"""
import base64
import getpass
import json
import os
import re
import sys
import time
import uuid

import requests
from faker import Faker

BASE = os.path.dirname(os.path.abspath(__file__))
ACCT_FILE = os.path.join(BASE, "ofc_account.json")

# Kunci klien web publik (dari bundle resmi fanpass.onefootball.com).
FIREBASE_KEY = "AIzaSyB-2eXq_HiF3zifHUjFAZULi4F11nQvtJ8"
CLIENT_SECRET = "0bd30923dd0b5041ebd11d7f33d25f22df164d7efea106d8c0ac37b19e9d302d"
AUTH_BASE = "https://onefootball.com/proxy-web-experience/users-auth-api/v1"
FANPASS_API = "https://api.onefootball.com/fanpass-service"
PC_API = "https://api.proofchain.co.za"
TENANT = "tenant_b5d61ce355fe7d08"
RUDDER_KEY = "3I5ThYy8bsSt745L8g0BqjwXalf"
RUDDER_URL = "https://onefootbalnurg.dataplane.rudderstack.com/v1/batch"

ADVENT = [
    ("advent-2026-01-team-page", "fanpass_dashboard_viewed", 1, {}),
    ("advent-2026-02-read-3-articles", "cms_item_opened", 1, {"content_type": "article"}),
    ("advent-2026-03-match-day", "entity_entered", 1, {"entity_type": "team"}),
    ("advent-2026-04-watch-2-videos", "video_played", 2, {"is_autoplayed": False}),
    ("advent-2026-05-follow-3-players", "comment_reaction_submitted", 1, {}),
    ("advent-2026-06-prediction-time", "prediction_made", 3, {}),
    ("advent-2026-07-take-a-quiz", "quiz_completed", 1, {}),
    ("advent-2026-08-read-5-articles", "cms_item_opened", 5, {"content_type": "article"}),
    ("advent-2026-09-react-to-a-comment", "comment_reaction_submitted", 1, {}),
    ("advent-2026-10-final-whistle", "match_viewed", 1, {"match_state": "fullTime"}),
    ("advent-2026-11-write-your-take", None, 1, {}),
    ("advent-2026-12-follow-a-league", "video_played", 2, {"is_autoplayed": False}),
]

# Skema warna DANGER HACKER v15
RED = "\033[91m"
DRED = "\033[31m"
GOLD = "\033[93m"
BOLD = "\033[1m"
GREEN = "\033[1;38;5;46m"
WHITE = "\033[1;38;5;231m"
GRAY = "\033[38;5;240m"
RESET = "\033[0m"


def banner():
    print(f"{BOLD}{RED}{'#' * 60}{RESET}")
    print(f"{BOLD}{RED}  OFC — ONEFOOTBALL FANPASS{RESET}")
    print(f"{GOLD}  ⚠ ADVENT 3.000.000 OFC — GRATIS ⚠{RESET}")
    print(f"{BOLD}{RED}{'#' * 60}{RESET}")


def load_acct():
    if os.path.exists(ACCT_FILE):
        return json.load(open(ACCT_FILE))
    return None


def save_acct(a):
    with open(ACCT_FILE, "w") as f:
        json.dump(a, f, indent=2)
    os.chmod(ACCT_FILE, 0o600)


def session():
    fake = Faker()
    s = requests.Session()
    s.headers.update({"User-Agent": fake.chrome(version_from=120, version_to=131),
                      "Accept": "application/json"})
    return s


def login_fresh(s, acct):
    """Firebase signIn -> /login/email -> access_token baru."""
    r = s.post("https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key="
               + FIREBASE_KEY,
               json={"email": acct["email"], "password": acct["password"],
                     "returnSecureToken": True}, timeout=30)
    if r.status_code != 200:
        print(f"{RED}Firebase signIn gagal: {r.status_code} {r.text[:150]}{RESET}")
        return None
    id_token = r.json()["idToken"]
    r = s.post(AUTH_BASE + "/login/email?consent_seen=true&subscribed=false",
               json={"client_secret": CLIENT_SECRET, "firebase_jwt_token": id_token},
               timeout=30)
    if r.status_code != 200:
        print(f"{RED}/login/email gagal: {r.status_code} {r.text[:150]}{RESET}")
        return None
    tok = r.json().get("access_token") or dict(s.cookies).get("access_token")
    acct["of_uid"] = dict(s.cookies).get("userId") or acct.get("of_uid")
    acct["access_token"] = tok
    save_acct(acct)
    return tok


def rudder_track(s, acct, event, props):
    auth = base64.b64encode((RUDDER_KEY + ":").encode()).decode()
    body = {"batch": [{
        "type": "track", "event": event,
        "userId": acct["of_uid"], "anonymousId": acct.get("rudder_anon") or str(uuid.uuid4()),
        "properties": props or {},
        "context": {"app": {"name": "FanPass", "version": "0.4.0"},
                    "os": {"name": "Android"}, "locale": "en-ID"},
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()),
        "messageId": str(uuid.uuid4()),
    }]}
    acct["rudder_anon"] = body["batch"][0]["anonymousId"]
    r = s.post(RUDDER_URL, headers={"Authorization": "Basic " + auth,
                                    "Content-Type": "application/json"},
               json=body, timeout=30)
    return r.status_code in (200, 201, 202)


def daftar():
    print(f"\n{BOLD}{WHITE}— DAFTAR AKUN BARU —{RESET}")
    email = input("Email: ").strip()
    pw = getpass.getpass("Password (min 6 karakter): ").strip()
    if len(pw) < 6 or "@" not in email:
        print(f"{RED}Email/password tidak valid.{RESET}")
        return
    s = session()
    r = s.post("https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + FIREBASE_KEY,
               json={"email": email, "password": pw, "returnSecureToken": True},
               timeout=30)
    if r.status_code != 200:
        print(f"{RED}signUp gagal: {r.status_code} {r.text[:200]}{RESET}")
        return
    acct = {"email": email, "password": pw, "rudder_anon": str(uuid.uuid4())}
    save_acct(acct)
    tok = login_fresh(s, acct)
    if not tok:
        return
    # FanPass signup + onboarding
    r = s.get(FANPASS_API + "/v1/signup", headers={"Authorization": "Bearer " + tok}, timeout=30)
    if r.status_code not in (200, 201):
        print(f"{RED}FanPass signup gagal: {r.status_code} {r.text[:150]}{RESET}")
        return
    acct["fanpass_user_id"] = r.json().get("id")
    s.put(FANPASS_API + "/v1/onboarding", headers={"Authorization": "Bearer " + tok}, timeout=30)
    save_acct(acct)
    print(f"{GREEN}Akun FanPass aktif! User ID: {acct['fanpass_user_id']}{RESET}")


def quest_today(s):
    """Ambil daftar quest dari API, cari Advent yang sedang berjalan."""
    acct = load_acct()
    tok = acct.get("access_token")
    h = {"Authorization": "Bearer " + tok, "X-Tenant-ID": TENANT}
    r = s.get(PC_API + "/quests", params={"limit": 50}, headers=h, timeout=30)
    if r.status_code != 200:
        print(f"{RED}Gagal ambil daftar quest: {r.status_code}{RESET}")
        return None, None
    now = time.time()
    for q in r.json():
        if q.get("category") != "Advent Calendar":
            continue
        if q.get("slug") == "advent-2026-13-complete-the-calendar":
            continue
        try:
            st = time.mktime(time.strptime(q["starts_at"], "%Y-%m-%dT%H:%M:%S"))
            en = time.mktime(time.strptime(q["ends_at"], "%Y-%m-%dT%H:%M:%S"))
        except Exception:
            continue
        if st <= now <= en:
            return q, h
    return None, h


def misi_hari_ini():
    acct = load_acct()
    if not acct:
        print(f"{RED}Belum ada akun. Pilih menu 1 dulu.{RESET}")
        return
    s = session()
    tok = login_fresh(s, acct)
    if not tok:
        return
    # 1. check-in
    r = s.post(FANPASS_API + "/v1/events/check-in",
               headers={"Authorization": "Bearer " + tok}, timeout=30)
    print(f"Check-in harian: {r.status_code}")
    # 2. quest Advent hari ini
    q, h = quest_today(s)
    if not q:
        print(f"{GRAY}Tidak ada quest Advent yang sedang berjalan hari ini.{RESET}")
        return
    print(f"Quest hari ini: {q['slug']} — {q['name']}")
    r = s.post(PC_API + "/quests/%s/start" % q["id"],
               params={"user_id": acct["of_uid"]}, headers=h, timeout=30)
    print(f"Start quest: {r.status_code}")
    if r.status_code != 200:
        print(f"{RED}{r.text[:200]}{RESET}")
        return
    spec = [a for a in ADVENT if a[0] == q["slug"]]
    if spec:
        _, event, count, props = spec[0]
        if event:
            for _ in range(count):
                rudder_track(s, acct, event, props)
                time.sleep(2)
            if event == "fanpass_dashboard_viewed":
                rudder_track(s, acct, "dashboard_viewed", props)
            save_acct(acct)
        else:
            print(f"{GRAY}Quest ini butuh aksi manual di aplikasi (komentar).{RESET}")
            return
    time.sleep(10)
    r = s.get(PC_API + "/quests/%s/progress/%s" % (q["id"], acct["of_uid"]),
              headers=h, timeout=30)
    try:
        print(f"Progress: {r.json().get('status')}")
    except Exception:
        print(f"Progress: {r.status_code} {r.text[:200]}")


def lihat_status():
    acct = load_acct()
    if not acct:
        print(f"{RED}Belum ada akun. Pilih menu 1 dulu.{RESET}")
        return
    s = session()
    tok = login_fresh(s, acct)
    if not tok:
        return
    h = {"Authorization": "Bearer " + tok, "X-Tenant-ID": TENANT}
    r = s.get(PC_API + "/fanscore/me", headers=h, timeout=30)
    print("FanScore:", r.text[:400])
    r = s.get(PC_API + "/rewards/users/%s/rewards" % acct["of_uid"], headers=h, timeout=30)
    print("Rewards:", r.text[:400])


def main():
    banner()
    while True:
        print(f"\n{BOLD}{WHITE}MENU:{RESET}")
        print("  1. Daftar akun baru")
        print("  2. Check-in + misi Advent hari ini")
        print("  3. Lihat status")
        print("  4. Keluar")
        pil = input("Pilih (1-4): ").strip()
        if pil == "1":
            daftar()
        elif pil == "2":
            misi_hari_ini()
        elif pil == "3":
            lihat_status()
        elif pil == "4":
            print("Sampai jumpa!")
            break
        else:
            print(f"{RED}Pilihan tidak valid.{RESET}")


if __name__ == "__main__":
    main()
