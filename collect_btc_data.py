#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
비트코인(BTC/USDT) 선물 롱·숏 레버리지 수집기 (v2.3 · OKX 전용 + 15m~1h 초동 돌파 감지 + AI Insight)
- 이미 급등/급락이 끝난 추격 구간(과열)을 걸러내고,
  직전 고/저점 압축 돌파 + 거래량 가속(1.4x+) + 단기 모멘텀(±0.3%~±0.8%) 초동 구간을 우선 포착
- 단기 돌파 전용 고정 % 목표(TP1 +1.0% / TP2 +2.0% / SL -0.8%) 병행 산출
"""

import json
import os
from datetime import datetime, timedelta, timezone
import requests

KST = timezone(timedelta(hours=9))
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

SYMBOL_DISPLAY = "BTCUSDT"
SYMBOL_OKX = "BTC-USDT-SWAP"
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
    mapping = {"15m": "15m", "1h": "1H", "4h": "4H", "1d": "1D"}
    return mapping.get(interval, "1H")


def fetch_klines(interval="1h", limit=120):
    bar = _okx_bar(interval)
    url = f"{OKX_BASE}/api/v5/market/candles?instId={SYMBOL_OKX}&bar={bar}&limit={min(limit, 300)}"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    data = r.json().get("data", [])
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


def fetch_yahoo_change(symbol):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=5d&interval=1d"
        r = requests.get(url, headers=HEADERS, timeout=8)
        r.raise_for_status()
        res = (r.json().get("chart", {}).get("result") or [{}])[0]
        closes = [c for c in (res.get("indicators", {}).get("quote", [{}])[0].get("close") or []) if c is not None]
        if len(closes) >= 2:
            prev, curr = safe_float(closes[-2]), safe_float(closes[-1])
            pct = ((curr - prev) / prev * 100.0) if prev > 0 else 0.0
            return {"price": round(curr, 2), "change_pct": round(pct, 2)}
        if closes:
            return {"price": round(safe_float(closes[-1]), 2), "change_pct": 0.0}
    except Exception as e:
        log(f"[WARN] 외부 지수({symbol}) 조회 실패: {e}")
    return {"price": 0.0, "change_pct": 0.0}


def fetch_macro_indices():
    return {
        "nasdaq": fetch_yahoo_change("^IXIC"),
        "dxy": fetch_yahoo_change("DX-Y.NYB"),
    }


def fetch_derivatives_snapshot():
    snap = {
        "source": "okx",
        "price": 0.0,
        "change_pct_24h": 0.0,
        "high_24h": 0.0,
        "low_24h": 0.0,
        "funding_rate_pct": 0.0,
        "open_interest_btc": 0.0,
        "open_interest_usd": 0.0,
        "oi_change_pct": 0.0,
        "long_short_ratio": 1.0,
        "taker_buy_sell_ratio": 1.0,
        "fear_greed_value": 50,
        "fear_greed_label": "Neutral",
    }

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
        oi_btc = safe_float(od.get("oi")) * 0.01
        snap["open_interest_btc"] = round(oi_btc, 2)
        snap["open_interest_usd"] = round(oi_btc * snap["price"], 0)
    except Exception as e:
        log(f"[WARN] OKX open-interest 실패: {e}")

    try:
        ls_res = requests.get(f"{OKX_BASE}/api/v5/rubik/stat/contracts/long-short-account-ratio?ccy=BTC&period=1H", headers=HEADERS, timeout=10).json()
        ld = (ls_res.get("data") or [])
        if ld and isinstance(ld[0], list) and len(ld[0]) > 1:
            snap["long_short_ratio"] = round(safe_float(ld[0][1], 1.0), 3)
    except Exception as e:
        log(f"[WARN] OKX long-short ratio 실패: {e}")

    try:
        tk_res = requests.get(f"{OKX_BASE}/api/v5/rubik/stat/taker-volume?ccy=BTC&instType=CONTRACTS&period=1H", headers=HEADERS, timeout=10).json()
        td = (tk_res.get("data") or [])
        if td and isinstance(td[0], list) and len(td[0]) > 2:
            sell_v = safe_float(td[0][1])
            buy_v = safe_float(td[0][2])
            if sell_v > 0:
                snap["taker_buy_sell_ratio"] = round(buy_v / sell_v, 3)
    except Exception as e:
        log(f"[WARN] OKX taker-volume 실패: {e}")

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
        hi, lo, pc = bars[i]["high"], bars[i]["low"], bars[i - 1]["close"]
        trs.append(max(hi - lo, abs(hi - pc), abs(lo - pc)))
    sub = trs[-period:] if len(trs) >= period else trs
    return sum(sub) / len(sub) if sub else 0.0


def calc_oi_change_pct(curr_oi_btc):
    db_path = os.path.join(DATA_DIR, "btc_feature_db.json")
    db = load_json(db_path, {"items": []})
    items = db.get("items", [])
    if not items or curr_oi_btc <= 0:
        return 0.0
    prev_oi = safe_float(items[-1].get("open_interest_btc"))
    if prev_oi <= 0:
        return 0.0
    return round(((curr_oi_btc - prev_oi) / prev_oi) * 100.0, 2)


def detect_early_breakout(bars_15m, price):
    """
    15분봉 기반 '초동 돌파(시동 구간)' 감지기
    - 직전 1봉(15m) & 4봉(1h) 변화율 계산
    - 직전 10봉 평균 거래량 대비 현재 거래량 배수
    - 직전 6봉(1.5시간) 박스권 고/저점 돌파 여부
    - 이미 1시간 내 ±1.5% 이상 폭등/폭락한 끝자락은 '추격 경계(과열)'로 분류
    """
    if len(bars_15m) < 12:
        return {
            "state": "WAIT",
            "delta_15m_pct": 0.0,
            "delta_1h_pct": 0.0,
            "vol_ratio": 1.0,
            "long_bonus": 0,
            "short_bonus": 0,
            "note": "15m 봉 데이터 부족",
            "overheated": False,
        }

    prev_close_15m = bars_15m[-2]["close"]
    prev_close_1h = bars_15m[-5]["close"]
    delta_15m = ((price - prev_close_15m) / prev_close_15m * 100.0) if prev_close_15m > 0 else 0.0
    delta_1h = ((price - prev_close_1h) / prev_close_1h * 100.0) if prev_close_1h > 0 else 0.0

    # 직전 10봉 평균 거래량 vs 최근(진행/직전) 봉 거래량
    vols = [b["volume"] for b in bars_15m[-12:-2]]
    avg_vol = sum(vols) / len(vols) if vols else 1.0
    curr_vol = max(bars_15m[-1]["volume"], bars_15m[-2]["volume"])
    vol_ratio = (curr_vol / avg_vol) if avg_vol > 0 else 1.0

    # 직전 6봉(현재 봉 제외) 고/저점
    box = bars_15m[-7:-1]
    box_high = max(b["high"] for b in box)
    box_low = min(b["low"] for b in box)

    state = "WAIT"
    long_bonus = 0
    short_bonus = 0
    overheated = False
    note = f"15m {delta_15m:+.2f}% / 1h {delta_1h:+.2f}% · 거래량 {vol_ratio:.2f}배"

    # 1) 과열(이미 다 오른/내린 뒤) 체크 -> 추격 금지
    if delta_1h >= 1.5 or delta_15m >= 0.9:
        overheated = True
        state = "OVERHEAT_LONG"
        long_bonus = -8
        note = f"단기 급등 과열(15m {delta_15m:+.2f}%, 1h {delta_1h:+.2f}%) → 추격 롱 경계"
    elif delta_1h <= -1.5 or delta_15m <= -0.9:
        overheated = True
        state = "OVERHEAT_SHORT"
        short_bonus = -8
        note = f"단기 급락 과열(15m {delta_15m:+.2f}%, 1h {delta_1h:+.2f}%) → 추격 숏 경계"
    # 2) 상방 초동 돌파: 박스권 상단 돌파 + 0.25%~0.85% 가속 + 거래량 1.35배 이상
    elif price >= box_high * 0.999 and 0.25 <= delta_15m <= 0.85 and vol_ratio >= 1.35:
        state = "EARLY_LONG"
        long_bonus = 14
        note = f"⚡ 상방 초동 돌파 감지! (15m {delta_15m:+.2f}%, 거래량 {vol_ratio:.2f}배, 박스상단 돌파)"
    # 3) 하방 초동 돌파: 박스권 하단 이탈 + -0.25%~-0.85% 가속 + 거래량 1.35배 이상
    elif price <= box_low * 1.001 and -0.85 <= delta_15m <= -0.25 and vol_ratio >= 1.35:
        state = "EARLY_SHORT"
        short_bonus = 14
        note = f"⚡ 하방 초동 돌파 감지! (15m {delta_15m:+.2f}%, 거래량 {vol_ratio:.2f}배, 박스하단 이탈)"

    return {
        "state": state,
        "delta_15m_pct": round(delta_15m, 2),
        "delta_1h_pct": round(delta_1h, 2),
        "vol_ratio": round(vol_ratio, 2),
        "box_high": round(box_high, 1),
        "box_low": round(box_low, 1),
        "long_bonus": long_bonus,
        "short_bonus": short_bonus,
        "note": note,
        "overheated": overheated,
    }


def build_insight(snap, macro, breakout, price, ma5_1h, ma10_1h, ma200_1h, ma5_4h, ma10_4h, ma20_4h):
    signals = []
    warnings = []
    above_ma200 = price >= ma200_1h if ma200_1h > 0 else True

    h1_up = price > ma5_1h > ma10_1h
    h4_dn = ma5_4h < ma10_4h < ma20_4h

    # 초동 돌파 결과 최상단 배치
    if breakout["state"] in ("EARLY_LONG", "EARLY_SHORT"):
        signals.append(breakout["note"])
    elif breakout["overheated"]:
        warnings.append(breakout["note"])
    else:
        signals.append(f"단기 모멘텀 대기: {breakout['note']}")

    if not above_ma200:
        warnings.append(f"1H 가격이 MA200(${ma200_1h:,.1f}) 하단에 있어 장기 저항 압력이 남아 있습니다.")
    if h1_up and h4_dn:
        warnings.append("1H 단기 반등과 4H 역배열이 혼재되어 추세 전환 확정은 아직 이릅니다.")

    fr = snap["funding_rate_pct"]
    if fr <= 0.005:
        signals.append(f"낮은 펀딩비({fr:+.4f}%): 롱 과열이 낮아 레버리지 연쇄 청산 위험은 제한적입니다.")
    elif fr >= 0.03:
        warnings.append(f"높은 펀딩비({fr:+.4f}%): 롱 과열 구간으로 롱 스퀴즈 주의가 필요합니다.")
    else:
        signals.append(f"보통 펀딩비({fr:+.4f}%): 레버리지 쏠림이 크지 않은 균형 상태입니다.")

    tk = snap["taker_buy_sell_ratio"]
    if tk >= 1.05:
        signals.append(f"테이커 매수 우위({tk}): 단기 시장가 매수세가 유입되고 있습니다.")
    elif tk <= 0.95:
        warnings.append(f"테이커 매도 우위({tk}): 단기 시장가 매도 압력이 우세합니다.")

    fg = snap["fear_greed_value"]
    if fg <= 20:
        signals.append(f"공포·탐욕 지수 {fg} ({snap['fear_greed_label']}): 극단적 공포 구간으로 저점 소화 가능성이 있습니다.")
    elif fg >= 75:
        warnings.append(f"공포·탐욕 지수 {fg} ({snap['fear_greed_label']}): 탐욕 과열 구간으로 추격 매수 주의가 필요합니다.")

    nq_chg = macro["nasdaq"]["change_pct"]
    if nq_chg >= 0.5:
        signals.append(f"나스닥 강세({nq_chg:+.2f}%): 기술주 위험자산 선호 심리가 우호적입니다.")
    elif nq_chg <= -0.5:
        warnings.append(f"나스닥 약세({nq_chg:+.2f}%): 기술주 조정 압력이 부담 요인입니다.")

    tag = (
        "상방 초동 돌파" if breakout["state"] == "EARLY_LONG"
        else "하방 초동 돌파" if breakout["state"] == "EARLY_SHORT"
        else "단기 과열 주의" if breakout["overheated"]
        else ("1H 반등 / 4H 저항" if (h1_up and h4_dn) else ("1H 단기 상승" if h1_up else "단기 조정/혼조"))
    )

    headline = (
        f"BTCUSDT ${price:,.1f} ({snap['change_pct_24h']:+.2f}%) · {tag} · "
        f"1H MA200 {'상단' if above_ma200 else '하단'}"
    )
    return {
        "headline": headline,
        "signals": signals,
        "warnings": warnings,
        "ma200_1h": round(ma200_1h, 1),
        "above_ma200_1h": above_ma200,
    }


def find_similar_history(curr_fr, curr_fg, curr_trend_1d, win_items, loss_items):
    matched_win = matched_loss = 0

    def is_similar(rec):
        return (
            abs(safe_float(rec.get("funding_rate_pct")) - curr_fr) <= 0.025
            and abs(safe_float(rec.get("fear_greed"), 50) - curr_fg) <= 20
            and rec.get("trend_1d", curr_trend_1d) == curr_trend_1d
        )

    for r in win_items:
        if is_similar(r):
            matched_win += 1
    for r in loss_items:
        if is_similar(r):
            matched_loss += 1

    total = matched_win + matched_loss
    rate = round((matched_win / total) * 100.0, 1) if total > 0 else 0.0
    return {"matched_total": total, "matched_win": matched_win, "matched_loss": matched_loss, "win_rate": rate}


def build_signal(snap, macro, bars_15m, bars_1h, bars_4h, bars_1d, sim_stat):
    price = snap["price"]
    c1h = [b["close"] for b in bars_1h]
    c4h = [b["close"] for b in bars_4h]
    c1d = [b["close"] for b in bars_1d]

    ma5_1h, ma10_1h, ma20_1h, ma200_1h = calc_sma(c1h, 5), calc_sma(c1h, 10), calc_sma(c1h, 20), calc_sma(c1h, 200)
    ma5_4h, ma10_4h, ma20_4h = calc_sma(c4h, 5), calc_sma(c4h, 10), calc_sma(c4h, 20)
    ma20_1d, ma60_1d, ma120_1d = calc_sma(c1d, 20), calc_sma(c1d, 60), calc_sma(c1d, 120)

    high_7d = max([b["high"] for b in bars_1d[-7:]]) if bars_1d else snap["high_24h"]
    low_7d = min([b["low"] for b in bars_1d[-7:]]) if bars_1d else snap["low_24h"]
    high_30d = max([b["high"] for b in bars_1d[-30:]]) if bars_1d else snap["high_24h"]
    low_30d = min([b["low"] for b in bars_1d[-30:]]) if bars_1d else snap["low_24h"]

    atr_1h = calc_atr(bars_1h, 14)
    trend_1d = "UP" if price >= ma20_1d else "DOWN"

    # 초동 돌파 감지 실행
    breakout = detect_early_breakout(bars_15m, price)

    long_score = 50 + breakout["long_bonus"]
    short_score = 50 + breakout["short_bonus"]
    reasons = [f"데이터 소스: {snap['source']}", breakout["note"]]

    if price > ma20_1d > ma60_1d:
        long_score += 8
        reasons.append("1D 상승 추세(20>60이평)")
    elif price < ma20_1d < ma60_1d:
        short_score += 8
        reasons.append("1D 하락 추세(20<60이평)")
    else:
        reasons.append(f"1D 중립/혼조 (20이평 {ma20_1d:,.0f})")

    if price > ma5_1h > ma10_1h:
        long_score += 10
        reasons.append("1H 단기 정배열(5>10이평)")
    elif price < ma5_1h < ma10_1h:
        short_score += 10
        reasons.append("1H 단기 역배열(5<10이평)")

    if ma5_4h > ma10_4h > ma20_4h:
        long_score += 10
        reasons.append("4H 상승 정배열(5>10>20이평)")
    elif ma5_4h < ma10_4h < ma20_4h:
        short_score += 10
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

    oi_chg = snap["oi_change_pct"]
    if oi_chg >= 1.0:
        if snap["change_pct_24h"] > 0:
            long_score += 6
            reasons.append(f"OI 증가({oi_chg:+.2f}%) + 상승 동반")
        else:
            short_score += 6
            reasons.append(f"OI 증가({oi_chg:+.2f}%) + 하락 동반")
    elif oi_chg <= -1.0:
        reasons.append(f"OI 감소({oi_chg:+.2f}%) → 포지션 청산/정리")

    t_ratio = snap["taker_buy_sell_ratio"]
    if t_ratio >= 1.08:
        long_score += 6
        reasons.append(f"테이커 매수 우위({t_ratio})")
    elif t_ratio <= 0.92:
        short_score += 6
        reasons.append(f"테이커 매도 우위({t_ratio})")

    fg = snap["fear_greed_value"]
    if fg <= 25:
        long_score += 5
        reasons.append(f"극단적 공포({fg})")
    elif fg >= 75:
        short_score += 5
        reasons.append(f"극단적 탐욕({fg})")

    nq_chg, dxy_chg = macro["nasdaq"]["change_pct"], macro["dxy"]["change_pct"]
    if nq_chg >= 0.5:
        long_score += 5
        reasons.append(f"나스닥 상승({nq_chg:+.2f}%) 동조")
    elif nq_chg <= -0.5:
        short_score += 5
        reasons.append(f"나스닥 하락({nq_chg:+.2f}%) 압력")

    if dxy_chg <= -0.25:
        long_score += 4
        reasons.append(f"달러 약세(DXY {dxy_chg:+.2f}%) 우호")
    elif dxy_chg >= 0.25:
        short_score += 4
        reasons.append(f"달러 강세(DXY {dxy_chg:+.2f}%) 부담")

    long_score = max(10, min(95, long_score))
    short_score = max(10, min(95, short_score))

    # 단기 돌파 전용 고정 % 목표(TP1 +1.0% / TP2 +2.0% / SL -0.8%) 우선 적용
    # (일반 스윙 관망 시에는 기존과 동일하게 표시)
    if breakout["state"] == "EARLY_LONG" or (long_score >= 70 and long_score - short_score >= 12):
        direction = "LONG"
        badge = "⚡ 롱 초동 돌파" if breakout["state"] == "EARLY_LONG" else "🟢 롱(상승) 좌표"
        tp1_price = round(price * 1.010, 1)
        tp2_price = round(price * 1.020, 1)
        sl_price = round(price * 0.992, 1)
    elif breakout["state"] == "EARLY_SHORT" or (short_score >= 70 and short_score - long_score >= 12):
        direction = "SHORT"
        badge = "⚡ 숏 초동 돌파" if breakout["state"] == "EARLY_SHORT" else "🔴 숏(하락) 좌표"
        tp1_price = round(price * 0.990, 1)
        tp2_price = round(price * 0.980, 1)
        sl_price = round(price * 1.008, 1)
    else:
        direction = "WAIT"
        badge = "🟡 관망 (초동 대기)" if not breakout["overheated"] else "🟠 관망 (단기 과열)"
        tp1_price = round(price * 1.010, 1)
        tp2_price = round(price * 1.020, 1)
        sl_price = round(price * 0.992, 1)

    insight = build_insight(snap, macro, breakout, price, ma5_1h, ma10_1h, ma200_1h, ma5_4h, ma10_4h, ma20_4h)
    now = now_kst()

    return {
        "symbol": SYMBOL_DISPLAY,
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "ts": int(now.timestamp() * 1000),
        "price": round(price, 1),
        "change_pct_24h": snap["change_pct_24h"],
        "high_24h": round(snap["high_24h"], 1),
        "low_24h": round(snap["low_24h"], 1),
        "high_7d": round(high_7d, 1),
        "low_7d": round(low_7d, 1),
        "high_30d": round(high_30d, 1),
        "low_30d": round(low_30d, 1),
        "trend_1d": trend_1d,
        "direction": direction,
        "badge": badge,
        "long_score": long_score,
        "short_score": short_score,
        "tp1_price": tp1_price,
        "tp2_price": tp2_price,
        "sl_price": sl_price,
        "atr_1h": round(atr_1h, 1),
        "breakout": breakout,
        "reasons": reasons,
        "insight": insight,
        "derivatives": snap,
        "macro": macro,
        "similar_history": sim_stat,
        "moving_averages": {
            "1h": {"ma5": round(ma5_1h, 1), "ma10": round(ma10_1h, 1), "ma20": round(ma20_1h, 1), "ma200": round(ma200_1h, 1)},
            "4h": {"ma5": round(ma5_4h, 1), "ma10": round(ma10_4h, 1), "ma20": round(ma20_4h, 1)},
            "1d": {"ma20": round(ma20_1d, 1), "ma60": round(ma60_1d, 1), "ma120": round(ma120_1d, 1)},
        },
        "bars_15m_recent": bars_15m[-20:],
    }


def save_feature_db(sig):
    db_path = os.path.join(DATA_DIR, "btc_feature_db.json")
    db = load_json(db_path, {"items": []})
    items = db.get("items", [])
    items.append({
        "updated_at": sig["updated_at"],
        "ts": sig["ts"],
        "price": sig["price"],
        "change_pct_24h": sig["change_pct_24h"],
        "direction": sig["direction"],
        "breakout_state": sig["breakout"]["state"],
        "delta_15m_pct": sig["breakout"]["delta_15m_pct"],
        "delta_1h_pct": sig["breakout"]["delta_1h_pct"],
        "vol_ratio": sig["breakout"]["vol_ratio"],
        "long_score": sig["long_score"],
        "short_score": sig["short_score"],
        "trend_1d": sig["trend_1d"],
        "funding_rate_pct": sig["derivatives"]["funding_rate_pct"],
        "open_interest_btc": sig["derivatives"]["open_interest_btc"],
        "oi_change_pct": sig["derivatives"]["oi_change_pct"],
        "taker_buy_sell_ratio": sig["derivatives"]["taker_buy_sell_ratio"],
        "long_short_ratio": sig["derivatives"]["long_short_ratio"],
        "fear_greed_value": sig["derivatives"]["fear_greed_value"],
        "nasdaq_chg_pct": sig["macro"]["nasdaq"]["change_pct"],
        "dxy_chg_pct": sig["macro"]["dxy"]["change_pct"],
        "atr_1h": sig["atr_1h"],
        "tp1_price": sig["tp1_price"],
        "sl_price": sig["sl_price"],
        "source": sig["derivatives"]["source"],
    })
    items = items[-2000:]
    save_json(db_path, {"updated_at": sig["updated_at"], "count": len(items), "items": items})


def main():
    log("=== BTCUSDT 선물 롱·숏 좌표 수집기 시작 (v2.3 · OKX 전용 + 15m~1h 초동 돌파) ===")
    snap = fetch_derivatives_snapshot()
    if snap["price"] <= 0:
        log("[ERROR] BTC 현재가 조회 실패로 중단합니다.")
        return

    snap["oi_change_pct"] = calc_oi_change_pct(snap["open_interest_btc"])
    macro = fetch_macro_indices()

    bars_15m = fetch_klines("15m", 120)
    bars_1h = fetch_klines("1h", 220)
    bars_4h = fetch_klines("4h", 120)
    bars_1d = fetch_klines("1d", 200)

    c1d = [b["close"] for b in bars_1d]
    trend_1d = "UP" if snap["price"] >= calc_sma(c1d, 20) else "DOWN"

    win_items = load_json(os.path.join(DATA_DIR, "btc_win_review_log.json"), {"items": []}).get("items", [])
    loss_items = load_json(os.path.join(DATA_DIR, "btc_loss_review_log.json"), {"items": []}).get("items", [])
    sim_stat = find_similar_history(snap["funding_rate_pct"], snap["fear_greed_value"], trend_1d, win_items, loss_items)

    sig = build_signal(snap, macro, bars_15m, bars_1h, bars_4h, bars_1d, sim_stat)
    save_json(os.path.join(DATA_DIR, "btc_signal.json"), sig)
    save_feature_db(sig)
    log(
        f"=== 완료: {sig['badge']} | 현재가 {sig['price']:,.1f} | "
        f"15m {sig['breakout']['delta_15m_pct']:+.2f}% / vol {sig['breakout']['vol_ratio']}x | "
        f"1H MA200 {sig['insight']['ma200_1h']:,.1f} ==="
    )


if __name__ == "__main__":
    main()
