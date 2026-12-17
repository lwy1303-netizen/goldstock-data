btc_py_v2 = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
비트코인(BTC/USDT) 선물 롱·숏 레버리지(몇 시간~1일 스윙) 방향 예측 및 실패 복기 수집기 (v1.1)
- GitHub Actions 서버 IP에서 Binance(fapi.binance.com) 차단 시 OKX 선물 공개 API + CoinGecko 폴백 지원
- 인증키(API KEY) 불필요
"""

import json
import os
from datetime import datetime, timedelta, timezone
import requests

KST = timezone(timedelta(hours=9))
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

SYMBOL_BINANCE = "BTCUSDT"
SYMBOL_OKX = "BTC-USDT-SWAP"
FAPI_BASE = "https://fapi.binance.com"
OKX_BASE = "https://www.okx.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
}


def now_kst():
    return datetime.now(KST)


def log(msg):
    print(f"[{now_kst().strftime('%H:%M:%S')}] {msg}", flush=True)


def load_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def safe_float(val, default=0.0):
    try:
        return float(val)
    except Exception:
        return default


def _okx_bar(interval):
    mapping = {"15m": "15m", "1h": "1H", "4h": "4H"}
    return mapping.get(interval, "1H")


def fetch_klines(interval="1h", limit=120):
    """바이낸스 선물 캔들 우선 조회, 실패 시 OKX SWAP 캔들로 폴백"""
    try:
        url = f"{FAPI_BASE}/fapi/v1/klines?symbol={SYMBOL_BINANCE}&interval={interval}&limit={limit}"
        r = requests.get(url, headers=HEADERS, timeout=8)
        r.raise_for_status()
        rows = r.json()
        if isinstance(rows, list) and rows:
            bars = []
            for row in rows:
                ts_ms = int(row[0])
                dt_kst = datetime.fromtimestamp(ts_ms / 1000.0, tz=KST).strftime("%Y-%m-%d %H:%M")
                bars.append({
                    "ts": ts_ms,
                    "time": dt_kst,
                    "open": safe_float(row[1]),
                    "high": safe_float(row[2]),
                    "low": safe_float(row[3]),
                    "close": safe_float(row[4]),
                    "volume": safe_float(row[5]),
                })
            return bars
    except Exception as e:
        log(f"[INFO] Binance {interval} 캔들 조회 실패 -> OKX 폴백: {e}")

    bar = _okx_bar(interval)
    url_okx = f"{OKX_BASE}/api/v5/market/candles?instId={SYMBOL_OKX}&bar={bar}&limit={limit}"
    r2 = requests.get(url_okx, headers=HEADERS, timeout=10)
    r2.raise_for_status()
    data = r2.json().get("data", [])
    bars = []
    for row in reversed(data):
        ts_ms = int(row[0])
        dt_kst = datetime.fromtimestamp(ts_ms / 1000.0, tz=KST).strftime("%Y-%m-%d %H:%M")
        bars.append({
            "ts": ts_ms,
            "time": dt_kst,
            "open": safe_float(row[1]),
            "high": safe_float(row[2]),
            "low": safe_float(row[3]),
            "close": safe_float(row[4]),
            "volume": safe_float(row[5]),
        })
    return bars


def fetch_derivatives_snapshot():
    """Binance 선물 우선 조회, 차단/실패 시 OKX SWAP + CoinGecko 데이터로 스냅샷 구성"""
    snap = {
        "source": "binance",
        "price": 0.0,
        "change_pct_24h": 0.0,
        "high_24h": 0.0,
        "low_24h": 0.0,
        "mark_price": 0.0,
        "index_price": 0.0,
        "basis_pct": 0.0,
        "funding_rate_pct": 0.0,
        "open_interest_btc": 0.0,
        "open_interest_usd": 0.0,
        "taker_buy_sell_ratio": 1.0,
        "fear_greed_value": 50,
        "fear_greed_label": "Neutral",
    }

    binance_ok = False
    try:
        t24 = requests.get(f"{FAPI_BASE}/fapi/v1/ticker/24hr?symbol={SYMBOL_BINANCE}", headers=HEADERS, timeout=8)
        t24.raise_for_status()
        tj = t24.json()
        px = safe_float(tj.get("lastPrice"))
        if px > 0:
            snap["price"] = px
            snap["change_pct_24h"] = round(safe_float(tj.get("priceChangePercent")), 2)
            snap["high_24h"] = safe_float(tj.get("highPrice"))
            snap["low_24h"] = safe_float(tj.get("lowPrice"))
            binance_ok = True
    except Exception as e:
        log(f"[INFO] Binance 24h 시세 조회 실패 -> OKX 폴백 전환: {e}")

    if binance_ok:
        try:
            pi = requests.get(f"{FAPI_BASE}/fapi/v1/premiumIndex?symbol={SYMBOL_BINANCE}", headers=HEADERS, timeout=8).json()
            mp = safe_float(pi.get("markPrice"))
            ip = safe_float(pi.get("indexPrice"))
            snap["mark_price"] = round(mp, 2)
            snap["index_price"] = round(ip, 2)
            if ip > 0:
                snap["basis_pct"] = round(((mp - ip) / ip) * 100.0, 4)
            snap["funding_rate_pct"] = round(safe_float(pi.get("lastFundingRate")) * 100.0, 4)
        except Exception as e:
            log(f"[WARN] Binance premiumIndex 실패: {e}")

        try:
            oi = requests.get(f"{FAPI_BASE}/fapi/v1/openInterest?symbol={SYMBOL_BINANCE}", headers=HEADERS, timeout=8).json()
            oi_btc = safe_float(oi.get("openInterest"))
            snap["open_interest_btc"] = round(oi_btc, 2)
            snap["open_interest_usd"] = round(oi_btc * snap["price"], 0)
        except Exception as e:
            log(f"[WARN] Binance openInterest 실패: {e}")

        try:
            tr = requests.get(
                f"{FAPI_BASE}/futures/data/takerlongshortRatio?symbol={SYMBOL_BINANCE}&period=1h&limit=1",
                headers=HEADERS,
                timeout=8,
            ).json()
            if isinstance(tr, list) and tr:
                snap["taker_buy_sell_ratio"] = round(safe_float(tr[-1].get("buySellRatio"), 1.0), 3)
        except Exception as e:
            log(f"[WARN] Binance taker ratio 실패: {e}")
    else:
        snap["source"] = "okx_fallback"
        try:
            tk = requests.get(f"{OKX_BASE}/api/v5/market/ticker?instId={SYMBOL_OKX}", headers=HEADERS, timeout=10).json()
            d = (tk.get("data") or [{}])[0]
            last_px = safe_float(d.get("last"))
            open_24 = safe_float(d.get("open24h"))
            snap["price"] = last_px
            snap["high_24h"] = safe_float(d.get("high24h"))
            snap["low_24h"] = safe_float(d.get("low24h"))
            if open_24 > 0:
                snap["change_pct_24h"] = round(((last_px - open_24) / open_24) * 100.0, 2)
        except Exception as e:
            log(f"[WARN] OKX ticker 실패: {e}")

        try:
            fr_res = requests.get(f"{OKX_BASE}/api/v5/public/funding-rate?instId={SYMBOL_OKX}", headers=HEADERS, timeout=10).json()
            fd = (fr_res.get("data") or [{}])[0]
            snap["funding_rate_pct"] = round(safe_float(fd.get("fundingRate")) * 100.0, 4)
        except Exception as e:
            log(f"[WARN] OKX funding-rate 실패: {e}")

        try:
            oi_res = requests.get(f"{OKX_BASE}/api/v5/public/open-interest?instType=SWAP&instId={SYMBOL_OKX}", headers=HEADERS, timeout=10).json()
            od = (oi_res.get("data") or [{}])[0]
            # OKX BTC-USDT-SWAP 1계약 = 0.01 BTC
            oi_btc = safe_float(od.get("oi")) * 0.01
            snap["open_interest_btc"] = round(oi_btc, 2)
            snap["open_interest_usd"] = round(oi_btc * snap["price"], 0)
        except Exception as e:
            log(f"[WARN] OKX open-interest 실패: {e}")

        try:
            ls_res = requests.get(f"{OKX_BASE}/api/v5/rubik/stat/contracts/long-short-account-ratio?ccy=BTC&period=1H", headers=HEADERS, timeout=10).json()
            ld = (ls_res.get("data") or [])
            if ld:
                snap["taker_buy_sell_ratio"] = round(safe_float(ld[0][1] if isinstance(ld[0], list) and len(ld[0]) > 1 else 1.0, 1.0), 3)
        except Exception as e:
            log(f"[WARN] OKX long-short ratio 실패: {e}")

    try:
        fng = requests.get("https://api.alternative.me/fng/?limit=1", timeout=8).json()
        data = fng.get("data", [])
        if data:
            snap["fear_greed_value"] = int(safe_float(data[0].get("value"), 50))
            snap["fear_greed_label"] = str(data[0].get("value_classification", "Neutral"))
    except Exception as e:
        log(f"[WARN] Fear&Greed 실패: {e}")

    return snap


def calc_sma(values, n):
    if not values:
        return 0.0
    sub = values[-n:] if len(values) >= n else values
    return sum(sub) / len(sub)


def calc_atr(bars, period=14):
    if len(bars) < 2:
        return 0.0
    trs = []
    for i in range(1, len(bars)):
        hi = bars[i]["high"]
        lo = bars[i]["low"]
        pc = bars[i - 1]["close"]
        trs.append(max(hi - lo, abs(hi - pc), abs(lo - pc)))
    sub = trs[-period:] if len(trs) >= period else trs
    return sum(sub) / len(sub) if sub else 0.0


def build_signal(snap, bars_15m, bars_1h, bars_4h):
    """15m/1h/4h 추세 + 파생 과열 지표 기반 롱/숏 방향 예측 및 TP/SL 산출"""
    price = snap["price"]
    c1h = [b["close"] for b in bars_1h]
    c4h = [b["close"] for b in bars_4h]

    ma5_1h, ma10_1h, ma20_1h = calc_sma(c1h, 5), calc_sma(c1h, 10), calc_sma(c1h, 20)
    ma5_4h, ma10_4h, ma20_4h = calc_sma(c4h, 5), calc_sma(c4h, 10), calc_sma(c4h, 20)
    atr_1h = calc_atr(bars_1h, 14)

    long_score = 50
    short_score = 50
    reasons = [f"데이터 소스: {snap['source']}"]

    if price > ma5_1h > ma10_1h:
        long_score += 12
        reasons.append("1H 단기 정배열(5>10이평)")
    elif price < ma5_1h < ma10_1h:
        short_score += 12
        reasons.append("1H 단기 역배열(5<10이평)")

    if ma5_4h > ma10_4h > ma20_4h:
        long_score += 14
        reasons.append("4H 상승 정배열(5>10>20이평)")
    elif ma5_4h < ma10_4h < ma20_4h:
        short_score += 14
        reasons.append("4H 하락 역배열(5<10<20이평)")

    fr = snap["funding_rate_pct"]
    if fr >= 0.03:
        short_score += 10
        long_score -= 8
        reasons.append(f"펀딩비 과열({fr:+.4f}%) → 롱 스퀴즈 경계")
    elif fr <= -0.01:
        long_score += 10
        short_score -= 8
        reasons.append(f"펀딩비 음수({fr:+.4f}%) → 숏 스퀴즈 가능")

    t_ratio = snap["taker_buy_sell_ratio"]
    if t_ratio >= 1.08:
        long_score += 8
        reasons.append(f"매수/체결 우위({t_ratio})")
    elif t_ratio <= 0.92:
        short_score += 8
        reasons.append(f"매도/체결 우위({t_ratio})")

    fg = snap["fear_greed_value"]
    if fg <= 25:
        long_score += 6
        reasons.append(f"극단적 공포({fg})")
    elif fg >= 75:
        short_score += 6
        reasons.append(f"극단적 탐욕({fg})")

    long_score = max(10, min(95, long_score))
    short_score = max(10, min(95, short_score))

    risk_unit = max(atr_1h * 1.5, price * 0.012)
    tp_unit = risk_unit * 1.8

    if long_score >= 65 and long_score - short_score >= 10:
        direction = "LONG"
        badge = "🟢 롱(상승) 우세"
        sl_price = round(price - risk_unit, 1)
        tp1_price = round(price + risk_unit, 1)
        tp2_price = round(price + tp_unit, 1)
    elif short_score >= 65 and short_score - long_score >= 10:
        direction = "SHORT"
        badge = "🔴 숏(하락) 우세"
        sl_price = round(price + risk_unit, 1)
        tp1_price = round(price - risk_unit, 1)
        tp2_price = round(price - tp_unit, 1)
    else:
        direction = "WAIT"
        badge = "🟡 관망 (방향 혼조)"
        sl_price = round(price - risk_unit, 1)
        tp1_price = round(price + risk_unit, 1)
        tp2_price = round(price + tp_unit, 1)

    now = now_kst()
    return {
        "symbol": SYMBOL_BINANCE,
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "ts": int(now.timestamp() * 1000),
        "price": round(price, 1),
        "change_pct_24h": snap["change_pct_24h"],
        "high_24h": round(snap["high_24h"], 1),
        "low_24h": round(snap["low_24h"], 1),
        "direction": direction,
        "badge": badge,
        "long_score": long_score,
        "short_score": short_score,
        "tp1_price": tp1_price,
        "tp2_price": tp2_price,
        "sl_price": sl_price,
        "atr_1h": round(atr_1h, 1),
        "reasons": reasons,
        "derivatives": snap,
        "moving_averages": {
            "1h": {"ma5": round(ma5_1h, 1), "ma10": round(ma10_1h, 1), "ma20": round(ma20_1h, 1)},
            "4h": {"ma5": round(ma5_4h, 1), "ma10": round(ma10_4h, 1), "ma20": round(ma20_4h, 1)},
        },
        "bars_15m_recent": bars_15m[-20:],
    }


def _fmt_log_line(idx, r):
    return (
        f"  [{idx}] {r['created_at']} | {r['direction']} 진입가 {r['entry_price']:,.1f} | "
        f"점수 L{r['long_score']}/S{r['short_score']} | TP1 {r['tp1_price']:,.1f} / SL {r['sl_price']:,.1f} | "
        f"결과: {r['reason']} (펀딩 {r['funding_rate_pct']:+.4f}% · 비율 {r['taker_ratio']})"
    )


def update_history_and_review(sig, bars_15m):
    hist_path = os.path.join(DATA_DIR, "btc_signal_history.json")
    win_path = os.path.join(DATA_DIR, "btc_win_review_log.json")
    loss_path = os.path.join(DATA_DIR, "btc_loss_review_log.json")

    hist = load_json(hist_path, {"items": []})
    items = hist.get("items", [])

    slot_key = now_kst().strftime("%Y-%m-%d %H")
    if sig["direction"] in ("LONG", "SHORT"):
        exists = any(x.get("slot_key") == slot_key for x in items)
        if not exists:
            items.append({
                "slot_key": slot_key,
                "created_at": sig["updated_at"],
                "ts": sig["ts"],
                "direction": sig["direction"],
                "entry_price": sig["price"],
                "long_score": sig["long_score"],
                "short_score": sig["short_score"],
                "tp1_price": sig["tp1_price"],
                "sl_price": sig["sl_price"],
                "funding_rate_pct": sig["derivatives"]["funding_rate_pct"],
                "taker_ratio": sig["derivatives"]["taker_buy_sell_ratio"],
                "fear_greed": sig["derivatives"]["fear_greed_value"],
                "reasons": sig["reasons"],
            })

    items = items[-200:]
    save_json(hist_path, {"updated_at": sig["updated_at"], "count": len(items), "items": items})

    win_map = {x["slot_key"]: x for x in load_json(win_path, {"items": []}).get("items", []) if x.get("slot_key")}
    loss_map = {x["slot_key"]: x for x in load_json(loss_path, {"items": []}).get("items", []) if x.get("slot_key")}

    for sn in items:
        sk = sn["slot_key"]
        if sk in win_map or sk in loss_map:
            continue
        after = [b for b in bars_15m if b["ts"] >= sn["ts"]]
        if not after:
            continue
        for b in after:
            if sn["direction"] == "LONG":
                if b["low"] <= sn["sl_price"]:
                    loss_map[sk] = {**sn, "outcome": "LOSS", "resolved_at": b["time"], "reason": f"SL({sn['sl_price']:,.1f}) 터치 실패"}
                    break
                if b["high"] >= sn["tp1_price"]:
                    win_map[sk] = {**sn, "outcome": "WIN", "resolved_at": b["time"], "reason": f"TP1({sn['tp1_price']:,.1f}) 도달 적중"}
                    break
            elif sn["direction"] == "SHORT":
                if b["high"] >= sn["sl_price"]:
                    loss_map[sk] = {**sn, "outcome": "LOSS", "resolved_at": b["time"], "reason": f"SL({sn['sl_price']:,.1f}) 터치 실패"}
                    break
                if b["low"] <= sn["tp1_price"]:
                    win_map[sk] = {**sn, "outcome": "WIN", "resolved_at": b["time"], "reason": f"TP1({sn['tp1_price']:,.1f}) 도달 적중"}
                    break

    win_items = sorted(win_map.values(), key=lambda x: x.get("ts", 0), reverse=True)[:300]
    loss_items = sorted(loss_map.values(), key=lambda x: x.get("ts", 0), reverse=True)[:300]

    save_json(win_path, {"updated_at": sig["updated_at"], "count": len(win_items), "items": win_items})
    save_json(loss_path, {"updated_at": sig["updated_at"], "count": len(loss_items), "items": loss_items})

    w_cnt = len(win_items)
    l_cnt = len(loss_items)
    resolved = w_cnt + l_cnt
    win_rate = round((w_cnt / resolved) * 100.0, 1) if resolved > 0 else 0.0

    win_lines = [_fmt_log_line(i + 1, r) for i, r in enumerate(win_items[:30])] or ["  - 누적된 적중 로그가 없습니다."]
    loss_lines = [_fmt_log_line(i + 1, r) for i, r in enumerate(loss_items[:30])] or ["  - 누적된 실패 로그가 없습니다."]

    ai_prompt = "\n".join([
        f"================ [비트코인(BTCUSDT) 롱·숏 일괄 복기 리포트 · {sig['updated_at']}] ================",
        f"0. 누적 요약: 예측 {len(items)}건 | 확정 {resolved}건 (적중 {w_cnt} · 실패 {l_cnt}) | 승률 {win_rate}%",
        f"1. 현재 판정: {sig['badge']} (현재가 {sig['price']:,.1f} | 롱점수 {sig['long_score']} / 숏점수 {sig['short_score']})",
        f"2. 목표/무효화: TP1 {sig['tp1_price']:,.1f} / TP2 {sig['tp2_price']:,.1f} / SL {sig['sl_price']:,.1f} (1H ATR {sig['atr_1h']:,.1f})",
        f"3. 파생 지표: 펀딩비 {sig['derivatives']['funding_rate_pct']:+.4f}% | OI {sig['derivatives']['open_interest_btc']:,.1f} BTC | 비율 {sig['derivatives']['taker_buy_sell_ratio']} | 공포탐욕 {sig['derivatives']['fear_greed_value']}({sig['derivatives']['fear_greed_label']})",
        f"4. 판정 근거: {', '.join(sig['reasons']) if sig['reasons'] else '특이 과열 신호 없음'}",
        "----------------------------------------------------------------------------------",
        f"[적중 전체 로그 (최근 30건 / 총 {w_cnt}건)]",
        *win_lines,
        "----------------------------------------------------------------------------------",
        f"[실패 전체 로그 (최근 30건 / 총 {l_cnt}건)]",
        *loss_lines,
        "==================================================================================",
        "[AI 요청사항] 위 적중·실패 로그를 바탕으로 롱/숏 진입 점수 기준선, 펀딩비·테이커 필터, ATR 기반 SL/TP 배수를 어떻게 조정할지 제안해 주세요."
    ])

    save_json(os.path.join(DATA_DIR, "btc_review.json"), {
        "updated_at": sig["updated_at"],
        "summary": {"total": len(items), "win": w_cnt, "loss": l_cnt, "winRate": win_rate},
        "ai_share_prompt": ai_prompt,
    })
    log(f"[BTC-REVIEW] 적중 {w_cnt}건 / 실패 {l_cnt}건 / 승률 {win_rate}%")


def main():
    log("=== BTCUSDT 선물 롱·숏 방향 예측 및 복기 수집 시작 (v1.1) ===")
    snap = fetch_derivatives_snapshot()
    if snap["price"] <= 0:
        log("[ERROR] BTC 현재가 조회 실패로 중단합니다.")
        return
    bars_15m = fetch_klines("15m", 120)
    bars_1h = fetch_klines("1h", 120)
    bars_4h = fetch_klines("4h", 120)

    sig = build_signal(snap, bars_15m, bars_1h, bars_4h)
    save_json(os.path.join(DATA_DIR, "btc_signal.json"), sig)
    update_history_and_review(sig, bars_15m)
    log(f"=== 완료: {sig['badge']} | 현재가 {sig['price']:,.1f} | 펀딩비 {snap['funding_rate_pct']:+.4f}% ({snap['source']}) ===")


if __name__ == "__main__":
    main()
'''

out_v2 = "collect_btc_data_v1_1.txt"
with open(out_v2, "w", encoding="utf-8") as f:
    f.write(btc_py_v2.lstrip() + "\n")

compile(btc_py_v2.lstrip(), out_v2, "exec")
print("COMPILED_OK:", out_v2)
