#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MULLE — Early access waitlist (mulle.io/en/points), kumpulin poin gratis.
Sumber: PAirdropsIO msg 1615855 + 1615857, 30 Nov 2026 18:12 WIB.
Contoh hasil Naruto: wallet sendiri, enrolled,
13 poin (join 10 + quiz 3), rank #759, Member XXXXXXXXXXXX.
Ref: https://mulle.io/en/points?ref=KODE_REF_KAMU_DI_SINI (isi kode ref kamu)
Fleet 28/28 OK (13 poin tiap akun, rank #760-787), referral joined 28,
qualified 0 (syarat: referral connect X + follow — fleet tanpa X).
Payout BELUM TERBUKTI. Disclaimer situs: poin TIDAK menjanjikan token
atau nilai uang. Tanpa deposit, tanpa gas, tanpa email.
Proxy Aeon #3 MATI (trial habis 30 Nov 12:54 WIB) — jalan DIRECT.
SATU perintah, pilih opsi di dalam (aturan 25 Nov 22:10 WIB):
  python3 mulle.py [--auto = quiz harian semua akun, buat cron]
Menu: [1] Status [2] Quiz harian [3] Post Konoha + reaksi + komen
      [4] Laporan Markas [5] Fleet signup ulang/cek [0] Keluar
Gaya: template DANGER HACKER / Cyber Edition v15.
Tiap akun: wallet EVM segar (tanpa dana) + fakerandom UA + device ID
acak (UUID5). JANGAN pakai Might/Orochimaru/Shikamaru (mati),
Pejurup (inactive). Iruka hanya untuk scan — di sini Iruka dipakai
sebagai nama akun fleet web (tanpa sesi Telegram).
"""
import asyncio
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests
from eth_account import Account
from eth_account.messages import encode_defunct

sys.path.insert(0, "/root/hatake/tools")

# ---------------------------------------------------------------- warna v15
R = "\033[91m"
RED = "\033[38;5;196m"
DRED = "\033[38;5;124m"
W = "\033[1;38;5;231m"
G = "\033[1;38;5;46m"
B = "\033[1;38;5;27m"
Y = "\033[93m"
GRAY = "\033[38;5;240m"
BOLD = "\033[1m"
RESET = "\033[0m"
WIDTH = 80

BASE = "https://mulle.io"
KONOHA_CH = 3719779597
MARKAS_CH = 4343223926
ROOT = Path("/root/hatake")
GARAPAN_DIR = ROOT / "garapan" / "mulle"
LOG_DIR = ROOT / "logs"
NARUTO_JSON = LOG_DIR / "mulle_naruto.json"
FLEET_JSON = LOG_DIR / "mulle_fleet.json"
POST_JSON = LOG_DIR / "mulle_konoha_post.json"
PRIV = LOG_DIR / "mulle_wallets_PRIVATE.json"
PHOTO = str(GARAPAN_DIR / "mulle_og.jpg")
WIB = timezone(timedelta(hours=7))

NARUTO_WALLET = "0xWALLET_KAMU_DI_SINI"
NARUTO_INVITE = "KODE_REF_KAMU_DI_SINI"
REF_LINK = "https://mulle.io/en/points?ref=" + NARUTO_INVITE
FLEET = ["Asuma", "Choji", "Gaara", "Hashirama", "Hinata", "Hiruzen", "Ino",
         "Iruka", "Itachi", "Jiraiya", "Kakashi", "Kankuro", "Kiba",
         "Kurenai", "Kushina", "Madara", "Marila", "Minato", "Neji", "Obito",
         "Rock", "Sakura", "Sasuke", "Shino", "Temari", "Tenten", "Tobirama",
         "Tsunade"]
ALL_ACCOUNTS = ["Naruto"] + FLEET
COMMENT_NAMES = [n for n in FLEET if n != "Tobirama"]  # Tobirama tak bisa komen
EMOJIS = ["👍", "❤️", "🔥", "😁", "🤩", "🙏", "👌", "🎉", "😍", "🤝", "😎"]
KNOWN_Q = {"mulle-q-0715": "3", "mulle-q-0874": "3", "mulle-q-0176": "2"}

CAPTION = """🌀 MULLE — EARLY ACCESS WAITLIST, KUMPULIN POIN GRATIS!

Cara daftar:
1. Buka https://mulle.io/en/points?ref=KODE_REF_KAMU_DI_SINI
2. Connect wallet, sign in (tanpa gas)
3. Join waitlist, kerjakan quiz harian

Cara earn:
Join waitlist dapat 10 poin, quiz harian 3 poin, discover 10 poin. Ajak teman naik rank, dapat sertifikat partisipasi early access.

Min WD:
Bukan instan — poin TIDAK menjanjikan token atau nilai uang, payout belum terbukti. Gratis, tanpa deposit."""

COMMENTS = [
    "Gas, daftar waitlist Mulle gratis",
    "Connect wallet doang, tanpa gas",
    "Join waitlist dapat 10 poin langsung",
    "Quiz harian 3 poin, gampang banget",
    "Udah daftar, rank 700-an",
    "Gratis tis, tanpa deposit",
    "Poin early access, gas mumpung awal",
    "Sign in doang, tanpa transaksi",
    "Mulle points, kumpulin dari sekarang",
    "Waitlist baru buka, buruan daftar",
    "Quiz-nya gampang, soal itungan doang",
    "Udah join, tinggal quiz harian",
    "Tanpa modal, gas Mulle",
    "Sertifikat partisipasi early access",
    "Daftar via web, langsung ke waitlist",
    "Poinnya buat early access, mantap",
    "Udah daftar, semoga dapat alokasi",
    "Gampang ini, wallet kosong juga bisa",
    "Join waitlist, dapat sertifikat",
    "Quiz harian reset tiap jam 7 pagi",
    "Mulle, gas mumpung awal banget",
    "Udah masuk waitlist, pantau terus",
    "Tanpa depo, langsung gas",
    "Rank naik kalau rajin quiz harian",
    "Daftar gratis, poin jalan terus",
    "Udah daftar, tinggal kumpulin poin",
    "Early access Mulle, gas sekarang",
]

ANDROID_MODELS = ["SM-A546B", "SM-S918B", "Pixel 7", "Pixel 8", "23049PCD8G",
                  "CPH2451", "V2230", "RMX3741", "SM-A346E", "2210132G", "Pixel 7a"]


def clear():
    os.system("clear")


def line(char="━", color=RED):
    print(color + char * WIDTH + RESET)


def banner():
    clear()
    art = [
        "███╗   ███╗██╗   ██╗██╗     ██╗     ███████╗",
        "████╗ ████║██║   ██║██║     ██║     ██╔════╝",
        "██╔████╔██║██║   ██║██║     ██║     █████╗  ",
        "██║╚██╔╝██║██║   ██║██║     ██║     ██╔══╝  ",
        "██║ ╚═╝ ██║╚██████╔╝███████╗███████╗███████╗",
        "╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚══════╝╚══════╝",
    ]
    print()
    for row in art:
        print((RED + row.center(WIDTH) + RESET))
    print((W + "MULLE — EARLY ACCESS WAITLIST ☠".center(WIDTH) + RESET))
    print((GRAY + ("HACKER BY ADMIN KONOHA — " +
          datetime.now(WIB).strftime("%d %b %Y %H:%M WIB")).center(WIDTH) + RESET))
    print()


def make_ua(seed):
    rng = random.Random("mulle-ua-" + seed)
    model = rng.choice(ANDROID_MODELS)
    aver = rng.choice(["13", "13", "14", "14", "12"])
    chrome = rng.randint(118, 131)
    return (f"Mozilla/5.0 (Linux; Android {aver}; {model}) AppleWebKit/537.36 "
            f"(KHTML, like Gecko) Chrome/{chrome}.0.0.0 Mobile Safari/537.36")


def make_device_id(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "mulle:" + seed.lower()))


def load_priv():
    return json.loads(PRIV.read_text()) if PRIV.exists() else {}


def get_campaign():
    s = requests.Session()
    s.headers.update({"User-Agent": make_ua("campaign"), "Accept": "application/json"})
    d = s.get(BASE + "/api/points/campaign", timeout=30).json().get("data") or {}
    return d.get("id"), d.get("version"), d


def auth_session(name, key_hex):
    """Challenge + sign + verify -> requests.Session siap pakai."""
    acct = Account.from_key(key_hex)
    addr = acct.address
    s = requests.Session()
    s.headers.update({"User-Agent": make_ua(name), "Accept": "application/json",
                      "Origin": "https://mulle.io",
                      "Referer": "https://mulle.io/en/points"})
    H = {"X-Points-Account": addr}

    def call(method, path, body=None):
        r = s.request(method, BASE + path, json=body, headers=H, timeout=30)
        try:
            return r.status_code, r.json()
        except Exception:
            return r.status_code, {"_raw": (r.text or "")[:200]}

    st, ch = call("POST", "/api/points/auth/challenge", {"wallet": addr, "chainId": 1})
    msg = (ch.get("data") or {}).get("message")
    if not msg:
        return None, addr, f"challenge {st}"
    sig = acct.sign_message(encode_defunct(text=msg)).signature.hex()
    st, ver = call("POST", "/api/points/auth/verify",
                   {"address": addr, "message": msg, "signature": "0x" + sig})
    if st != 200:
        return None, addr, f"verify {st} {json.dumps(ver)[:120]}"
    return (s, H, call), addr, None


def do_quiz(call, cid, ver):
    """Jawab quiz harian: soal dikenal langsung; soal baru dicoba berurutan
    (max 4 opsi — situs membolehkan retry jawaban salah). Return dict."""
    out = {"passed": 0, "credited": False, "note": "", "answers": {}}
    for _ in range(5):
        st, lg = call("GET", "/api/points/learning?missionId=daily-quiz-v1")
        d = (lg.get("data") or {})
        out["passed"] = d.get("passed", 0)
        out["credited"] = d.get("credited", False)
        if out["credited"] or not d.get("question"):
            break
        q = d["question"]
        opts = [o["id"] for o in (q.get("options") or [])]
        order = [KNOWN_Q[q["id"]]] + [o for o in opts if o != KNOWN_Q.get(q["id"])] \
            if q["id"] in KNOWN_Q else opts
        solved = False
        for opt in order:
            st, sub = call("POST", "/api/points/learning",
                           {"action": "answer", "questionId": q["id"], "optionId": opt,
                            "campaignId": cid, "policyVersion": ver,
                            "missionId": "daily-quiz-v1",
                            "cycleId": d.get("cycleId"), "edition": d.get("edition")})
            if st != 200:
                out["note"] = f"submit {st} {json.dumps(sub)[:120]}"
                return out
            sd = (sub.get("data") or {})
            fb = sd.get("feedback") or {}
            if fb.get("correct") or sd.get("passed", 0) > out["passed"]:
                out["answers"][q["id"]] = opt
                solved = True
                break
            if sd.get("passed", 0) == out["passed"] and fb == {}:
                # tanpa feedback: cek ulang via GET
                st2, lg2 = call("GET", "/api/points/learning?missionId=daily-quiz-v1")
                if (lg2.get("data") or {}).get("passed", 0) > out["passed"]:
                    out["answers"][q["id"]] = opt
                    solved = True
                    break
        if not solved:
            out["note"] = f"soal {q['id']} tak terpecahkan (opsi dicoba: {order})"
            break
        time.sleep(1)
    return out


def quiz_one(name, cid, ver):
    priv = load_priv()
    if name not in priv:
        return {"account": name, "ok": False, "error": "tanpa private key"}
    res = {"account": name, "ok": False, "error": None,
           "checked_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB")}
    try:
        sess, addr, err = auth_session(name, priv[name]["private_key"])
        if sess is None:
            res["error"] = err
            return res
        s, H, call = sess
        st, me = call("GET", "/api/points/me")
        md = (me.get("data") or {})
        res["points_before"] = md.get("points")
        res["enrolled"] = md.get("enrolled")
        if not md.get("enrolled"):
            st, enr = call("POST", "/api/points/enrollment",
                           {"campaignId": cid, "policyVersion": ver,
                            "referralCode": NARUTO_INVITE} if name != "Naruto" else
                           {"campaignId": cid, "policyVersion": ver})
            res["enroll_retry"] = {"status": st, "body": enr}
        res["quiz"] = do_quiz(call, cid, ver)
        time.sleep(1)
        st, me2 = call("GET", "/api/points/me")
        md2 = (me2.get("data") or {})
        res["points"] = md2.get("points")
        res["rank"] = (md2.get("progress") or {}).get("rank")
        res["referrals"] = (md2.get("progress") or {}).get("referrals")
        res["ok"] = bool(md2.get("enrolled"))
    except Exception as e:
        res["error"] = f"{type(e).__name__}: {e}"
    return res


def quiz_harian():
    cid, ver, camp = get_campaign()
    print(f"\n  {Y}[*]{RESET} Quiz harian {len(ALL_ACCOUNTS)} akun "
          f"(campaign {cid} {ver})...")
    today = datetime.now(WIB).strftime("%Y%m%d")
    out_path = LOG_DIR / f"mulle_daily_{today}.json"
    results = {}
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(quiz_one, n, cid, ver): n for n in ALL_ACCOUNTS}
        for f in as_completed(futs):
            r = f.result()
            results[r["account"]] = r
            print(f"  [{r['account']}] ok={r['ok']} pts={r.get('points_before')}"
                  f"->{r.get('points')} rank={r.get('rank')} "
                  f"quiz={r.get('quiz')} err={r.get('error')}", flush=True)
    ok = [n for n, r in results.items() if r["ok"]]
    tot = sum(r.get("points") or 0 for r in results.values())
    print(f"\n  {G}QUIZ: {len(ok)}/{len(ALL_ACCOUNTS)} OK, total poin fleet {tot}{RESET}")
    json.dump({"ran_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB"),
               "campaign": {"id": cid, "version": ver},
               "ok_count": len(ok), "total": len(ALL_ACCOUNTS),
               "total_points": tot, "results": results},
              open(out_path, "w"), indent=2, ensure_ascii=False)
    print(f"  {G}[✓] Disimpan: {out_path}{RESET}")
    return results

# ---------------------------------------------------------------- fleet signup
def signup_one(name, cid, ver):
    res = {"account": name, "ok": False, "error": None,
           "checked_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB")}
    try:
        time.sleep(random.uniform(0, 3))
        acct = Account.create()
        addr = acct.address
        res["wallet"] = addr
        res["ua"] = make_ua(name)
        res["device_id"] = make_device_id(name)
        s = requests.Session()
        s.headers.update({"User-Agent": res["ua"], "Accept": "application/json",
                          "Origin": "https://mulle.io",
                          "Referer": "https://mulle.io/en/points"})
        H = {"X-Points-Account": addr}

        def call(method, path, body=None):
            r = s.request(method, BASE + path, json=body, headers=H, timeout=30)
            try:
                return r.status_code, r.json()
            except Exception:
                return r.status_code, {"_raw": (r.text or "")[:200]}

        st, ch = call("POST", "/api/points/auth/challenge", {"wallet": addr, "chainId": 1})
        msg = (ch.get("data") or {}).get("message")
        if not msg:
            res["error"] = f"challenge {st} {json.dumps(ch)[:150]}"
            return name, res, None
        sig = acct.sign_message(encode_defunct(text=msg)).signature.hex()
        st, ver2 = call("POST", "/api/points/auth/verify",
                        {"address": addr, "message": msg, "signature": "0x" + sig})
        if st != 200:
            res["error"] = f"verify {st} {json.dumps(ver2)[:150]}"
            return name, res, None
        st, enr = call("POST", "/api/points/enrollment",
                       {"campaignId": cid, "policyVersion": ver,
                        "referralCode": NARUTO_INVITE})
        res["enroll"] = {"status": st, "body": enr}
        if st != 200:
            res["error"] = f"enroll {st} {json.dumps(enr)[:200]}"
            return name, res, None
        res["quiz"] = do_quiz(call, cid, ver)
        st, me = call("GET", "/api/points/me")
        md = (me.get("data") or {})
        res["points"] = md.get("points")
        res["rank"] = (md.get("progress") or {}).get("rank")
        res["enrolled"] = md.get("enrolled")
        res["ok"] = bool(md.get("enrolled"))
        if not res["ok"]:
            res["error"] = "not enrolled after signup"
        return name, res, acct.key.hex()
    except Exception as e:
        res["error"] = f"EXC {type(e).__name__}: {e}"
        return name, res, None


def fleet_signup():
    cid, ver, camp = get_campaign()
    print(f"\n  {Y}[*]{RESET} Fleet signup {len(FLEET)} akun, ref Naruto, DIRECT...")
    priv = load_priv()
    results = {}
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(signup_one, n, cid, ver): n for n in FLEET}
        for f in as_completed(futs):
            name, res, key = f.result()
            results[name] = res
            if key:
                priv[name] = {"wallet": res["wallet"], "private_key": key,
                              "note": "wallet kosong Mulle, tanpa dana"}
            print(f"  [{name}] ok={res['ok']} pts={res.get('points')} "
                  f"rank={res.get('rank')} err={res.get('error')}", flush=True)
    ok = [n for n, r in results.items() if r["ok"]]
    print(f"\n  {G}FLEET: {len(ok)}/{len(FLEET)} OK{RESET}")
    json.dump({"ran_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB"),
               "campaign": {"id": cid, "version": ver},
               "naruto_ref": REF_LINK, "proxy": "DIRECT (AeonProxy #3 kedaluwarsa)",
               "ok_count": len(ok), "total": len(FLEET), "results": results},
              open(FLEET_JSON, "w"), indent=2, ensure_ascii=False)
    with open(PRIV, "w") as f:
        json.dump(priv, f, indent=2)
    os.chmod(PRIV, 0o600)
    print(f"  {G}[✓] Disimpan: {FLEET_JSON}{RESET}")
    return results


# ---------------------------------------------------------------- posting
def session_copy(name):
    from tgsession import load_session
    src = load_session(name)
    if isinstance(src, str):
        dst = "/tmp/mulle_post_%s.session" % name
        shutil.copyfile(src, dst)
        return dst
    return src


async def react_one(name, emoji, sem, post_id):
    from apicred import resolve as resolve_creds
    from telethon import TelegramClient
    from telethon.tl.functions.messages import SendReactionRequest
    from telethon.tl.types import ReactionEmoji
    res = {"account": name, "emoji": emoji, "ok": False, "error": None}
    async with sem:
        client = None
        try:
            api_id, api_hash = resolve_creds(name)
            sess = session_copy(name)
            client = TelegramClient(sess, api_id, api_hash)
            await client.connect()
            me = await client.get_me()
            if me is None:
                res["error"] = "get_me None"
                return res
            await client(SendReactionRequest(peer=KONOHA_CH, msg_id=post_id,
                                            reaction=[ReactionEmoji(emoticon=emoji)]))
            res["ok"] = True
        except Exception as e:
            res["error"] = "%s: %s" % (type(e).__name__, str(e)[:150])
        finally:
            if client:
                try:
                    await client.disconnect()
                except Exception:
                    pass
        return res


async def comment_one(name, text, sem, post_id):
    from apicred import resolve as resolve_creds
    from telethon import TelegramClient
    res = {"account": name, "ok": False, "error": None}
    async with sem:
        client = None
        try:
            api_id, api_hash = resolve_creds(name)
            sess = session_copy(name)
            client = TelegramClient(sess, api_id, api_hash)
            await client.connect()
            me = await client.get_me()
            if me is None:
                res["error"] = "get_me None"
                return res
            await client.send_message(KONOHA_CH, text, comment_to=post_id)
            res["ok"] = True
        except Exception as e:
            res["error"] = "%s: %s" % (type(e).__name__, str(e)[:150])
        finally:
            if client:
                try:
                    await client.disconnect()
                except Exception:
                    pass
        await asyncio.sleep(1)
        return res


async def post_konoha_async():
    from apicred import resolve as resolve_creds
    from telethon import TelegramClient
    n = len(CAPTION)
    print(f"  Caption: {n} karakter (wajib 473-621)")
    assert 473 <= n <= 621, "caption %d di luar 473-621" % n
    api_id, api_hash = resolve_creds("Naruto")
    sess = session_copy("Naruto")
    client = TelegramClient(sess, api_id, api_hash)
    await client.connect()
    me = await client.get_me()
    assert me.id == 7590298679, me.id
    msg = await client.send_file(KONOHA_CH, PHOTO, caption=CAPTION)
    post_id = msg.id
    print(f"  {G}[✓] Konoha msg id: {post_id}{RESET}", flush=True)
    await client.disconnect()

    sem = asyncio.Semaphore(4)
    results = await asyncio.gather(*(react_one(nm, EMOJIS[i % len(EMOJIS)], sem, post_id)
                                     for i, nm in enumerate(FLEET)))
    ok = [r for r in results if r["ok"]]
    bad = [r for r in results if not r["ok"]]
    print(f"  REACTIONS: {len(ok)}/{len(FLEET)} ok", flush=True)
    for r in bad:
        print(f"  FAIL react {r['account']}: {r['error']}", flush=True)

    time.sleep(3)
    cres = await asyncio.gather(*(comment_one(nm, COMMENTS[i], sem, post_id)
                                  for i, nm in enumerate(COMMENT_NAMES)))
    cok = [r for r in cres if r["ok"]]
    cbad = [r for r in cres if not r["ok"]]
    print(f"  COMMENTS: {len(cok)}/{len(COMMENT_NAMES)} ok", flush=True)
    for r in cbad:
        print(f"  FAIL comment {r['account']}: {r['error']}", flush=True)

    summary = {"ran_at_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB"),
               "channel": KONOHA_CH, "msg_id": post_id,
               "caption_chars": n, "photo": PHOTO, "ref_link": REF_LINK,
               "reactions": {"total": len(FLEET), "ok": len(ok),
                             "failed_names": [r["account"] for r in bad]},
               "comments": {"total": len(COMMENT_NAMES), "ok": len(cok),
                            "failed_names": [r["account"] for r in cbad]},
               "reaction_results": results, "comment_results": cres}
    POST_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"  {G}[✓] Disimpan: {POST_JSON}{RESET}")
    return summary


def post_konoha():
    return asyncio.run(post_konoha_async())


# ---------------------------------------------------------------- laporan Markas
def laporan_markas():
    if not POST_JSON.exists():
        print(f"  {R}[!] Belum ada {POST_JSON} — jalankan menu [3] dulu.{RESET}")
        return
    post = json.loads(POST_JSON.read_text())
    fleet = json.loads(FLEET_JSON.read_text()) if FLEET_JSON.exists() else {"ok_count": 0, "total": 28}
    naruto = json.loads(NARUTO_JSON.read_text()) if NARUTO_JSON.exists() else {}
    isi_lines = [
        "",
        "🔴 INFO",
        "Mulle — early access",
        "waitlist web, kumpulin",
        "poin + sertifikat.",
        "Sumber: PAirdropsIO",
        "msg 1615855/1615857.",
        "Situs: poin TIDAK",
        "menjanjikan token",
        "atau nilai uang.",
        "",
        "☠️ PROBE NARUTO",
        "Wallet segar, sign-in",
        "SIWE tanpa gas/depo.",
        "Enrolled: 10 poin join",
        "+ 3 quiz = 13 poin.",
        "Rank #759, Member",
        "Member XXXXXXXX.",
        "Ref Naruto:",
        "?ref=KODE_REF_KAMU",
        "DI_SINI",
        "",
        "🟡 FLEET",
        "28/28 daftar pakai ref",
        "Naruto, tiap 13 poin.",
        "Referral: joined 28,",
        "qualified 0 — syarat",
        "X connect + follow,",
        "fleet tanpa X.",
        "Proxy #3 mati, jalan",
        "direct, UA + device",
        "acak per akun.",
        "",
        "🛡️ STATUS",
        "Konoha %s + reaksi %d +" % (post.get("msg_id"), post["reactions"]["ok"]),
        "komen %d. Payout BELUM" % post["comments"]["ok"],
        "TERBUKTI. Discover 10",
        "poin tertunda (butuh",
        "guided tour). Cron",
        "quiz harian 07:30 WIB.",
        "FB/X/WA/Discord SKIP",
        "(potensi rendah).",
    ]
    for ln in isi_lines:
        if len(ln) > 36:
            print(f"  {R}[!] Baris >36 karakter: {ln!r} ({len(ln)}){RESET}")
    isi_file = GARAPAN_DIR / "mulle_laporan_isi.txt"
    isi_file.write_text("\n".join(isi_lines), encoding="utf-8")
    print(f"  {Y}[*]{RESET} Kirim LAPORAN via markas_send.py (nomor otomatis)...")
    r = subprocess.run([sys.executable, "/root/hatake/markas/markas_send.py",
                        "--laporan", "--judul", "MULLE", "--file", str(isi_file)],
                       capture_output=True, text=True, timeout=300)
    print(r.stdout)
    if r.stderr:
        print(r.stderr)
    print(f"  {G}[✓] markas_send exit {r.returncode}{RESET}")


# ---------------------------------------------------------------- status + menu
def status():
    print()
    if NARUTO_JSON.exists():
        d = json.loads(NARUTO_JSON.read_text())
        print(f"  Naruto: enrolled={d.get('enrolled')} poin={d.get('points')} "
              f"rank={d.get('rank')} invite={d.get('inviteCode')}")
    if FLEET_JSON.exists():
        d = json.loads(FLEET_JSON.read_text())
        print(f"  Fleet: {d.get('ok_count')}/{d.get('total')} OK")
    if POST_JSON.exists():
        d = json.loads(POST_JSON.read_text())
        print(f"  Konoha: msg {d.get('msg_id')} reaksi "
              f"{d['reactions']['ok']}/{d['reactions']['total']} komen "
              f"{d['comments']['ok']}/{d['comments']['total']}")
    today = datetime.now(WIB).strftime("%Y%m%d")
    dp = LOG_DIR / f"mulle_daily_{today}.json"
    if dp.exists():
        d = json.loads(dp.read_text())
        print(f"  Quiz hari ini: {d.get('ok_count')}/{d.get('total')} OK, "
              f"total poin {d.get('total_points')}")
    print()


def main():
    if "--auto" in sys.argv:
        print("MULLE --auto: quiz harian semua akun")
        quiz_harian()
        return
    banner()
    while True:
        print(f"  {W}MENU MULLE ☠{RESET}")
        print(f"  {G}[1]{RESET} Status")
        print(f"  {G}[2]{RESET} Quiz harian semua akun")
        print(f"  {G}[3]{RESET} Post Konoha + reaksi + komen")
        print(f"  {G}[4]{RESET} Laporan Markas")
        print(f"  {G}[5]{RESET} Fleet signup (28 akun, ref Naruto)")
        print(f"  {R}[0]{RESET} Keluar")
        try:
            p = input(f"\n  {Y}Pilih:{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if p == "1":
            status()
        elif p == "2":
            quiz_harian()
        elif p == "3":
            post_konoha()
        elif p == "4":
            laporan_markas()
        elif p == "5":
            fleet_signup()
        elif p == "0":
            print(f"\n  {G}GOODBYE, MEMBER KONOHA ☠{RESET}")
            break
        else:
            print(f"  {R}Pilihan tidak dikenal.{RESET}")


if __name__ == "__main__":
    main()
