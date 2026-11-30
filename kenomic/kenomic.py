#!/usr/bin/env python3
# ============================================================
#  KENOMIC AI - daftar gratis, desain token, kumpulin poin
#  MARKAS CYBER EDITION - 1 perintah, menu di dalam skrip
# ============================================================
#  Web app: https://app.kenomic.ai | API: https://api.kenomic.ai
#  Daftar gratis pakai wallet EVM (SIWE login, tanpa deposit).
#  Quest: wallet_connected 50 poin, activation 100 poin (desain
#  token pertama sampai selesai), referee_bonus 50 poin, dll.
#  POIN = TBA (belum ada nilai uang). PAYOUT BELUM TERBUKTI.
#  Jangan pernah kirim dana / top-up ke situs ini.
#
#  CARA PAKAI:
#    python3 kenomic.py
#    1 = Probe (buat wallet baru + daftar + cek poin)
#    2 = Daftar pakai kode referral teman
#    3 = Aktivasi (desain token pertama via Keni AI)
#    4 = Cek poin semua akun
#
#  Butuh: pip install requests eth-account
#  Wallet dibuat FRESH per akun, tersimpan di wallets.json
#  (chmod 600). JANGAN BAGIKAN file itu ke siapa pun.
# ============================================================
import json, os, sys, time, uuid, random

try:
    import requests
    from eth_account import Account
    from eth_account.messages import encode_defunct
except ImportError:
    print("Install dulu: pip install requests eth-account")
    sys.exit(1)

BASE = "https://api.kenomic.ai"
DIR = os.path.dirname(os.path.abspath(__file__))
WALLETS = os.path.join(DIR, "wallets.json")
REF_CODE = ""  # <-- isi kode referral teman di sini, atau kosongkan

# ---- warna ----
R = "\033[1;38;5;196m"; Y = "\033[1;38;5;93m"; G = "\033[1;38;5;46m"
B = "\033[1;38;5;27m"; W = "\033[1;38;5;231m"; D = "\033[38;5;240m"; X = "\033[0m"
def banner():
    print(f"""{R}
  _  __ _____ _   _  ___  __  __ ___ ____
 | |/ /| ____| \\ | |/ _ \\|  \\/  |_ _/ ___|
 | ' / |  _| |  \\| | | | | |\\/| || | |
 | . \\ | |___| |\\  | |_| | |  | || | |___
 |_|\\_\\|_____|_| \\_|\\___/|_|  |_|___\\____|{X}
 {D}Kenomic AI - poin TBA, payout BELUM TERBUKTI{X}
""")

DEVICES = ["Pixel 7", "Pixel 8", "Galaxy S23", "Galaxy S24", "Redmi Note 13",
           "OnePlus 11", "Pixel 6a", "Galaxy A54", "POCO X6", "Realme 11"]

def ua_for(name):
    rnd = random.Random(abs(hash(name)) % (2**31))
    return (f"Mozilla/5.0 (Linux; Android {rnd.choice(['12','13','14'])}; "
            f"{rnd.choice(DEVICES)}) AppleWebKit/537.36 (KHTML, like Gecko) "
            f"Chrome/{rnd.randint(118,131)}.0.0.0 Mobile Safari/537.36")

def load_wallets():
    return json.load(open(WALLETS)) if os.path.exists(WALLETS) else {}

def save_wallets(w):
    json.dump(w, open(WALLETS, "w"), indent=2)
    os.chmod(WALLETS, 0o600)

def get_or_create_wallet(name):
    w = load_wallets()
    if name in w:
        return Account.from_key(w[name]["key"]), w[name]["address"]
    acct = Account.create()
    w[name] = {"address": acct.address, "key": acct.key.hex()}
    save_wallets(w)
    return acct, acct.address

def new_session(ua):
    s = requests.Session()
    s.headers.update({"User-Agent": ua, "Accept": "application/json",
                      "Origin": "https://app.kenomic.ai",
                      "Referer": "https://app.kenomic.ai/new-token"})
    return s

def csrf(s):
    t = s.cookies.get("csrftoken")
    return {"X-CSRFToken": t} if t else {}

def login(name):
    """SIWE login. Kembalikan (session, address) atau (None, address)."""
    ua = ua_for(name)
    acct, addr = get_or_create_wallet(name)
    sj = os.path.join(DIR, f"{name.lower()}_session.json")
    for attempt in range(3):
        s = new_session(ua)
        if os.path.exists(sj):
            try:
                d = json.load(open(sj))
                for k, v in d["cookies"].items():
                    s.cookies.set(k, v, domain=".kenomic.ai")
                if s.get(BASE + "/campaign/me/", timeout=30).status_code == 200:
                    return s, addr
            except Exception:
                pass
        s.get(BASE + "/campaign/config/", timeout=30)
        r = s.post(BASE + "/auth/wallet/nonce/",
                   json={"address": addr, "chain_id": 1}, headers=csrf(s), timeout=30)
        if r.status_code != 200:
            print(f"{Y}[{name}] nonce gagal {r.status_code}, coba lagi...{X}")
            time.sleep(20)
            continue
        msg = r.json()["message"]
        sig = acct.sign_message(encode_defunct(text=msg)).signature.hex()
        r2 = s.post(BASE + "/auth/wallet/verify/",
                    json={"message": msg, "signature": sig}, headers=csrf(s), timeout=30)
        if r2.status_code != 200:
            print(f"{Y}[{name}] verify gagal {r2.status_code}, coba lagi...{X}")
            time.sleep(20)
            continue
        json.dump({"cookies": {c.name: c.value for c in s.cookies}, "address": addr},
                  open(sj, "w"))
        return s, addr
    return None, addr

def me(s):
    r = s.get(BASE + "/campaign/me/", timeout=30)
    return r.json() if r.status_code == 200 else {}

def get_token(s, tid):
    r = s.get(BASE + f"/kenomic/agent/tokens/{tid}/?include=preliminary", timeout=30)
    return r.json() if r.status_code == 200 else None

def patch_token(s, tid, body):
    return s.patch(BASE + f"/kenomic/agent/tokens/{tid}/", json=body,
                   headers=csrf(s), timeout=30)

def chat_turn(s, conv_id, message):
    payload = {"message": message, "conversation_id": int(conv_id),
               "web_search_enabled": False,
               "client_request_id": str(uuid.uuid4()),
               "client_message_id": str(uuid.uuid4()),
               "command": None, "attachment_ids": []}
    r = s.post(BASE + "/kenomic/agent/task/", json=payload, headers=csrf(s), timeout=180)
    if r.status_code not in (200, 201, 202):
        print(f"{R}chat gagal {r.status_code}{X}")
        return
    job_id = r.json().get("id")
    for _ in range(24):
        time.sleep(10)
        try:
            d = s.get(BASE + f"/kenomic/agent/task/{job_id}/", timeout=60).json()
        except Exception:
            continue
        if d.get("status") in ("completed", "done", "succeeded", "failed", "error", "cancelled"):
            print(f"{D}Keni: {(d.get('result') or '')[:300]}{X}")
            return

ALLOC = [{"name": "Bonding curve liquidity", "category": "liquidity", "percentage": 1},
         {"name": "Team", "category": "team", "percentage": 49.4},
         {"name": "Treasury", "category": "treasury", "percentage": 49.4}]

def do_activate(name, token_name, symbol):
    s, addr = login(name)
    if s is None:
        print(f"{R}[{name}] LOGIN GAGAL{X}")
        return
    m = me(s)
    ref = (m.get("referral") or {})
    if not ref.get("referred_by") and REF_CODE:
        s.post(BASE + "/campaign/referral/", json={"code": REF_CODE}, headers=csrf(s), timeout=30)
        m = me(s)
    print(f"{G}[{name}] poin sekarang: {m.get('total_points')}{X}")
    # conversation
    conv_id = None
    convs = s.get(BASE + "/kenomic/agent/conversations/", timeout=30).json()
    for c in convs:
        if c.get("title") == f"{token_name} design":
            conv_id = c["id"]
    if not conv_id:
        r = s.post(BASE + "/kenomic/agent/conversations/",
                   json={"title": f"{token_name} design"}, headers=csrf(s), timeout=30)
        conv_id = r.json().get("id") if r.status_code in (200, 201) else None
    # token
    tid = None
    toks = s.get(BASE + "/kenomic/agent/tokens/?identity=1", timeout=30).json().get("results", [])
    for tk in toks:
        if (tk.get("name") or "") == token_name or (tk.get("symbol") or "") == symbol:
            tid = tk["id"]
    if not tid:
        payload = {"name": token_name, "symbol": symbol, "mode": "keni"}
        if conv_id:
            payload["conversation_id"] = conv_id
        r = s.post(BASE + "/kenomic/agent/tokens/", json=payload, headers=csrf(s), timeout=30)
        if r.status_code not in (200, 201):
            print(f"{R}[{name}] buat token gagal {r.status_code}{X}")
            return
        tid = r.json()["id"]
    t = get_token(s, tid)
    secs = ((t.get("data") or {}).get("meta") or {}).get("sections") or {}
    if secs.get("launch_type", {}).get("source") != "user_confirmed":
        patch_token(s, tid, {"launch_config": {"launch_type": "bonding", "creator_fee_pct": 0},
                             "expected_updated_at": t["updated_at"]})
        t = get_token(s, tid)
        patch_token(s, tid, {"section": "launch_type", "confirmed": True,
                             "expected_updated_at": t["updated_at"]})
        t = get_token(s, tid)
    if secs.get("allocations", {}).get("source") != "user_confirmed":
        patch_token(s, tid, {"section": "allocations", "values": {"allocations": ALLOC},
                             "confirmed": True, "expected_updated_at": t["updated_at"]})
        t = get_token(s, tid)
    # 1 chat turn: Keni yang isi detail desain
    chat_turn(s, conv_id,
              f"Please finish my first token design with sensible defaults: name {token_name}, "
              f"ticker {symbol}, meme category, max supply 1,000,000,000, launch price 0.01, "
              f"bonding launch, no buyback, no burn, no staking, no presale. "
              f"Save the design and tell me when it is saved.")
    # konfirmasi section yang masih pending
    last = None
    for _ in range(4):
        t = get_token(s, tid)
        if not t:
            break
        step = (t.get("flow") or {}).get("current_step")
        if t.get("status") == "complete" or step in (None, "environment", "launch"):
            break
        if step == last:
            break
        if step == "basics":
            patch_token(s, tid, {"section": "token_identity",
                                 "values": {"name": token_name, "symbol": symbol},
                                 "confirmed": True, "expected_updated_at": t["updated_at"]})
        elif step == "launch_type":
            patch_token(s, tid, {"section": "launch_type", "confirmed": True,
                                 "expected_updated_at": t["updated_at"]})
        elif step == "allocations":
            rows = (t.get("design") or {}).get("allocations") or ALLOC
            patch_token(s, tid, {"section": "allocations",
                                 "values": {"allocations": [
                                     {"name": a["name"], "category": a["category"],
                                      "percentage": a["percentage"]} for a in rows]},
                                 "confirmed": True, "expected_updated_at": t["updated_at"]})
        elif step == "economics":
            patch_token(s, tid, {"section": "treasury",
                                 "values": {"buybackEnabled": False, "burnEnabled": False,
                                            "stakingEnabled": False},
                                 "confirmed": True, "expected_updated_at": t["updated_at"]})
        elif step == "review":
            patch_token(s, tid, {"section": "review", "confirmed": True,
                                 "expected_updated_at": t["updated_at"]})
        else:
            break
        last = step
        time.sleep(2)
    m = me(s)
    done = [q["code"] for q in m.get("quests", []) if q.get("done")]
    print(f"{G}[{name}] SELESAI - poin: {m.get('total_points')} - quest: {done}{X}")

def menu():
    banner()
    print(f"""{W}1. Probe (wallet baru + daftar + cek poin)
2. Daftar pakai kode referral
3. Aktivasi (desain token pertama)
4. Cek poin semua akun
0. Keluar{X}
""")
    return input(f"{Y}Pilih [0-4]: {X}").strip()

def main():
    while True:
        p = menu()
        if p == "0":
            print("Sampai jumpa.")
            return
        if p == "1":
            nama = input("Nama akun (mis: Akun1): ").strip() or "Akun1"
            s, addr = login(nama)
            if s is None:
                print(f"{R}Login gagal, coba lagi nanti.{X}")
                continue
            m = me(s)
            print(f"{G}Wallet: {addr[:6]}...{addr[-4:]} | Poin: {m.get('total_points')} | "
                  f"Kode ref kamu: {(m.get('referral') or {}).get('code')}{X}")
        elif p == "2":
            nama = input("Nama akun: ").strip() or "Akun1"
            kode = input("Kode referral teman: ").strip()
            if not kode:
                print(f"{Y}Kode kosong.{X}")
                continue
            s, addr = login(nama)
            if s is None:
                print(f"{R}Login gagal.{X}")
                continue
            r = s.post(BASE + "/campaign/referral/", json={"code": kode},
                       headers=csrf(s), timeout=30)
            print(f"Referral: {r.status_code} {r.text[:200]}")
        elif p == "3":
            nama = input("Nama akun: ").strip() or "Akun1"
            tname = input("Nama token (mis: KonohaCoin): ").strip() or "KonohaCoin"
            sym = input("Ticker (max 5 huruf, mis: KONO): ").strip().upper() or "KONO"
            do_activate(nama, tname, sym[:5])
        elif p == "4":
            for nama in sorted(load_wallets()):
                s, addr = login(nama)
                if s is None:
                    print(f"{R}[{nama}] login gagal{X}")
                    continue
                m = me(s)
                done = [q["code"] for q in m.get("quests", []) if q.get("done")]
                print(f"{G}[{nama}] {m.get('total_points')} poin | {done}{X}")
        else:
            print(f"{Y}Pilihan tidak dikenal.{X}")

if __name__ == "__main__":
    main()
