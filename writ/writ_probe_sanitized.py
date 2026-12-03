#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WRIT FI testnet - probe SANITIZED (versi berbagi, TANPA data pribadi).
Cara pakai:
  1. Buat wallet TESTNET baru (JANGAN wallet berisi dana nyata).
  2. Isi WALLET di bawah dengan alamatnya, lalu:
       export WRIT_PRIVATE_KEY="0x..."   (private key wallet testnet itu)
  3. Jalankan: python3 writ_probe_sanitized.py
  4. Klaim gas ETH GIWA Sepolia di https://faucet.giwa.io (captcha browser),
     lalu skrip bisa klaim test USDC/BTC + tulis opsi pertama.
  5. Quest sosial/kuis butuh connect X di https://writ.fi (dari browser).
Sumber: https://writ.fi - testnet GIWA Sepolia, gratis, tanpa deposit.
"""
import json
import os
import time
from datetime import datetime, timezone, timedelta

import requests
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3

API = "https://writ.fi"
RPC = "https://sepolia-rpc.giwa.io"
CHAIN_ID = 91342
WALLET = "0xYOUR_WALLET_ADDRESS_HERE"  # <-- ISI ALAMAT WALLET TESTNET KAMU
KEY_FILE = None  # <-- JANGAN taruh private key di file. Set env WRIT_PRIVATE_KEY, atau isi manual.
SESSION_FILE = "/tmp/writ_session.json"
LOG_FILE = "/tmp/writ_probe.json"
USDC = "0x0b76264Bb1eD80e5FB219828464d0C809567e309"
BTC = "0xD23c5fA0f4029874be6338fdaDC66e81709DAbFf"
DESK = "0xca0470B69c5fb9f28C64d65228f3e4879b85b4F2"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

RESULT = {"started_at": datetime.now(timezone.utc).isoformat(), "steps": {}}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def step(name, fn):
    try:
        out = fn()
        RESULT["steps"][name] = {"ok": True, "result": out}
        log(f"OK {name}: {json.dumps(out)[:600]}")
        return out
    except Exception as e:
        RESULT["steps"][name] = {"ok": False, "error": repr(e)}
        log(f"FAIL {name}: {e!r}")
        return None


def save():
    RESULT["finished_at"] = datetime.now(timezone.utc).isoformat()
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "w") as f:
        json.dump(RESULT, f, indent=2, default=str)
    log(f"saved {LOG_FILE}")


# ---------- session ----------
s = requests.Session()
s.headers.update({"User-Agent": UA, "Origin": API, "Referer": API + "/"})


def api(method, path, **kw):
    r = s.request(method, API + path, timeout=25, **kw)
    try:
        body = r.json()
    except Exception:
        body = {"_raw": r.text[:500]}
    return r.status_code, body


def load_key():
    _k = os.environ.get("WRIT_PRIVATE_KEY")
    assert _k, "Set env WRIT_PRIVATE_KEY dulu (private key wallet TESTNET saja, JANGAN wallet berisi dana)"
    acct = Account.from_key(_k)
    assert acct.address.lower() == WALLET.lower(), "key mismatch: alamat tidak cocok dengan WRIT_PRIVATE_KEY"
    return acct


def do_auth():
    acct = load_key()
    code, nonce_body = api("GET", "/api/early/nonce")
    assert code == 200, f"nonce http {code}: {nonce_body}"
    nonce = nonce_body["nonce"]
    issued = datetime.fromtimestamp(nonce_body["now"] / 1000, tz=timezone.utc)
    expires = issued + timedelta(minutes=10)
    fmt = lambda d: d.strftime("%Y-%m-%dT%H:%M:%S.") + f"{d.microsecond // 1000:03d}Z"
    msg = (
        f"writ.fi wants you to sign in with your Ethereum account:\n"
        f"{WALLET}\n\n"
        f"Sign in to Writ Fi early access. This is free and sends no transaction.\n\n"
        f"URI: https://writ.fi\n"
        f"Version: 1\n"
        f"Chain ID: {CHAIN_ID}\n"
        f"Nonce: {nonce}\n"
        f"Issued At: {fmt(issued)}\n"
        f"Expiration Time: {fmt(expires)}"
    )
    sig = "0x" + acct.sign_message(encode_defunct(text=msg)).signature.hex()
    code, body = api("POST", "/api/early/session",
                     json={"message": msg, "signature": sig, "ref": None})
    assert code == 200, f"session http {code}: {body}"
    with open(SESSION_FILE, "w") as f:
        json.dump({"cookies": dict(s.cookies), "headers": {},
                   "saved_at": datetime.now(timezone.utc).isoformat()}, f)
    return {"nonce": nonce, "session_response": body,
            "cookies": list(s.cookies.keys())}


def do_me():
    code, body = api("GET", "/api/early/me")
    assert code == 200, f"me http {code}: {body}"
    acct = body.get("account") or {}
    return {"http": code, "account": acct,
            "testnetOpen": body.get("testnetOpen"),
            "followOpen": body.get("followOpen"),
            "postOpen": body.get("postOpen"),
            "xConnect": body.get("xConnect"),
            "finalWavePost": body.get("finalWavePost"),
            "contest": body.get("contest"),
            "raw_keys": sorted(body.keys())}


def do_board():
    code, body = api("GET", "/api/early/board")
    return {"http": code, "body": body if code == 200 else str(body)[:300]}


def do_beta():
    code, body = api("GET", "/api/beta/status")
    return {"http": code, "body": body}


def do_testmode():
    code, body = api("GET", f"/api/test-mode?writer={WALLET}")
    return {"http": code, "body": body}


def do_market():
    code, body = api("GET", "/api/market")
    assert code == 200, f"market http {code}"
    return {"spot": body.get("spot"), "expiries": body.get("expiries"),
            "maker": body.get("maker"), "limits": body.get("limits")}


def do_quest(qid, payload=None):
    code, body = api("POST", f"/api/early/quests/{qid}",
                     json=payload if payload is not None else {})
    return {"quest": qid, "http": code, "body": body}


def do_rfq(is_put, strike, qty, expiry):
    code, body = api("GET", "/api/rfq", params={
        "writer": WALLET, "isPut": str(is_put).lower(),
        "strike": strike, "qty": qty, "expiry": expiry})
    return {"isPut": is_put, "strike": strike, "qty": qty,
            "expiry": expiry, "http": code, "body": body}


def do_onchain():
    w3 = Web3(Web3.HTTPProvider(RPC))
    assert w3.eth.chain_id == CHAIN_ID, f"chain {w3.eth.chain_id}"
    erc = [{"name": "balanceOf", "type": "function",
            "inputs": [{"name": "a", "type": "address"}],
            "outputs": [{"name": "", "type": "uint256"}], "stateMutability": "view"},
           {"name": "decimals", "type": "function", "inputs": [],
            "outputs": [{"name": "", "type": "uint8"}], "stateMutability": "view"},
           {"name": "symbol", "type": "function", "inputs": [],
            "outputs": [{"name": "", "type": "string"}], "stateMutability": "view"},
           {"name": "FAUCET_AMOUNT", "type": "function", "inputs": [],
            "outputs": [{"name": "", "type": "uint256"}], "stateMutability": "view"},
           {"name": "faucetCooldown", "type": "function",
            "inputs": [{"name": "u", "type": "address"}],
            "outputs": [{"name": "", "type": "uint256"}], "stateMutability": "view"},
           {"name": "lastClaimed", "type": "function",
            "inputs": [{"name": "u", "type": "address"}],
            "outputs": [{"name": "", "type": "uint256"}], "stateMutability": "view"},
           {"name": "allowance", "type": "function",
            "inputs": [{"name": "o", "type": "address"}, {"name": "s", "type": "address"}],
            "outputs": [{"name": "", "type": "uint256"}], "stateMutability": "view"}]
    out = {"chain_id": w3.eth.chain_id, "block": w3.eth.block_number,
           "eth": str(w3.from_wei(w3.eth.get_balance(WALLET), "ether"))}
    for name, addr in (("USDC", USDC), ("BTC", BTC)):
        c = w3.eth.contract(address=addr, abi=erc)
        out[name] = {
            "balance_raw": c.functions.balanceOf(WALLET).call(),
            "decimals": c.functions.decimals().call(),
            "symbol": c.functions.symbol().call(),
            "faucet_amount_raw": c.functions.FAUCET_AMOUNT().call(),
            "faucet_cooldown_until": c.functions.faucetCooldown(WALLET).call(),
            "last_claimed": c.functions.lastClaimed(WALLET).call(),
            "allowance_to_desk_raw": c.functions.allowance(WALLET, DESK).call(),
        }
    desk = w3.eth.contract(address=DESK, abi=[
        {"name": "getWriterPositionIds", "type": "function",
         "inputs": [{"name": "w", "type": "address"}],
         "outputs": [{"name": "", "type": "uint256[]"}], "stateMutability": "view"}])
    out["desk_position_ids"] = desk.functions.getWriterPositionIds(WALLET).call()
    return out


def do_nodit_charge_probe():
    # Proves the endpoint is live; a dummy code must fail validation.
    # Real claim needs a reCAPTCHA Enterprise verificationCode (browser-only).
    r = requests.post("https://console-api.lambda256.io/be/v4.0/faucet/charge",
                      json={"protocol": "giwa", "network": "sepolia",
                            "address": WALLET, "verificationCode": "probe-no-captcha"},
                      headers={"Content-Type": "application/json"}, timeout=25)
    try:
        body = r.json()
    except Exception:
        body = {"_raw": r.text[:300]}
    return {"http": r.status_code, "body": body}


def do_giwa_faucet_page():
    r = requests.get("https://faucet.giwa.io", timeout=25,
                     headers={"User-Agent": UA})
    return {"http": r.status_code, "cloudflare_challenge": "Just a moment" in r.text,
            "len": len(r.text)}


def main():
    step("auth_siwe", do_auth)
    me = step("me", do_me)
    step("board", do_board)
    step("beta_status", do_beta)
    step("test_mode", do_testmode)
    market = step("market", do_market)
    # --- free quests via API ---
    step("quest_quiz_read_options_rewritten", lambda: do_quest("read_options_rewritten", {"answer": "b"}))
    step("quest_follow_x", lambda: do_quest("follow_x"))
    step("quest_repost_x", lambda: do_quest("repost_x"))
    step("quest_like_x", lambda: do_quest("like_x"))
    step("quest_beta_announcement", lambda: do_quest("beta_announcement"))
    step("quest_final_wave", lambda: do_quest("final_wave"))
    step("me_after_quests", do_me)
    # --- on-chain state ---
    onchain = step("onchain", do_onchain)
    # --- RFQ probes (session auth) ---
    expiries = []
    if market:
        expiries = market.get("expiries") or []
    rfqs = []
    for expiry in expiries:
        rfqs.append(do_rfq(True, 58000, 0.001, expiry))
        rfqs.append(do_rfq(False, 61000, 0.001, expiry))
    RESULT["steps"]["rfq_probes"] = {"ok": True, "result": rfqs}
    for r in rfqs:
        log(f"RFQ put={r['isPut']} exp={r['expiry']} http={r['http']} -> {json.dumps(r['body'])[:300]}")
    # --- faucets ---
    step("giwa_faucet_page", do_giwa_faucet_page)
    step("nodit_charge_probe", do_nodit_charge_probe)
    # --- gas gate verdict ---
    eth = None
    if onchain:
        eth = onchain.get("eth")
    RESULT["steps"]["gas_gate"] = {
        "ok": True,
        "result": {"eth_balance": eth,
                   "can_send_tx": (eth not in (None, "0")),
                   "note": "ETH=0 -> no faucet()/approve()/writeOption() tx attempted; "
                           "test funds + first option BLOCKED on gas faucet (captcha/browser)."} if eth in (None, "0") else
                  {"eth_balance": eth, "can_send_tx": True}}
    save()


if __name__ == "__main__":
    main()
