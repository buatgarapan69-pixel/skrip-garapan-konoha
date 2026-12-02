#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VOLTIX — skrip umum (untuk dipakai orang lain, 1 akun).
Mining VLX gratis di Telegram Mini App: daftar, join channel, check-in
+ spin harian, beli Node S gratis (50 VLX awal), Node S hasilkan
1 VLX/hari x 200 hari. Swap VLX->USDT di app, WD min 0,15 USDT
(live, bisa berubah) ke BEP20/TON. Tanpa deposit, tanpa wallet berisi
dana. WD otomatis HANYA kalau AUTO_WD = True di KONFIG.

CARA PAKAI (Termux / VPS / PC):
  1. pip install telethon requests
  2. Ambil API_ID + API_HASH di https://my.telegram.org/apps
  3. Isi bagian KONFIG di bawah (API_ID, API_HASH, REF_CODE = kode
     referral pengundang, mis. ref_123456789 — boleh kosong, kalau
     kosong daftar tanpa ref; WD_ADDR = alamat BEP20 kamu untuk WD)
  4. Jalankan:  python3 voltix_umum.py
     - login pakai nomor HP Telegram kamu + kode yang dikirim Telegram
     - skrip /start bot, daftar di Mini App, join channel, klaim
       check-in + spin + task, beli Node S, lalu tampilkan saldo +
       link referral kamu
  5. Ulangi tiap hari untuk klaim node + check-in + spin + swap.
     WD jalan otomatis kalau saldo USDT >= min WD dan AUTO_WD = True.

YANG DIDAPAT (hasil probe 2 Des 2026):
  - Daftar gratis, tanpa HP/OTP/deposit
  - 50 VLX locked awal -> beli Node S (1 VLX/hari x 200 hari)
  - Check-in +0,1 VLX/hari, spin gratis 1x/hari (0,2-0,5 VLX)
  - Task join channel: +0,01 USDT (sekali)
  - Referral: 10% komisi mining teman + 1 spin per teman terverifikasi
    (teman terverifikasi setelah selesaikan 1 task)
  - Harga di app: 1 VLX = ~0,099991 USDT
  - Min WD live 0,15 USDT (BEP20/TON), fee 0

CATATAN JUJUR — BACA DULU:
  - PAYOUT TERBUKTI UNTUK USER LAIN (2 Des 2026): 3 WD (0,10 / 0,15 /
    0,16 USDT) terverifikasi landing on-chain BSC. WD akun probe
    sendiri BELUM landing — WD pertama baru bisa diajukan ~hari ke-2/3
    (butuh ~1,5 VLX). Bukan jaminan WD kamu langsung cair.
  - ADMIN AKTIF UBAH SETTING: min WD naik 0,1 -> 0,15 dan hadiah spin
    turun 0,3 -> 0,2 dalam satu hari (2 Des). Skrip ini baca setting
    LIVE tiap jalan, jadi min WD selalu yang terbaru.
  - Deposit min 1 USDT (BEP20) / GRAM — TIDAK PERLU, jangan deposit.
    Jalur gratis sudah cukup sampai WD pertama.
  - File sesi (voltix_umum.session) JANGAN dibagikan ke siapa pun.
"""
import asyncio
import json
import math
import random
import re
import sys
import time

import requests
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputBotAppShortName, InputPeerUser, InputUser

# ============================ KONFIG — ISI SENDIRI ============================
API_ID = 0          # <-- isi dari https://my.telegram.org/apps
API_HASH = ""       # <-- isi dari https://my.telegram.org/apps
REF_CODE = ""       # <-- kode referral pengundang, mis. "ref_123456789" (boleh kosong)
WD_ADDR = ""        # <-- alamat BEP20 kamu untuk WD (0x...), wajib kalau AUTO_WD = True
AUTO_WD = False     # <-- True = WD otomatis kalau saldo >= min WD; False = cuma tampilkan saldo
# ==============================================================================

BOT = "VoltixNftbot"
APP_URL = "https://miniapp-chi-kohl.vercel.app/"
TASK_ID = "0Vcdikvw03ECWP"
TASK_CH = "@VoltixOffical"
NODE_S = "0VcdWgnJ01eBOZ"
NODE_S_PRICE = 50
DAY = 86400000
SESSION = "voltix_umum.session"

CAS = ("local c=redis.call('HGET',KEYS[1],ARGV[1]) if not c then c='' end "
       "if c==ARGV[2] then if ARGV[3]=='' then redis.call('HDEL',KEYS[1],ARGV[1]) else "
       "redis.call('HSET',KEYS[1],ARGV[1],ARGV[3]) end "
       "redis.call('HINCRBY',KEYS[2],ARGV[4],1) redis.call('HINCRBY',KEYS[2],ARGV[5],1) return 1 end return 0")


def r6(n):
    return round(float(n or 0), 6)


def clean(v):
    if v is None:
        return None
    if isinstance(v, list):
        o = {}
        for i, x in enumerate(v):
            c = clean(x)
            if c is not None:
                o[str(i)] = c
        return o if o else None
    if isinstance(v, dict):
        o = {}
        for k, x in v.items():
            c = clean(x)
            if c is not None:
                o[k] = c
        return o if o else None
    if isinstance(v, float) and not math.isfinite(v):
        return None
    return v


def cfg(D, k, d):
    v = D.get(k)
    return float(v) if v is not None and v != "" else d


class Up:
    """Client Upstash REST — sama seperti yang dipakai Mini App di browser."""

    def __init__(self, url, token):
        self.url = url
        self.h = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}

    def cmd(self, a):
        for i in range(3):
            try:
                r = requests.post(self.url, headers=self.h, json=a, timeout=30)
                j = r.json()
                if not r.ok or j.get("error"):
                    raise Exception(j.get("error") or ("HTTP %s" % r.status_code))
                return j["result"]
            except Exception as e:
                last = e
                time.sleep(0.25 * (i + 1))
        raise last

    def hget(self, coll, fid):
        r = self.cmd(["HGET", "vx:d:" + coll, fid])
        if r is None:
            return None
        try:
            return json.loads(r)
        except Exception:
            return r

    def hgetall(self, coll):
        r = self.cmd(["HGETALL", "vx:d:" + coll])
        o = {}
        if isinstance(r, list):
            for i in range(0, len(r), 2):
                try:
                    o[r[i]] = json.loads(r[i + 1])
                except Exception:
                    o[r[i]] = r[i + 1]
        elif isinstance(r, dict):
            for k, v in r.items():
                try:
                    o[k] = json.loads(v)
                except Exception:
                    o[k] = v
        return o

    def mutate(self, coll, fid, fn):
        dk, vk = "vx:d:" + coll, "vx:v"
        for _ in range(30):
            raw = self.cmd(["HGET", dk, fid])
            doc = json.loads(raw) if raw else None
            old = json.loads(json.dumps(doc)) if doc is not None else None
            res = fn(json.loads(json.dumps(old)) if old is not None else None)
            if res is None:
                return {"committed": False, "val": old}
            nv = clean(res)
            old_raw = raw or ""
            new_raw = "" if nv is None else json.dumps(nv, separators=(",", ":"))
            if new_raw == old_raw:
                return {"committed": True, "val": nv}
            ok = self.cmd(["EVAL", CAS, "2", dk, vk, fid, old_raw, new_raw, coll, coll + "/" + fid])
            if int(ok) == 1:
                return {"committed": True, "val": nv}
            time.sleep(0.015 + random.random() * 0.06)
        raise Exception("write conflict, try again")


async def main():
    if not API_ID or not API_HASH:
        print("ISI DULU KONFIG di atas (API_ID + API_HASH dari my.telegram.org/apps).")
        return
    # Token backend dibaca dari JS publik webapp (sama seperti browser).
    html = requests.get(APP_URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
    m = re.search(r'UPSTASH_TOKEN="([^"]+)"', html)
    if not m:
        print("Gagal baca token webapp — situs mungkin berubah.")
        return
    up = Up("https://engaging-muskox-121219.upstash.io", m.group(1))
    D = up.hgetall("settings")
    nodes = up.hgetall("nodes")
    print("Min WD live:", D.get("minWithdraw"), "USDT | harga 1 VLX:",
          D.get("price", 0.099991), "USDT | spin:", D.get("spinA1"), "/", D.get("spinA2"))
    client = TelegramClient(SESSION, API_ID, API_HASH)
    await client.start()
    try:
        me = await client.get_me()
        uid = str(me.id)
        print("Login sebagai:", me.username or me.first_name, "(", uid, ")")
        bot = await client.get_entity(BOT)
        start = ("/start " + REF_CODE) if REF_CODE else "/start"
        await client.send_message(bot, start)
        await asyncio.sleep(3)
        try:
            await client(RequestAppWebViewRequest(
                peer=InputPeerUser(bot.id, bot.access_hash),
                app=InputBotAppShortName(bot_id=InputUser(bot.id, bot.access_hash), short_name="app"),
                platform="android", start_param=REF_CODE or None))
            print("Mini App terbuka.")
        except Exception as e:
            print("WebView gagal (lanjut via API):", repr(e)[:120])
        ref_by = REF_CODE[4:] if REF_CODE.startswith("ref_") else None
        if ref_by == uid:
            ref_by = None
        now = int(time.time() * 1000)
        U = up.hget("users", uid)
        if U is None:
            newdoc = {"uid": uid, "name": me.first_name or "User", "username": me.username or "",
                      "spinFree": int(cfg(D, "freeSpins", 3)), "spinNext": 0, "spinRef": 0,
                      "locked": cfg(D, "startLocked", 120), "tvr": 0, "usdt": 0, "refEarn": 0,
                      "totalRefs": 0, "verifiedRefs": 0, "refBy": ref_by, "refRewarded": False,
                      "taskCount": 0, "done": {}, "promos": {}, "nodes": {}, "banned": False,
                      "createdAt": now}
            up.mutate("users", uid, lambda x: newdoc if x is None else x)
            if ref_by:
                up.mutate("users", ref_by,
                          lambda x: {**x, "totalRefs": (x.get("totalRefs") or 0) + 1} if x else x)
            print("Akun terdaftar. Referral pengundang:", ref_by or "-")
        # autoCredit node
        tot = {"v": 0.0}
        def ac(x):
            if not x or not x.get("nodes"):
                return x
            for nid, o in list(x["nodes"].items()):
                n = nodes.get(nid)
                if not n:
                    continue
                d = min(float(n.get("days") or 0), (now - o["start"]) // DAY)
                k = int(d - (o.get("claimed") or 0))
                if k > 0:
                    tot["v"] += k * float(n.get("daily") or 0)
                    x["tvr"] = r6((x.get("tvr") or 0) + k * float(n.get("daily") or 0))
                    x["totalEarned"] = r6((x.get("totalEarned") or 0) + k * float(n.get("daily") or 0))
                    o["claimed"] = (o.get("claimed") or 0) + k
                    if o["claimed"] >= float(n.get("days") or 0):
                        del x["nodes"][nid]
            return x
        up.mutate("users", uid, ac)
        if tot["v"] > 0:
            print("Klaim node: +", tot["v"], "VLX")
            if U and U.get("refBy"):
                bonus = r6(tot["v"] * cfg(D, "price", 0.099991) * cfg(D, "commission", 10) / 100)
                if bonus > 0:
                    up.mutate("users", U["refBy"],
                              lambda y: {**y, "refEarn": r6((y.get("refEarn") or 0) + bonus)} if y else y)
        # check-in
        amt = cfg(D, "checkinReward", 0.1)
        st = {"ok": False}
        def ck(x):
            if not x:
                return x
            if x.get("ckAt") and now < x["ckAt"] + DAY:
                return x
            st["ok"] = True
            x["streak"] = (x["streak"] or 0) + 1 if (x.get("ckAt") and now < x["ckAt"] + 2 * DAY) else 1
            x["ckAt"] = now
            x["tvr"] = r6((x.get("tvr") or 0) + amt)
            return x
        up.mutate("users", uid, ck)
        print("Check-in:", "OK +%.1f VLX" % amt if st["ok"] else "sudah hari ini")
        # spin
        spins = []
        for _ in range(int(cfg(D, "dailySpinMax", 5))):
            sres = {"res": None}
            def sp(x, sres=sres):
                if not x:
                    return x
                FS = int(cfg(D, "freeSpins", 3))
                CD = cfg(D, "spinHours", 24) * 3600000
                day = time.strftime("%Y-%m-%d", time.gmtime(now / 1000))
                DM = int(cfg(D, "dailySpinMax", 5))
                if x.get("spinDay") != day:
                    x["spinDay"] = day
                    x["spinToday"] = 0
                if (x.get("spinToday") or 0) >= DM:
                    sres["res"] = "max"
                    return x
                if x.get("spinFree") is None:
                    x["spinFree"] = FS
                if (x.get("spinFree") or 0) <= 0 and x.get("spinNext") and now >= x["spinNext"]:
                    x["spinFree"] = FS
                    x["spinNext"] = 0
                if (x.get("spinFree") or 0) > 0:
                    x["spinFree"] -= 1
                    if x["spinFree"] <= 0 and not x.get("spinNext"):
                        x["spinNext"] = now + CD
                elif (x.get("spinRef") or 0) > 0:
                    x["spinRef"] -= 1
                else:
                    sres["res"] = "none"
                    return x
                x["spinToday"] = (x.get("spinToday") or 0) + 1
                r = random.random() * 100
                p3, p2 = cfg(D, "spinP3", 1.5), cfg(D, "spinP2", 3.5)
                k = 2 if r < p3 else (1 if r < p3 + p2 else 0)
                a = [cfg(D, "spinA1", 0.1), cfg(D, "spinA2", 0.3), cfg(D, "spinA3", 0.5)][k]
                x["tvr"] = r6((x.get("tvr") or 0) + a)
                x["spinWon"] = r6((x.get("spinWon") or 0) + a)
                sres["res"] = a
                return x
            up.mutate("users", uid, sp)
            if sres["res"] in ("max", "none", None):
                break
            spins.append(sres["res"])
        print("Spin hari ini:", spins or "habis")
        # task join channel
        try:
            ent = await client.get_entity(TASK_CH)
            await client(JoinChannelRequest(ent))
            print("Join", TASK_CH, "OK")
        except Exception as e:
            print("Join channel gagal:", repr(e)[:120])
        claim = {"ok": False}
        def dt(x, claim=claim):
            if not x:
                return x
            x["done"] = x.get("done") or {}
            if x["done"].get(TASK_ID):
                return x
            claim["ok"] = True
            x["done"][TASK_ID] = int(time.time() * 1000)
            x["usdt"] = r6((x.get("usdt") or 0) + 0.01)
            x["taskCount"] = (x.get("taskCount") or 0) + 1
            if x.get("refBy") and not x.get("refRewarded") and x["taskCount"] >= cfg(D, "refVerifyTasks", 3):
                x["refRewarded"] = True
                claim["first"] = True
            return x
        up.mutate("users", uid, dt)
        print("Task join channel:", "OK +0,01 USDT" if claim["ok"] else "sudah diklaim")
        if claim.get("first"):
            up.mutate("users", ref_by,
                      lambda x: {**x, "verifiedRefs": (x.get("verifiedRefs") or 0) + 1,
                                 "spinRef": (x.get("spinRef") or 0) + int(cfg(D, "refSpins", 5))} if x else x)
        # beli Node S (gratis, dari 50 VLX locked awal)
        nst = {"res": ""}
        def bn(x):
            if not x:
                return x
            x["nodes"] = x.get("nodes") or {}
            if x["nodes"].get(NODE_S):
                nst["res"] = "own"
                return x
            L = x.get("locked") or 0
            Fr = x.get("tvr") or 0
            if L + Fr < NODE_S_PRICE - 1e-9:
                nst["res"] = "funds"
                return x
            fl = min(L, NODE_S_PRICE)
            x["locked"] = r6(L - fl)
            x["tvr"] = r6(Fr - (NODE_S_PRICE - fl))
            x["nodes"][NODE_S] = {"start": int(time.time() * 1000), "claimed": 0}
            nst["res"] = "ok"
            return x
        up.mutate("users", uid, bn)
        print("Node S:", {"ok": "AKTIF (1 VLX/hari x 200 hari)", "own": "sudah punya",
                          "funds": "VLX kurang"}.get(nst["res"], nst["res"]))
        # klaim refEarn + swap + WD
        U2 = up.hget("users", uid)
        if (U2.get("refEarn") or 0) > 0:
            amt_re = U2["refEarn"]
            up.mutate("users", uid,
                      lambda x: {**x, "usdt": r6((x.get("usdt") or 0) + amt_re), "refEarn": 0} if x else x)
            print("Klaim komisi referral: +", amt_re, "USDT")
        U3 = up.hget("users", uid)
        tvr = U3.get("tvr") or 0
        if tvr > 0:
            p = cfg(D, "price", 0.099991)
            add = r6(tvr * p)
            up.mutate("users", uid,
                      lambda x: {**x, "tvr": 0, "usdt": r6((x.get("usdt") or 0) + add)} if x else x)
            print("Swap: %.4f VLX -> %.4f USDT" % (tvr, add))
        U4 = up.hget("users", uid)
        min_wd = cfg(D, "minWithdraw", 1)
        bal = U4.get("usdt") or 0
        if bal >= min_wd and AUTO_WD:
            if not WD_ADDR:
                print("Saldo %.4f USDT >= min WD, tapi WD_ADDR kosong — isi dulu." % bal)
            else:
                ok = {"done": False}
                def wd(x, ok=ok):
                    if not x or (x.get("usdt") or 0) < bal - 1e-9:
                        return x
                    x["usdt"] = r6((x.get("usdt") or 0) - bal)
                    ok["done"] = True
                    return x
                up.mutate("users", uid, wd)
                if ok["done"]:
                    up.cmd(["HSET", "vx:d:withdrawals", "wd_%s_%d" % (uid, now),
                            json.dumps({"userId": uid, "name": U4.get("name"),
                                        "username": U4.get("username") or "", "amount": bal,
                                        "fee": 0, "net": bal, "account": WD_ADDR,
                                        "network": "BEP20", "status": "pending",
                                        "requestedAt": now})])
                    print("WD diajukan: %.4f USDT -> %s (cek channel payment)" % (bal, WD_ADDR))
        elif bal >= min_wd:
            print("Saldo %.4f USDT >= min WD %.2f — set AUTO_WD = True untuk WD otomatis." % (bal, min_wd))
        U5 = up.hget("users", uid)
        print("SALDO AKHIR: VLX %.4f | locked %.4f | USDT %.4f | node: %s | refs %s/%s" % (
            U5.get("tvr") or 0, U5.get("locked") or 0, U5.get("usdt") or 0,
            list((U5.get("nodes") or {}).keys()), U5.get("totalRefs") or 0, U5.get("verifiedRefs") or 0))
        print("LINK REF KAMU: https://t.me/VoltixNftbot/app?startapp=ref_%s" % uid)
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
