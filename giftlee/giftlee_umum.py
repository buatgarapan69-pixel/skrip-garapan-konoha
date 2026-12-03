#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GIFTLEE (@Giftleebot) — runner harian, 1 akun.
Mini App di https://giftlee.top.
WD 0,1 GRAM TERBUKTI LANDING (3 Des 2026).
Min WD live dari API: 0,1 GRAM (/api/market/config).
Free Case: POST /api/cases/free/verify-tasks -> POST /api/cases/free/spin {"count":1}
  (hadiah gift -> settle POST /api/cases/opens/{openId}/settle).
  SYARAT: subscribe 4 channel + share 3x + INVITE 1 TEMAN.
  PERINGATAN INVITE-GATE: tugas invite TIDAK menghitung referral
  (diuji 3 Des 2026: pendaftar baru lewat link referral TIDAK menaikkan
  inviteProgress). Spin Free Case baru terbuka kalau ada teman yang
  benar-benar daftar — jangan harap referral bot/akun kedua bisa lolos.
Daily Wheel: POST /api/daily-wheel/verify-tasks -> POST /api/daily-wheel/spin
  (butuh subscribe channel + 5 teman; sama-sama invite-gate).
API: Bearer initData + X-Telegram-Init-Data + Origin/Referer giftlee.top.
GRATIS saja: tanpa top-up/deposit. WD otomatis HANYA kalau saldo >= 0,1 GRAM
DAN wallet TON sudah terhubung (connect wallet dulu dari Mini App di HP).
SATU perintah: python3 giftlee_umum.py [--auto] (menu bernomor kalau tanpa argumen).
Cron saran: 1x/hari. Output JSON: giftlee_daily.json (di folder yang sama).
"""
import asyncio, hashlib, json, os, shutil, sys, time, uuid
import urllib.parse, urllib.request, urllib.error
from telethon import TelegramClient
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.types import InputBotAppShortName, InputUser
from telethon.errors import FloodWaitError

# ================= KONFIG — ISI DULU =================
API_ID = 0              # <-- isi: angka dari https://my.telegram.org/apps
API_HASH = ""           # <-- isi: string dari https://my.telegram.org/apps
SESSION_NAME = "utama"  # <-- nama file session Telethon kamu (tanpa .session)
MY_TG_ID = 0            # <-- isi: Telegram user ID kamu (angka)
# =====================================================

BASE = "https://giftlee.top"
BOT = "Giftleebot"
OUT = "giftlee_daily.json"
MIN_WD_GRAM = 0.1
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")


def device_id():
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "giftlee-" + SESSION_NAME))


class Api:
    def __init__(self, initdata):
        self.initdata = initdata

    def call(self, method, path, body=None):
        h = {"Authorization": "Bearer " + self.initdata,
             "X-Telegram-Init-Data": self.initdata,
             "Content-Type": "application/json", "User-Agent": UA,
             "Accept": "application/json",
             "X-Device-Id": device_id(), "Origin": BASE, "Referer": BASE + "/go/"}
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(BASE + path, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, json.loads(r.read().decode("utf-8", "ignore"))
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read().decode("utf-8", "ignore"))
            except Exception:
                return e.code, {"_raw": str(e)}
        except Exception as e:
            return 0, {"_error": repr(e)}


async def tele_phase(join_targets):
    """Ambil initData fresh via WebView; join channel tugas yang belum kelar."""
    if not API_ID or not API_HASH or not MY_TG_ID:
        raise RuntimeError("Isi dulu API_ID, API_HASH, dan MY_TG_ID di bagian KONFIG")
    src = SESSION_NAME if SESSION_NAME.endswith(".session") else SESSION_NAME + ".session"
    tmp = "/tmp/giftlee_pub.session"
    shutil.copy(src, tmp)
    client = TelegramClient(tmp.replace(".session", ""), int(API_ID), str(API_HASH))
    await client.connect()
    try:
        me = await client.get_me()
        assert me.id == int(MY_TG_ID), "MY_TG_ID salah: sesi ini %s" % me.id
        joins = {}
        for ch in (join_targets or []):
            try:
                ent = await client.get_entity(ch)
                await client(JoinChannelRequest(ent))
                joins[ch] = "joined"
            except FloodWaitError as e:
                joins[ch] = "FLOODWAIT_%ss" % e.seconds
                break
            except Exception as e:
                joins[ch] = "ERR_%s" % repr(e)[:120]
            await asyncio.sleep(3)
        bot = await client.get_entity(BOT)
        app = InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="app")
        r = await client(RequestAppWebViewRequest(peer=bot, app=app, platform="android"))
        frag = urllib.parse.urlparse(r.url).fragment
        q = urllib.parse.parse_qs(frag)
        initdata = (q.get("tgWebAppData") or [None])[0]
        return {"tg_id_ok": True, "username": me.username, "joins": joins,
                "initdata": initdata}
    finally:
        await client.disconnect()
        for suf in ("", "-journal"):
            try:
                os.remove(tmp + suf)
            except Exception:
                pass


def task_summary(vt_body):
    return [{"type": t.get("type"), "target": t.get("target"), "done": t.get("done"),
             "progress": t.get("inviteProgress")} for t in (vt_body or {}).get("tasks", [])]


def claim_api(api):
    """Free Case + Daily Wheel + WD-check via API. Return dict."""
    r = {}
    st, me = api.call("GET", "/api/me")
    r["me_status"] = st
    r["ref_code"] = (me or {}).get("referralCode")
    r["dw_next"] = (me or {}).get("dailyWheelNextAvailableAt")
    st, vt = api.call("POST", "/api/cases/free/verify-tasks", {})
    r["free_verify_status"] = st
    r["free_tasks"] = task_summary(vt)
    r["free_all_done"] = (vt or {}).get("user", {}).get("allTasksDone")
    r["free_next"] = (vt or {}).get("user", {}).get("nextAvailableAt")
    if r["free_all_done"]:
        st, b = api.call("POST", "/api/cases/free/spin", {"count": 1})
        r["free_spin"] = {"status": st, "body": b}
        if st == 200:
            try:
                for o in (b or {}).get("opens", []):
                    if o.get("kind") == "gift" and o.get("openId"):
                        sst, sb = api.call("POST", "/api/cases/opens/%s/settle" % o["openId"], {})
                        r["free_settle"] = {"openId": o["openId"], "status": sst, "body": sb}
                        break
            except Exception as e:
                r["free_settle_error"] = repr(e)[:200]
    st, dw = api.call("GET", "/api/daily-wheel")
    r["dw_config_status"] = st
    if st == 200:
        r["dw_user"] = (dw or {}).get("user")
        r["dw_tasks"] = [{"type": t.get("type"), "target": t.get("target"), "done": t.get("done")}
                         for t in (dw or {}).get("tasks", [])]
        can_spin = (dw or {}).get("user", {}).get("canSpin")
        r["dw_can_spin"] = can_spin
        st, vb = api.call("POST", "/api/daily-wheel/verify-tasks", {})
        r["dw_verify"] = {"status": st, "body": vb}
        if can_spin:
            st, sb = api.call("POST", "/api/daily-wheel/spin", {})
            r["dw_spin"] = {"status": st, "body": sb}
    st, cases = api.call("GET", "/api/cases")
    r["balanceGram_after"] = (cases or {}).get("balanceGram")
    r["balanceGp_after"] = (cases or {}).get("pointsBalanceGp")
    st, wallet = api.call("GET", "/api/market/wallet")
    r["wallet_balanceGram_after"] = (wallet or {}).get("balanceGram")
    r["wallet_connected_after"] = (wallet or {}).get("connectedAddress")
    try:
        bal = float(r.get("wallet_balanceGram_after") or 0)
    except Exception:
        bal = 0
    r["wd_eligible"] = bool(bal >= MIN_WD_GRAM and r.get("wallet_connected_after"))
    if r["wd_eligible"]:
        st, wb = api.call("POST", "/api/market/withdraw", {"amountGram": str(bal)})
        r["wd_attempt"] = {"status": st, "body": wb}
    return r


def claim():
    try:
        tele = asyncio.run(asyncio.wait_for(tele_phase([]), timeout=120))
    except Exception as e:
        print("SESI_ERROR:", repr(e)[:300])
        return
    if not tele.get("initdata"):
        print("initData kosong, berhenti.")
        return
    api = Api(tele["initdata"])
    try:
        st, vt = api.call("POST", "/api/cases/free/verify-tasks", {})
        missing = [t.get("target") for t in (vt or {}).get("tasks", [])
                   if t.get("type") == "subscribe_channel" and not t.get("done") and t.get("target")]
        if missing:
            print("Join channel tugas dulu:", missing)
            try:
                tele2 = asyncio.run(asyncio.wait_for(tele_phase(missing), timeout=180))
                print("Joins:", tele2.get("joins"))
                api = Api(tele2["initdata"])
            except Exception as e:
                print("Join error:", repr(e)[:200])
        d = claim_api(api)
        json.dump(d, open(OUT, "w"), indent=2, ensure_ascii=False, default=str)
        print("SAVED", OUT)
        print("STATUS OK free_spin:", (d.get("free_spin") or {}).get("status"),
              "dw_spin:", (d.get("dw_spin") or {}).get("status"),
              "bal:", d.get("wallet_balanceGram_after"),
              "wd:", d.get("wd_eligible"))
    except Exception as e:
        print("API_ERROR:", repr(e)[:300])


def status():
    try:
        tele = asyncio.run(asyncio.wait_for(tele_phase([]), timeout=120))
    except Exception as e:
        print("SESI_ERROR:", repr(e)[:300])
        return
    if not tele.get("initdata"):
        print("initData kosong, berhenti.")
        return
    api = Api(tele["initdata"])
    try:
        st, me = api.call("GET", "/api/me")
        st, vt = api.call("POST", "/api/cases/free/verify-tasks", {})
        st, cases = api.call("GET", "/api/cases")
        st, wallet = api.call("GET", "/api/market/wallet")
        print("ME status:", st, "dw_next:", (me or {}).get("dailyWheelNextAvailableAt"))
        print("Free tasks:", task_summary(vt))
        print("All done:", (vt or {}).get("user", {}).get("allTasksDone"),
              "next:", (vt or {}).get("user", {}).get("nextAvailableAt"))
        print("Balance GRAM:", (cases or {}).get("balanceGram"),
              "GP:", (cases or {}).get("pointsBalanceGp"))
        print("Wallet GRAM:", (wallet or {}).get("balanceGram"),
              "connected:", bool((wallet or {}).get("connectedAddress")))
    except Exception as e:
        print("API_ERROR:", repr(e)[:300])


def menu():
    while True:
        print("\n===== GIFTLEE — RUNNER HARIAN (1 akun) =====")
        print("1. Status (read-only)")
        print("2. Klaim (Free Case + Daily Wheel + WD kalau eligible)")
        print("0. Keluar")
        p = input("Pilih [1-2, 0]: ").strip()
        if p == "1":
            status()
        elif p == "2":
            claim()
        elif p == "0":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    if "--auto" in sys.argv:
        claim()
    else:
        menu()
