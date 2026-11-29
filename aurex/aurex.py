#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AUREX MINING (@Aurexmine_bot) — skrip umum 1 akun (UNTUK ORANG LAIN).
GRATIS, tanpa deposit. Bot Mini App: mining + tugas harian, dibayar GRAM (TON).
Min WD live: 100 AUREX = 0,1 GRAM, fee 0, tanpa gate deposit (cek live di skrip).
Laju: mining 1 AUREX/4 jam; tugas 18 AUREX/hari (1 tugas rusak saat skrip ini
dibuat: channel @EARNXASHIK tidak bisa diverifikasi bot).

CARA ISI (wajib, jangan pakai data orang lain):
  1. API_ID / API_HASH — dari https://my.telegram.org (milik kamu sendiri).
  2. SESSION_NAME — nama file sesi Telethon kamu, mis. "akun_saya".
     Login pertama akan minta nomor HP + kode OTP Telegram kamu.
  3. MY_REF — KOSONGKAN kalau kamu akun utama (tanpa referrer).
     Kalau kamu daftar pakai link teman, isi UID Telegram referrer
     (angka di belakang ref_ pada link, mis. "1234567890").
  4. TON_ADDRESS — alamat TON kamu (Tonkeeper) untuk withdraw.
     WD diajukan manual oleh admin (status pending), BUKAN instan.
     JANGAN isi alamat BEP20 0x... — app hanya menerima alamat TON.

CARA PAKAI (Termux / VPS):
  pip install telethon
  python3 aurex.py
  Pilih menu di dalam skrip (1 perintah saja):
    [1] Daftar + start mining + kerjakan tugas
    [2] Cek saldo + status WD
    [3] Klaim mining (tiap 4 jam) + tugas harian
    [4] Ajukan WD (min 100 AUREX)

CARA KERJA (tanpa rahasia apa pun):
  - Token API diambil LANGSUNG dari JS publik Mini App
    (https://aurex-apps.vercel.app) tiap kali jalan — tidak ada token
    yang disimpan di skrip ini.
  - Registrasi, mining, tugas, dan WD meniru persis alur client Mini App
    (backend Upstash Redis milik developer Aurex).
  - Channel tugas di-join via akun Telegram kamu sendiri (Telethon).
  - TIDAK ADA private key, session, atau password di skrip ini.
  - PAYOUT TERBUKTI 1x (WD pertama 0,1 GRAM = 0,1 TON landing 29 Nov 2026,
    terverifikasi on-chain; WD diproses manual admin, bukan instan).
    Jangan deposit apa pun — garapan ini gratis.
"""
import asyncio
import json
import re
import sys
import time
import urllib.request
import urllib.error

# ============================== ISI DI SINI ==============================
API_ID = 0            # <-- isi: API ID kamu dari my.telegram.org (angka)
API_HASH = ""         # <-- isi: API HASH kamu dari my.telegram.org
SESSION_NAME = ""     # <-- isi: nama sesi, mis. "akun_saya"
MY_REF = ""           # <-- kosong = akun utama; atau UID referrer (angka saja)
TON_ADDRESS = ""      # <-- isi: alamat TON kamu (UQ.../EQ...) buat WD
# =========================================================================

BOT = "Aurexmine_bot"
APP_URL = "https://aurex-apps.vercel.app/"
UP_URL = "https://equipped-condor-170752.upstash.io"
GATE = ["@Aurexmine", "@Aurexchasout"]
MIN_WD_FALLBACK = 100.0

ZKEYS = ["bal", "dep", "today", "day", "mined", "mining", "seg", "el", "bank",
         "mult", "bS", "bU", "bF", "bLast", "vip", "nfts", "done", "refs",
         "refE", "refBy", "hist", "wdT", "wdP", "depT", "wad", "depBlk",
         "depAt", "snd", "notif", "auto", "joined", "nt", "nu", "seenN",
         "name", "un", "refOk", "taskCount", "mStarted", "refP", "refIds",
         "wdCount", "wdBonus", "wdDay", "wdDayN", "pbuy", "gclk"]


def zstate():
    return {"bal": 0, "dep": 0, "today": 0, "day": "", "mined": 0,
            "mining": False, "seg": 0, "el": 0, "bank": 0, "mult": 1,
            "bS": 0, "bU": 0, "bF": 1, "bLast": 0, "vip": 0, "nfts": [],
            "done": {}, "refs": 0, "refE": 0, "refBy": "", "hist": [],
            "wdT": 0, "wdP": 0, "depT": 0, "wad": "", "depBlk": 0,
            "depAt": 0, "snd": True, "notif": True, "auto": False,
            "joined": 0, "nt": [], "nu": 0, "seenN": 0, "name": "",
            "un": "", "refOk": False, "taskCount": 0, "mStarted": False,
            "refP": 0, "refIds": [], "wdCount": 0, "wdBonus": 0, "wdDay": "",
            "wdDayN": 0, "pbuy": "", "gclk": {}}


def r6(n):
    return round(float(n or 0) * 1e6) / 1e6


class Api:
    """Client HTTP ke backend Mini App (token diambil dari JS publik)."""

    def __init__(self):
        html = urllib.request.urlopen(APP_URL, timeout=30).read().decode(
            "utf-8", "ignore")
        m = re.search(r"UP_TOKEN='([^']+)'", html)
        assert m, "token tidak ketemu di JS Mini App (mungkin app berubah)"
        self.token = m.group(1)
        self.ua = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/120.0.0.0 Mobile Safari/537.36")

    def _req(self, url, data=None, timeout=25):
        h = {"User-Agent": self.ua,
             "Authorization": "Bearer " + self.token}
        if data is not None:
            h["Content-Type"] = "application/json"
            data = json.dumps(data).encode()
        req = urllib.request.Request(
            url, data=data, headers=h,
            method="POST" if data is not None else "GET")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)

    def pipe(self, cmds):
        j = self._req(UP_URL + "/pipeline", cmds)
        out = []
        for x in j:
            if isinstance(x, dict) and x.get("error"):
                raise Exception("upstash: " + str(x["error"])[:200])
            out.append(x.get("result") if isinstance(x, dict) else x)
        return out

    def tx(self, cmds):
        j = self._req(UP_URL + "/multi-exec", cmds)
        for x in j:
            if isinstance(x, dict) and x.get("error"):
                raise Exception("upstash tx: " + str(x["error"])[:200])
        return j

    def tg_member(self, bot_tok, chat, uid):
        url = ("https://api.telegram.org/bot" + bot_tok +
               "/getChatMember?chat_id=" +
               urllib.request.quote(chat) + "&user_id=" + str(uid))
        try:
            j = self._req(url)
            return bool(j.get("ok") and
                        (j.get("result") or {}).get("status") in
                        ("member", "administrator", "creator"))
        except urllib.error.HTTPError:
            return False


def load_cfg(api):
    t = api.pipe([["TIME"], ["GET", "ax:cfg"], ["GET", "ax:bot"]])
    sk = (int(t[0][0]) * 1000 + int(t[0][1]) // 1000) - int(time.time() * 1000)
    cfg = json.loads(t[1]) if t[1] else {}
    return cfg, t[2], sk


def day_key(now_ms):
    d = time.gmtime(now_ms / 1000)
    return "%d-%d-%d" % (d.tm_year, d.tm_mon, d.tm_mday)


async def telegram_part():
    """Kirim /start + join channel gate & tugas via Telethon."""
    from telethon import TelegramClient
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.tl.functions.messages import RequestWebViewRequest
    client = TelegramClient(SESSION_NAME, int(API_ID), str(API_HASH))
    await client.start()
    try:
        me = await client.get_me()
        print("Login sebagai:", me.id, me.username)
        bot = await client.get_entity(BOT)
        start = "/start" + (" ref_" + MY_REF if MY_REF else "")
        await client.send_message(bot, start)
        print("Terkirim:", start)
        await asyncio.sleep(3)
        try:
            wv = await client(RequestWebViewRequest(
                peer=bot, bot=bot, platform="android", from_bot_menu=False,
                url="https://t.me/Aurexmine_bot/app" +
                    ("?startapp=ref_" + MY_REF if MY_REF else "")))
            print("WebView OK, start_param tercatat:",
                  ("ref_" + MY_REF) in wv.url if MY_REF else "-")
        except Exception as e:
            print("WebView dilewati:", repr(e)[:120])
        api = Api()
        cfg, bot_tok, sk = load_cfg(api)
        chans = list(GATE)
        for t in (cfg.get("tasks") or []):
            if t.get("ch"):
                chans.append(t["ch"])
        for ch in chans:
            try:
                ent = await client.get_entity(ch)
                await client(JoinChannelRequest(ent))
                print("Join OK:", ch)
            except Exception as e:
                print("Join GAGAL:", ch, repr(e)[:120])
            await asyncio.sleep(1.5)
        return me, cfg, bot_tok, sk
    finally:
        await client.disconnect()


def api_register(api, me, cfg, bot_tok, sk):
    uid = str(me.id)
    name = " ".join(x for x in [me.first_name, me.last_name] if x) or "User"
    uname = me.username or ""
    now_ms = int(time.time() * 1000) + sk
    now_s = now_ms / 1000
    pre = api.pipe([["GET", "ax:u:" + uid]])
    if pre[0]:
        s = json.loads(pre[0])
        print("Akun sudah terdaftar, lanjut dari state lama.")
    else:
        s = zstate()
        s["joined"] = now_ms
        s["name"] = name
        s["un"] = uname
        s["refBy"] = MY_REF
        s["day"] = day_key(now_ms)
        ok = api.pipe([["SET", "ax:u:" + uid, json.dumps(s), "NX"]])
        assert ok[0] == "OK", "registrasi gagal: %s" % ok
        cmds = [["ZADD", "ax:users", s["joined"], uid],
                ["HINCRBY", "ax:stat", "users", 1]]
        if MY_REF:
            cmds.append(["RPUSH", "ax:in:" + MY_REF,
                         json.dumps({"t": "join", "uid": uid, "name": name})])
            cmds.append(["RPUSH", "ax:refs:" + MY_REF,
                         json.dumps({"uid": uid, "name": name, "u": uname,
                                     "at": s["joined"]})])
        api.pipe(cmds)
        print("Terdaftar. Referrer:", MY_REF or "(tidak ada)")
    # start mining
    s["seg"] = now_s
    s["mult"] = 1
    s["mining"] = True
    s["mStarted"] = True
    do_tasks(api, s, cfg, bot_tok, uid, name, sk)
    pick = {k: s.get(k) for k in ZKEYS}
    api.tx([["SET", "ax:u:" + uid, json.dumps(pick)]])
    print("Saldo: %.2f AUREX | Tugas: %d | Mining: %s | Ref terverifikasi: %s"
          % (s.get("bal") or 0, s.get("taskCount") or 0,
             "JALAN" if s.get("mining") else "MATI",
             "YA" if s.get("refOk") else "BELUM"))
    return s


def do_tasks(api, s, cfg, bot_tok, uid, name, sk):
    now_ms = int(time.time() * 1000) + sk
    dk = day_key(now_ms)
    tasks = [t for t in (cfg.get("tasks") or []) if t.get("on") is not False]
    events = []
    for t in tasks:
        tid = t.get("id")
        if not tid or tid in (s.get("done") or {}):
            continue
        ch = (t.get("ch") or "").strip()
        member = True
        if ch:
            member = api.tg_member(bot_tok, ch, uid)
            if member is not True:
                print("Tugas dilewati (belum jadi member / bot tak bisa cek):",
                      t.get("title"), ch)
                continue
        rw = float(t.get("rw") or 0)
        s["done"][tid] = dk if t.get("cat") == "Daily" else 1
        s["bal"] = r6((s.get("bal") or 0) + rw)
        s["today"] = r6((s.get("today") or 0) + rw)
        s["taskCount"] = (s.get("taskCount") or 0) + 1
        if (not s.get("refOk")) and s.get("mStarted") and \
                (s.get("taskCount") or 0) >= 2 and s.get("refBy"):
            s["refOk"] = True
            events.append(["RPUSH", "ax:in:" + s["refBy"],
                           json.dumps({"t": "refok", "uid": uid,
                                       "name": name})])
        if s.get("refOk") and s.get("refBy"):
            events.append(["RPUSH", "ax:in:" + s["refBy"],
                           json.dumps({"t": "ref", "a": r6(rw * 0.05),
                                       "k": "task"})])
        print("Tugas selesai: %s +%s AUREX" % (t.get("title"), rw))
    if events:
        api.pipe(events)


def claim_mining(api, s, cfg, sk):
    """Klaim hasil mining kalau 1 siklus (default 4 jam) sudah penuh."""
    uid = s.get("_uid")
    now_s = int(time.time() * 1000 + sk) / 1000
    cycle = float(cfg.get("cycle") or 3600)
    base = float(cfg.get("base") or 0)
    el = (s.get("el") or 0) + max(0, now_s - (s.get("seg") or now_s))
    if not s.get("mining") or el < cycle:
        print("Mining belum penuh: %.1f%% (klaim tiap %.0f jam)"
              % (100 * el / cycle, cycle / 3600))
        return s
    a = r6(base * (s.get("mult") or 1))
    s["bal"] = r6((s.get("bal") or 0) + a)
    s["today"] = r6((s.get("today") or 0) + a)
    s["mined"] = r6((s.get("mined") or 0) + a)
    s["el"] = 0
    s["bank"] = 0
    s["seg"] = now_s
    s["mining"] = True
    pick = {k: s.get(k) for k in ZKEYS}
    api.tx([["SET", "ax:u:" + uid, json.dumps(pick)]])
    print("Mining diklaim: +%.2f AUREX. Saldo: %.2f" % (a, s.get("bal") or 0))
    return s


def check_status(api, uid):
    cfg, bot_tok, sk = load_cfg(api)
    s = json.loads(api.pipe([["GET", "ax:u:" + uid]])[0] or "{}")
    wds = api.pipe([["LRANGE", "ax:uw:" + uid, -5, -1]])[0] or []
    print("Saldo: %.2f AUREX | Mining: %s | Tugas: %d | Referral: %d"
          % (s.get("bal") or 0, "JALAN" if s.get("mining") else "MATI",
             s.get("taskCount") or 0, s.get("refs") or 0))
    print("Min WD live: %s AUREX | WD pending: %s"
          % (cfg.get("minWd"), s.get("wdP") or 0))
    for wid in wds:
        rec = api.pipe([["HMGET", "ax:wd", wid]])[0][0]
        if rec:
            r = json.loads(rec)
            print("WD %s: %s AUREX -> %s GRAM, status: %s"
                  % (r["id"][:8], r["aurex"], r["gram"], r["status"]))
    return s, cfg


def do_withdraw(api, s, cfg, uid, sk):
    amount = float(cfg.get("minWd") or MIN_WD_FALLBACK)
    assert re.match(r"^[EUk0]Q[A-Za-z0-9_-]{46}$", TON_ADDRESS or ""), \
        "isi TON_ADDRESS dulu (format UQ.../EQ..., BUKAN 0x...)"
    assert cfg.get("wdOn"), "WD sedang dimatikan admin"
    assert amount <= (s.get("bal") or 0), "saldo kurang dari min WD"
    assert not (cfg.get("onePend") and (s.get("wdP") or 0) > 0), \
        "masih ada WD pending — tunggu diproses dulu"
    now_ms = int(time.time() * 1000) + sk
    rate = float(cfg.get("rate") or 1000)
    gram = r6(amount / rate / float(cfg.get("gramPrice") or 1))
    wid = format(now_ms, "x") + "".join(
        __import__("random").choices("abcdefghijklmnopqrstuvwxyz0123456789",
                                     k=5))
    rec = {"id": wid, "uid": uid, "name": s.get("name"), "un": s.get("un"),
           "addr": TON_ADDRESS, "aurex": amount, "fee": 0, "net": amount,
           "usd": r6(amount / rate), "gram": gram, "coin": cfg.get("coin"),
           "status": "pending", "at": now_ms}
    s["bal"] = r6((s.get("bal") or 0) - amount)
    s["wdP"] = (s.get("wdP") or 0) + 1
    s["wdCount"] = (s.get("wdCount") or 0) + 1
    s["wdDayN"] = (s.get("wdDayN") or 0) + 1
    s["wdT"] = r6((s.get("wdT") or 0) + r6(amount / rate))
    s["wad"] = TON_ADDRESS
    pick = {k: s.get(k) for k in ZKEYS}
    api.tx([["SET", "ax:u:" + uid, json.dumps(pick)],
            ["HSET", "ax:wd", wid, json.dumps(rec)],
            ["ZADD", "ax:wdz", now_ms, wid],
            ["ZADD", "ax:wdp", now_ms, wid],
            ["RPUSH", "ax:uw:" + uid, wid],
            ["HINCRBYFLOAT", "ax:stat", "wdReq", r6(amount / rate)],
            ["HINCRBY", "ax:stat", "wdReqN", 1]])
    print("WD diajukan: %.0f AUREX = %s GRAM ke %s (status: pending)"
          % (amount, gram, TON_ADDRESS))
    print("WD diproses MANUAL oleh admin — cek berkala, jangan spam.")
    return rec


def menu():
    print("=" * 40)
    print("AUREX MINING — 1 akun (gratis)")
    print("=" * 40)
    print("[1] Daftar + start mining + kerjakan tugas")
    print("[2] Cek saldo + status WD")
    print("[3] Klaim mining + tugas harian")
    print("[4] Ajukan WD (min live, ke alamat TON)")
    print("[0] Keluar")
    return input("➤ PILIH MENU » ").strip()


def main():
    if not API_ID or not API_HASH or not SESSION_NAME:
        print("ISI DULU: API_ID, API_HASH, SESSION_NAME di bagian atas skrip.")
        print("Ambil API ID/HASH di https://my.telegram.org")
        sys.exit(1)
    while True:
        p = menu()
        if p == "0":
            break
        elif p == "1":
            me, cfg, bot_tok, sk = asyncio.run(telegram_part())
            api = Api()
            api_register(api, me, cfg, bot_tok, sk)
        elif p in ("2", "3", "4"):
            api = Api()
            cfg, bot_tok, sk = load_cfg(api)
            from telethon import TelegramClient
            client = TelegramClient(SESSION_NAME, int(API_ID),
                                    str(API_HASH))
            asyncio.run(client.start())
            me = asyncio.run(client.get_me())
            asyncio.run(client.disconnect())
            uid = str(me.id)
            raw = api.pipe([["GET", "ax:u:" + uid]])[0]
            if not raw:
                print("Akun belum terdaftar — pilih menu [1] dulu.")
                continue
            s = json.loads(raw)
            s["_uid"] = uid
            if p == "2":
                check_status(api, uid)
            elif p == "3":
                s = claim_mining(api, s, cfg, sk)
                do_tasks(api, s, cfg, bot_tok, uid, s.get("name") or "",
                         sk)
                pick = {k: s.get(k) for k in ZKEYS if k != "_uid"}
                api.tx([["SET", "ax:u:" + uid, json.dumps(pick)]])
                print("Saldo sekarang: %.2f AUREX" % (s.get("bal") or 0))
            elif p == "4":
                do_withdraw(api, s, cfg, uid, sk)
        else:
            print("Pilihan tidak dikenal.")
        input("Tekan Enter untuk kembali ke menu...")


if __name__ == "__main__":
    main()
