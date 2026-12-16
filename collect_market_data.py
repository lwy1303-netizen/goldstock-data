#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
삼성전자(005930) 전용 1년치 누적 · 장기 스윙 · 현실적 분할 매수/매도 수집기 (v29.5 종가 기준 방어선 이탈 복기 판정 적용)
- 네이버 검색("삼성전자 주가") 및 네이버 금융 KRX 정규장 기준 체결가(174,800원 등) 우선 반영 + NXT 애프터마켓 시세 보조 기록
- 뉴스·공시 영구 누적 저장: 매 실행 시 이전 수집 기사(data/news_archive.json)를 지우지 않고 누적 병합(중복 제거, 최신순 정렬, 최대 500건 보관)
- 삼성전자·반도체·메모리·거시 핵심 뉴스 필터 적용 및 무관한 앱·생활 통계 기사 제외
- 복기 판정 기준 개선 (v29.5):
  * 적중(win): 추적 기간 중 일봉 최고가(high) >= 1차 일부익절가(s1) 도달 시 적중
  * 예측 실패(loss): 1차 익절 미도달 상태에서 일봉 종가(close) < 방어선(defense) 마감 시 실패 (장중 일시적 꼬리 이탈 노이즈 제외)
"""

import json
import os
import re
import urllib.parse
import warnings
from datetime import datetime, timedelta, timezone
import requests
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

KST = timezone(timedelta(hours=9))
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

STOCK_CODE = "005930"
STOCK_NAME = "삼성전자"
DART_API_KEY = os.environ.get("DART_API_KEY", "").strip()

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://finance.naver.com/"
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


def round_krx_tick(price):
    p = int(round(float(price)))
    if p < 2000:
        return p
    if p < 5000:
        return (p // 5) * 5
    if p < 20000:
        return (p // 10) * 10
    if p < 50000:
        return (p // 50) * 50
    if p < 200000:
        return (p // 100) * 100
    if p < 500000:
        return (p // 500) * 500
    return (p // 1000) * 1000


def safe_float(val, default=0.0):
    if val is None:
        return default
    s = str(val).strip().replace(",", "").replace("+", "")
    if not s or s.lower() in ("null", "none", "nan", "-"):
        return default
    try:
        return float(s)
    except Exception:
        return default


def fetch_samsung_daily_1y():
    """네이버 금융 siseJson으로 약 400일치 일봉을 받아 기존 1년 누적 파일과 병합"""
    hist_path = os.path.join(DATA_DIR, "samsung_daily_1y.json")
    old_data = load_json(hist_path, {"code": STOCK_CODE, "name": STOCK_NAME, "items": []})
    bar_map = {}
    for b in old_data.get("items", []):
        if b.get("date"):
            bar_map[b["date"]] = b

    end_dt = now_kst()
    start_dt = end_dt - timedelta(days=430)
    url = (
        f"https://api.finance.naver.com/siseJson.naver?symbol={STOCK_CODE}"
        f"&requestType=1&startTime={start_dt.strftime('%Y%m%d')}&endTime={end_dt.strftime('%Y%m%d')}&timeframe=day"
    )
    try:
        res = requests.get(url, headers=HEADERS, timeout=12)
        text = res.text.strip()
        rows = re.findall(r'\["(\d{8})",\s*([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)', text)
        for dt_raw, o_s, h_s, l_s, c_s, v_s in rows:
            dt_fmt = f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]}"
            bar_map[dt_fmt] = {
                "date": dt_fmt,
                "open": int(safe_float(o_s)),
                "high": int(safe_float(h_s)),
                "low": int(safe_float(l_s)),
                "close": int(safe_float(c_s)),
                "volume": int(safe_float(v_s)),
            }
    except Exception as e:
        log(f"[1Y-WARN] 일봉 조회 예외: {e}")

    sorted_dates = sorted(bar_map.keys())
    cutoff_dt = (end_dt - timedelta(days=400)).strftime("%Y-%m-%d")
    items = [bar_map[d] for d in sorted_dates if d >= cutoff_dt]

    out = {
        "code": STOCK_CODE,
        "name": STOCK_NAME,
        "updated_at": now_kst().strftime("%Y-%m-%d %H:%M:%S"),
        "count": len(items),
        "items": items,
    }
    save_json(hist_path, out)
    if items:
        log(f"[1Y-SYNC] 삼성전자 일봉 누적 완료 -> {len(items)}거래일 ({items[0]['date']} ~ {items[-1]['date']})")
    return items


def fetch_realtime_quote_and_supply():
    """
    네이버 검색("삼성전자 주가") 및 네이버 금융 KRX 정규장 시세를 우선으로 수집하고,
    NXT 애프터마켓 시세는 보조 정보로 함께 반환
    """
    krx_price = 0
    krx_change_pct = 0.0
    nxt_price = 0
    nxt_change_pct = 0.0
    market_status = ""
    frgn_net = 0
    orgn_net = 0

    try:
        r_web = requests.get(f"https://finance.naver.com/item/main.naver?code={STOCK_CODE}", headers=HEADERS, timeout=10)
        if r_web.status_code == 200:
            soup_w = BeautifulSoup(r_web.text, "html.parser")
            today_em = soup_w.select_one("p.no_today em")
            if today_em:
                blind_span = today_em.select_one("span.blind")
                raw_txt = blind_span.get_text() if blind_span else today_em.get_text()
                krx_price = int(safe_float(raw_txt))
            exday_ems = soup_w.select("p.no_exday em")
            if len(exday_ems) >= 2:
                rt_span = exday_ems[1].select_one("span.blind")
                rt_val = safe_float(rt_span.get_text() if rt_span else exday_ems[1].get_text())
                if "no_down" in exday_ems[1].get("class", []):
                    rt_val = -abs(rt_val)
                krx_change_pct = rt_val
    except Exception as e:
        log(f"[NAVER-WEB-WARN] KRX 웹 현재가 조회 예외: {e}")

    try:
        r_basic = requests.get(f"https://m.stock.naver.com/api/stock/{STOCK_CODE}/basic", headers=HEADERS, timeout=10)
        if r_basic.status_code == 200:
            jb = r_basic.json()
            m_px = int(safe_float(jb.get("closePrice", 0)))
            m_rt = safe_float(jb.get("fluctuationsRatio", 0.0))
            market_status = str(jb.get("marketStatus", ""))
            over_info = jb.get("overMarketPriceInfo") or {}
            if over_info:
                nxt_price = int(safe_float(over_info.get("overPrice", 0)))
                nxt_change_pct = safe_float(over_info.get("fluctuationsRatio", 0.0))
            if krx_price <= 0:
                krx_price = m_px
                krx_change_pct = m_rt
            elif nxt_price <= 0 and m_px > 0 and m_px != krx_price:
                nxt_price = m_px
                nxt_change_pct = m_rt
    except Exception as e:
        log(f"[NAVER-BASIC-WARN] 모바일 시세 조회 예외: {e}")

    try:
        r_int = requests.get(f"https://m.stock.naver.com/api/stock/{STOCK_CODE}/integration", headers=HEADERS, timeout=10)
        if r_int.status_code == 200:
            ji = r_int.json()
            deal_trends = ji.get("dealTrendInfos", [])
            if deal_trends and isinstance(deal_trends, list):
                latest = deal_trends[0]
                frgn_net = int(safe_float(latest.get("foreignerPureBuyQuant", 0)))
                orgn_net = int(safe_float(latest.get("organPureBuyQuant", 0)))
    except Exception as e:
        log(f"[NAVER-SUP-WARN] 수급 조회 예외: {e}")

    log(
        f"[NAVER-KRX-DBG] KRX기준가:{krx_price:,}원({krx_change_pct:+.2f}%) | "
        f"NXT:{nxt_price:,}원({nxt_change_pct:+.2f}%) | 외국인:{frgn_net:+,}주 · 기관:{orgn_net:+,}주"
    )
    return {
        "price": krx_price,
        "change_pct": krx_change_pct,
        "nxt_price": nxt_price,
        "nxt_change_pct": nxt_change_pct,
        "market_status": market_status,
        "frgn_net": frgn_net,
        "orgn_net": orgn_net,
        "prog_net": 0,
        "bid_tot": 0,
        "ask_tot": 0,
    }


def fetch_intraday_1m_bars(trade_ymd):
    """네이버 fchart에서 1분봉 수집"""
    bars_1m = []
    try:
        url = f"https://fchart.stock.naver.com/sise.nhn?symbol={STOCK_CODE}&timeframe=minute&count=600&requestType=0"
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        for item in soup.find_all("item"):
            data_attr = item.get("data", "")
            parts = data_attr.split("|")
            if len(parts) >= 6:
                ts, o_s, h_s, l_s, c_s, v_s = parts[:6]
                if not ts.startswith(trade_ymd):
                    continue
                c_val = int(safe_float(c_s))
                if c_val <= 0:
                    continue
                o_val = int(safe_float(o_s)) or c_val
                h_val = int(safe_float(h_s)) or c_val
                l_val = int(safe_float(l_s)) or c_val
                v_val = int(safe_float(v_s))
                bars_1m.append({
                    "time": ts,
                    "open": o_val,
                    "high": h_val,
                    "low": l_val,
                    "close": c_val,
                    "volume": v_val,
                })
    except Exception as e:
        log(f"[NAVER-1M-WARN] 1분봉 조회 예외: {e}")

    log(f"[NAVER-1M-DBG] 삼성전자({STOCK_CODE}) {trade_ymd} 1분봉 {len(bars_1m)}봉 수집 완료")
    return bars_1m


def build_timeframe_signals(bars_1m):
    """차트도우미 로직 기반 1·3·5·10분봉 박스권 및 상방돌파·하방이탈 분석"""
    result = {}
    for tf in (1, 3, 5, 10):
        key = f"{tf}m"
        if not bars_1m:
            result[key] = {
                "tf": tf,
                "bar_count": 0,
                "box_low": 0,
                "box_high": 0,
                "up_breakout_count": 0,
                "down_break_count": 0,
                "has_signal": False,
                "summary": f"{tf}분봉: 장중 분봉 데이터 대기 중",
            }
            continue

        grouped = []
        for i in range(0, len(bars_1m), tf):
            chunk = bars_1m[i : i + tf]
            grouped.append({
                "open": chunk[0]["open"],
                "high": max(x["high"] for x in chunk),
                "low": min(x["low"] for x in chunk),
                "close": chunk[-1]["close"],
                "volume": sum(x["volume"] for x in chunk),
            })

        recent = grouped[-15:] if len(grouped) >= 15 else grouped
        box_window = recent[:-1] if len(recent) >= 4 else recent
        box_low = min(x["low"] for x in box_window)
        box_high = max(x["high"] for x in box_window)
        box_pct = ((box_high - box_low) / box_low * 100.0) if box_low > 0 else 0.0

        up_cnt = 0
        dn_cnt = 0
        for idx in range(3, len(grouped)):
            prev3 = grouped[idx - 3 : idx]
            cur = grouped[idx]
            p_hi = max(x["high"] for x in prev3)
            p_lo = min(x["low"] for x in prev3)
            avg_v = sum(x["volume"] for x in prev3) / 3.0
            if cur["close"] > p_hi and cur["volume"] >= avg_v * 1.2:
                up_cnt += 1
            elif cur["close"] < p_lo and cur["volume"] >= avg_v * 1.2:
                dn_cnt += 1

        last_bar = grouped[-1]
        has_sig = (last_bar["close"] > box_high and box_high > 0) or (up_cnt >= 2 and dn_cnt == 0)
        summary = (
            f"{tf}분봉: 박스 {box_low:,}~{box_high:,}원({box_pct:.1f}%) | "
            f"상방돌파 {up_cnt}회 · 하방이탈 {dn_cnt}회"
        )
        result[key] = {
            "tf": tf,
            "bar_count": len(grouped),
            "box_low": box_low,
            "box_high": box_high,
            "box_pct": round(box_pct, 2),
            "up_breakout_count": up_cnt,
            "down_break_count": dn_cnt,
            "has_signal": has_sig,
            "summary": summary,
        }
    return result


def build_realistic_swing_plan(daily_bars, quote_info, tf_signals):
    """현실적 장기 스윙 분할 매수/매도 그리드 산출"""
    latest_bar = daily_bars[-1]
    trade_date = latest_bar["date"]
    cur_price = quote_info["price"] if quote_info["price"] > 0 else latest_bar["close"]
    change_pct = quote_info["change_pct"]
    if change_pct == 0.0 and len(daily_bars) >= 2:
        prev_c = daily_bars[-2]["close"]
        if prev_c > 0:
            change_pct = round((cur_price - prev_c) / prev_c * 100.0, 2)

    closes = [b["close"] for b in daily_bars]
    highs = [b["high"] for b in daily_bars]
    lows = [b["low"] for b in daily_bars]

    def sma(arr, n):
        sub = arr[-n:] if len(arr) >= n else arr
        return sum(sub) / len(sub) if sub else cur_price

    ma20 = sma(closes, 20)
    ma60 = sma(closes, 60)
    ma120 = sma(closes, 120)
    ma200 = sma(closes, 200)

    bars_1m = daily_bars[-22:]
    bars_3m = daily_bars[-65:]
    bars_6m = daily_bars[-130:]

    high_1m = max(b["high"] for b in bars_1m)
    low_1m = min(b["low"] for b in bars_1m)
    high_3m = max(b["high"] for b in bars_3m)
    low_3m = min(b["low"] for b in bars_3m)
    high_6m = max(b["high"] for b in bars_6m)
    low_6m = min(b["low"] for b in bars_6m)
    high_12m = max(highs)
    low_12m = min(lows)

    pos_1m = ((cur_price - low_1m) / max(1, high_1m - low_1m)) * 100.0
    pos_6m = ((cur_price - low_6m) / max(1, high_6m - low_6m)) * 100.0
    pos_12m = ((cur_price - low_12m) / max(1, high_12m - low_12m)) * 100.0

    ranges_20 = [
        ((b["high"] - b["low"]) / max(1, b["low"])) * 100.0
        for b in daily_bars[-20:]
    ]
    avg_range_20d = sum(ranges_20) / len(ranges_20) if ranges_20 else 3.5
    step_pct = max(2.2, min(4.2, avg_range_20d * 0.65))

    b1_raw = min(cur_price * (1.0 - step_pct * 0.75 / 100.0), max(low_1m * 1.015, cur_price * 0.975))
    b1_px = round_krx_tick(b1_raw)
    if b1_px >= cur_price:
        b1_px = round_krx_tick(cur_price * 0.975)

    b2_raw = min(b1_px * 0.968, max(low_1m * 0.995, cur_price * 0.945))
    b2_px = round_krx_tick(b2_raw)
    if b2_px >= b1_px:
        b2_px = round_krx_tick(b1_px * 0.965)

    b3_raw = min(b2_px * 0.962, max(low_3m * 0.99, cur_price * 0.91))
    b3_px = round_krx_tick(b3_raw)
    if b3_px >= b2_px:
        b3_px = round_krx_tick(b2_px * 0.96)

    b4_raw = min(b3_px * 0.955, cur_price * 0.87)
    b4_px = round_krx_tick(b4_raw)
    if b4_px >= b3_px:
        b4_px = round_krx_tick(b3_px * 0.95)

    defense_price = round_krx_tick((b2_px + b3_px) / 2.0)

    buy_levels = [
        {
            "step": 1,
            "label": "1차 분할매수 (단기눌림)",
            "seed_pct": 25,
            "price": b1_px,
            "diff_pct": round((b1_px - cur_price) / cur_price * 100.0, 1),
            "desc": f"당일·직전 눌림 지지({b1_px:,}원) 1차 진입",
        },
        {
            "step": 2,
            "label": "2차 분할매수 (1개월저점)",
            "seed_pct": 25,
            "price": b2_px,
            "diff_pct": round((b2_px - cur_price) / cur_price * 100.0, 1),
            "desc": f"최근 1개월 최저({low_1m:,}원) 부근 핵심 지지선",
        },
        {
            "step": 3,
            "label": "3차 분할매수 (이탈방어)",
            "seed_pct": 25,
            "price": b3_px,
            "diff_pct": round((b3_px - cur_price) / cur_price * 100.0, 1),
            "desc": f"1개월 저점 이탈 시 평단 낮추기 ({b3_px:,}원)",
        },
        {
            "step": 4,
            "label": "4차 분할매수 (예비현금)",
            "seed_pct": 25,
            "price": b4_px,
            "diff_pct": round((b4_px - cur_price) / cur_price * 100.0, 1),
            "desc": "투매·급락 과매도 구간 최종 예비시드 투입",
        },
    ]

    s1_raw = max(cur_price * 1.05, ma20 if ma20 > cur_price * 1.02 else cur_price * 1.055)
    s1_px = round_krx_tick(s1_raw)

    s2_raw = max(s1_px * 1.06, cur_price * 1.115)
    s2_px = round_krx_tick(s2_raw)

    s3_raw = max(s2_px * 1.07, min(high_1m, cur_price * 1.21))
    if s3_raw <= s2_px * 1.04:
        s3_raw = s2_px * 1.07
    s3_px = round_krx_tick(s3_raw)

    s4_raw = max(s3_px * 1.12, min(max(ma60, ma120), cur_price * 1.38))
    if s4_raw <= s3_px * 1.06:
        s4_raw = s3_px * 1.12
    s4_px = round_krx_tick(s4_raw)

    sell_levels = [
        {
            "step": 1,
            "label": "1차 일부익절 (단기반등)",
            "hold_pct": 25,
            "price": s1_px,
            "diff_pct": round((s1_px - cur_price) / cur_price * 100.0, 1),
            "desc": f"20일선({int(round(ma20)):,}원) 부근 첫 반등 시 원금 일부 회수",
        },
        {
            "step": 2,
            "label": "2차 일부익절 (매물돌파)",
            "hold_pct": 25,
            "price": s2_px,
            "diff_pct": round((s2_px - cur_price) / cur_price * 100.0, 1),
            "desc": "단기 매물대 돌파 후 수익 확정 · 현금 비중 확대",
        },
        {
            "step": 3,
            "label": "3차 일부익절 (박스상단)",
            "hold_pct": 25,
            "price": s3_px,
            "diff_pct": round((s3_px - cur_price) / cur_price * 100.0, 1),
            "desc": f"최근 1개월 고점({high_1m:,}원) 저항권 분할 청산",
        },
        {
            "step": 4,
            "label": "4차 핵심익절 (중기추세)",
            "hold_pct": 25,
            "price": s4_px,
            "diff_pct": round((s4_px - cur_price) / cur_price * 100.0, 1),
            "desc": f"60·120일선({int(round(ma60)):,}~{int(round(ma120)):,}원) 추세 복귀 목표",
        },
    ]

    ma20_gap = ((cur_price - ma20) / max(1, ma20)) * 100.0
    buy_score = 50
    sell_score = 50

    if pos_6m <= 15:
        buy_score += 22
    elif pos_6m <= 30:
        buy_score += 12
    elif pos_6m >= 75:
        sell_score += 22

    if ma20_gap <= -4.0:
        buy_score += 14
    elif ma20_gap >= 5.0:
        sell_score += 15

    frgn_net = quote_info.get("frgn_net", 0)
    orgn_net = quote_info.get("orgn_net", 0)
    prog_net = quote_info.get("prog_net", 0)
    if frgn_net <= -2000000:
        buy_score -= 12
    elif frgn_net >= 500000:
        buy_score += 8

    if orgn_net >= 500000:
        buy_score += 5

    buy_score = max(10, min(95, int(round(buy_score))))
    sell_score = max(10, min(95, int(round(sell_score))))

    if buy_score >= 68:
        action_code = "BUY_ZONE"
        action_badge = "🔵 낮을 때 일부 분할매수 구간"
        action_desc = (
            f"6개월 위치 {pos_6m:.0f}% · 20일선 이격 {ma20_gap:.1f}% 눌림 영역입니다. "
            f"외국인 수급({frgn_net:+,}주)을 확인하며 1차({b1_px:,}원)·2차({b2_px:,}원)에 시드 25%씩 나눠 진입하세요."
        )
    elif sell_score >= 68:
        action_code = "SELL_ZONE"
        action_badge = "🔴 높을 때 일부 분할매도 구간"
        action_desc = (
            f"단기 반등 및 저항권 접근 구간입니다. 1차({s1_px:,}원)·2차({s2_px:,}원)에서 보유 물량의 25%씩 일부 익절해 현금을 확보하세요."
        )
    else:
        action_code = "HOLD_WATCH"
        action_badge = "🟡 중립 관망 · 기준선 대기 구간"
        action_desc = (
            f"현재가({cur_price:,}원)는 1차 매수선({b1_px:,}원)과 1차 익절선({s1_px:,}원) 사이 중립 구간입니다. 지정된 가격 도달 전까지 현금을 유지하세요."
        )

    return {
        "code": STOCK_CODE,
        "name": STOCK_NAME,
        "trade_date": trade_date,
        "updated_at": now_kst().strftime("%Y-%m-%d %H:%M:%S"),
        "price": cur_price,
        "change_pct": round(change_pct, 2),
        "nxt_price": quote_info.get("nxt_price", 0),
        "nxt_change_pct": round(quote_info.get("nxt_change_pct", 0.0), 2),
        "market_status": quote_info.get("market_status", ""),
        "buy_score": buy_score,
        "sell_score": sell_score,
        "action_code": action_code,
        "action_badge": action_badge,
        "action_desc": action_desc,
        "defense_price": defense_price,
        "moving_averages": {
            "ma20": round(ma20, 1),
            "ma60": round(ma60, 1),
            "ma120": round(ma120, 1),
            "ma200": round(ma200, 1),
            "ma20_gap_pct": round(ma20_gap, 2),
        },
        "range_stats": {
            "high_1m": high_1m,
            "low_1m": low_1m,
            "high_3m": high_3m,
            "low_3m": low_3m,
            "high_6m": high_6m,
            "low_6m": low_6m,
            "high_12m": high_12m,
            "low_12m": low_12m,
            "pos_1m": round(pos_1m, 1),
            "pos_6m": round(pos_6m, 1),
            "pos_12m": round(pos_12m, 1),
            "avg_range_20d": round(avg_range_20d, 2),
        },
        "supply": {
            "frgn_net": frgn_net,
            "orgn_net": orgn_net,
            "prog_net": prog_net,
            "bid_tot": quote_info.get("bid_tot", 0),
            "ask_tot": quote_info.get("ask_tot", 0),
        },
        "intraday_timeframes": tf_signals,
        "buy_levels": buy_levels,
        "sell_levels": sell_levels,
    }


def fetch_indices_and_history():
    """주요 지수·환율 수집 및 1년 시황 누적"""
    targets = [
        ("KOSPI", "https://m.stock.naver.com/api/index/KOSPI/basic"),
        ("KOSDAQ", "https://m.stock.naver.com/api/index/KOSDAQ/basic"),
        ("코스피200 선물", "https://m.stock.naver.com/api/index/KPI200/basic"),
        ("원/달러 환율", "https://m.stock.naver.com/api/marketindex/exchange/FX_USDKRW"),
        ("나스닥 100 선물", "https://api.stock.naver.com/index/.NDX/basic"),
        ("DOW JONES", "https://api.stock.naver.com/index/.DJI/basic"),
        ("NASDAQ", "https://api.stock.naver.com/index/.IXIC/basic"),
        ("S&P 500", "https://api.stock.naver.com/index/.INX/basic"),
    ]
    items = []
    for name, url in targets:
        try:
            r = requests.get(url, headers=HEADERS, timeout=8)
            if r.status_code != 200:
                continue
            j = r.json()
            px = j.get("closePrice") or j.get("calcPrice") or "-"
            rt_num = safe_float(j.get("fluctuationsRatio", 0.0))
            sign = "+" if rt_num > 0 else ""
            items.append({
                "name": name,
                "price": str(px),
                "rate": f"{sign}{rt_num:.2f}%",
                "rate_num": round(rt_num, 2),
            })
        except Exception:
            continue

    save_json(os.path.join(DATA_DIR, "indices.json"), {
        "updated_at": now_kst().strftime("%Y-%m-%d %H:%M:%S"),
        "items": items,
    })

    mkt_hist_path = os.path.join(DATA_DIR, "market_history_1y.json")
    mkt_hist = load_json(mkt_hist_path, {"items": []})
    today_s = now_kst().strftime("%Y-%m-%d")
    by_dt = {x["date"]: x for x in mkt_hist.get("items", []) if x.get("date")}
    by_dt[today_s] = {"date": today_s, "indices": items}
    sorted_m = [by_dt[d] for d in sorted(by_dt.keys())[-365:]]
    save_json(mkt_hist_path, {
        "updated_at": now_kst().strftime("%Y-%m-%d %H:%M:%S"),
        "count": len(sorted_m),
        "items": sorted_m,
    })
    log(f"[MKT-1Y-SYNC] 시장 시황 히스토리 누적 완료 -> {len(sorted_m)}일")


def is_relevant_samsung_news(title, body):
    """삼성전자 주가·실적·반도체·거시 관련 기사만 선별하고 무관한 앱/생활 통계 기사 제외"""
    t = title or ""
    tb = (title or "") + " " + (body or "")

    block_title_kws = ("용돈벌이", "앱테크", "캐시워크", "틱톡", "테무", "당근", "숏폼", "은퇴 교사", "걸음 수")
    if any(bk in t for bk in block_title_kws):
        return False

    core_title_kws = (
        "삼성전자", "삼성", "반도체", "HBM", "파운드리", "메모리", "D램", "낸드",
        "갤럭시", "이재용", "엔비디아", "TSMC", "SK하이닉스", "코스피", "외국인", "환율", "실적"
    )
    if any(ck in t for ck in core_title_kws):
        return True

    if ("삼성전자" in tb or "반도체" in tb or "HBM" in tb) and not any(bk in tb for bk in block_title_kws):
        return True

    return False


def fetch_dart_and_news():
    """
    1) 공시 + 삼성전자 핵심 뉴스 수집
    2) data/news_archive.json에 영구 누적 저장 (이전 뉴스 삭제하지 않고 누적 병합, 최대 500건 유지)
    """
    archive_path = os.path.join(DATA_DIR, "news_archive.json")
    prev_archive = load_json(archive_path, {"items": []})
    archived_map = {}
    for old_n in prev_archive.get("items", []):
        k = (old_n.get("title") or "").strip()
        if k:
            archived_map[k] = old_n

    fresh_items = []

    if DART_API_KEY:
        try:
            bgn = (now_kst() - timedelta(days=30)).strftime("%Y%m%d")
            end = now_kst().strftime("%Y%m%d")
            dart_url = (
                f"https://opendart.fss.or.kr/api/list.json?crtfc_key={DART_API_KEY}"
                f"&corp_code=00126380&bgn_de={bgn}&end_de={end}&page_count=10"
            )
            rd = requests.get(dart_url, timeout=10).json()
            for row in rd.get("list", [])[:6]:
                r_dt = row.get("rcept_dt", "")
                dt_disp = f"{r_dt[4:6]}/{r_dt[6:8]}" if len(r_dt) == 8 else r_dt
                rcp_no = row.get("rcept_no", "")
                fresh_items.append({
                    "source": "DART 공시",
                    "time": dt_disp,
                    "ts_key": r_dt or now_kst().strftime("%Y%m%d%H%M"),
                    "title": row.get("report_nm", ""),
                    "summary": row.get("flr_nm", "삼성전자"),
                    "url": f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcp_no}" if rcp_no else "",
                })
        except Exception as e:
            log(f"[DART-WARN] OpenDART 공시 수집 예외: {e}")

    if not any(x.get("source") == "DART 공시" for x in fresh_items):
        try:
            n_disc_url = f"https://finance.naver.com/item/news_notice.naver?code={STOCK_CODE}&page=1"
            r_disc = requests.get(n_disc_url, headers=HEADERS, timeout=10)
            if r_disc.status_code == 200:
                soup_d = BeautifulSoup(r_disc.text, "html.parser")
                for tr in soup_d.select("table tr"):
                    a_tag = tr.select_one("td.title a") or tr.select_one("a[href*='news_read']") or tr.select_one("a[href*='dart']")
                    if not a_tag:
                        continue
                    d_title = a_tag.get_text().strip()
                    href = a_tag.get("href", "").strip()
                    if href.startswith("/"):
                        href = "https://finance.naver.com" + href
                    tds = tr.select("td")
                    flr = tds[1].get_text().strip() if len(tds) > 1 else "삼성전자"
                    dt_txt = tds[-1].get_text().strip() if len(tds) > 2 else ""
                    digits_d = re.sub(r"\D", "", dt_txt)
                    t_disp = f"{digits_d[4:6]}/{digits_d[6:8]}" if len(digits_d) >= 8 else dt_txt
                    if d_title:
                        fresh_items.append({
                            "source": "전자공시",
                            "time": t_disp,
                            "ts_key": digits_d or now_kst().strftime("%Y%m%d%H%M"),
                            "title": d_title,
                            "summary": flr,
                            "url": href,
                        })
                    if len([x for x in fresh_items if x.get("source") == "전자공시"]) >= 5:
                        break
        except Exception as e:
            log(f"[DISC-WARN] 공시 보완 수집 예외: {e}")

    seen_titles = {x["title"] for x in fresh_items}
    try:
        n_url = f"https://m.stock.naver.com/api/news/stock/{STOCK_CODE}?pageSize=30&page=1"
        rn = requests.get(n_url, headers=HEADERS, timeout=10)
        if rn.status_code == 200:
            j_news = rn.json()
            raw_list = j_news if isinstance(j_news, list) else (j_news.get("items") or j_news.get("newsList") or [])
            for block in raw_list:
                sub_items = block.get("items") if isinstance(block, dict) and "items" in block else [block]
                for art in sub_items:
                    if not isinstance(art, dict):
                        continue
                    title = BeautifulSoup(str(art.get("tit") or art.get("title") or ""), "html.parser").get_text().strip()
                    body = BeautifulSoup(str(art.get("subcontent") or art.get("summary") or art.get("body") or ""), "html.parser").get_text().strip()
                    if not title or title in seen_titles:
                        continue
                    if not is_relevant_samsung_news(title, body):
                        continue
                    seen_titles.add(title)
                    office = art.get("ohnm") or art.get("officeName") or art.get("press") or "속보"

                    dt_raw = str(art.get("datetime") or art.get("dt") or art.get("regDate") or "").strip()
                    digits = re.sub(r"\D", "", dt_raw)
                    if len(digits) >= 12:
                        t_disp = f"{digits[4:6]}/{digits[6:8]} {digits[8:10]}:{digits[10:12]}"
                    elif len(digits) >= 8:
                        t_disp = f"{digits[4:6]}/{digits[6:8]}"
                    else:
                        t_disp = dt_raw[:16]

                    oid = str(art.get("officeId") or art.get("oid") or "").strip()
                    aid = str(art.get("articleId") or art.get("aid") or "").strip()
                    direct_url = str(art.get("link") or art.get("mobileUrl") or art.get("url") or "").strip()

                    if direct_url.startswith("http"):
                        link = direct_url
                    elif oid and aid:
                        link = f"https://n.news.naver.com/mnews/article/{oid}/{aid}"
                    else:
                        link = f"https://m.search.naver.com/search.naver?where=m_news&query={urllib.parse.quote(title)}"

                    fresh_items.append({
                        "source": office,
                        "time": t_disp,
                        "ts_key": digits or now_kst().strftime("%Y%m%d%H%M"),
                        "title": title,
                        "summary": body[:110],
                        "url": link,
                    })
                    if len(fresh_items) >= 25:
                        break
                if len(fresh_items) >= 25:
                    break
    except Exception as e:
        log(f"[NEWS-WARN] 뉴스 수집 예외: {e}")

    for item in fresh_items:
        k = (item.get("title") or "").strip()
        if not k:
            continue
        prev = archived_map.get(k)
        if prev:
            if not item.get("time") and prev.get("time"):
                item["time"] = prev["time"]
            if not item.get("url") and prev.get("url"):
                item["url"] = prev["url"]
        archived_map[k] = item

    merged_all = sorted(
        archived_map.values(),
        key=lambda x: str(x.get("ts_key") or ""),
        reverse=True,
    )[:500]

    save_json(archive_path, {
        "updated_at": now_kst().strftime("%Y-%m-%d %H:%M:%S"),
        "count": len(merged_all),
        "items": merged_all,
    })

    display_items = merged_all[:50]
    save_json(os.path.join(DATA_DIR, "news.json"), {
        "updated_at": now_kst().strftime("%Y-%m-%d %H:%M:%S"),
        "count": len(display_items),
        "archive_total": len(merged_all),
        "items": display_items,
    })
    log(f"[NEWS-DBG] 삼성전자 핵심 뉴스 영구누적 완료 -> 화면 {len(display_items)}건 / 전체누적 {len(merged_all)}건")


def update_swing_history_and_review(swing_data, daily_bars):
    """
    동일 거래일 스냅샷 갱신 및 장기 스윙 복기·AI 공유 멘트 생성 (v29.5 종가 기준 방어선 이탈 판정)
    - 적중(win): 추적 기간 내 일봉 최고가(high) >= 1차 일부익절가(s1)
    - 예측 실패(loss): 1차 익절 미도달 상태에서 일봉 종가(close) < 방어선(defense) 마감
    """
    hist_path = os.path.join(DATA_DIR, "samsung_swing_history.json")
    hist = load_json(hist_path, {"items": []})
    items = hist.get("items", [])

    td = swing_data["trade_date"]
    sup = swing_data["supply"]
    tf3 = swing_data["intraday_timeframes"].get("3m", {})
    b_lv = swing_data["buy_levels"]
    s_lv = swing_data["sell_levels"]

    new_snap = {
        "date": td,
        "price": swing_data["price"],
        "buy_score": swing_data["buy_score"],
        "sell_score": swing_data["sell_score"],
        "action_badge": swing_data["action_badge"],
        "b1": b_lv[0]["price"],
        "b2": b_lv[1]["price"],
        "s1": s_lv[0]["price"],
        "s2": s_lv[1]["price"],
        "defense": swing_data["defense_price"],
        "pos_6m": swing_data["range_stats"]["pos_6m"],
        "ma20_gap": swing_data["moving_averages"]["ma20_gap_pct"],
        "frgn_net": sup["frgn_net"],
        "orgn_net": sup["orgn_net"],
        "tf3_summary": tf3.get("summary", ""),
        "tf3_bars": tf3.get("bar_count", 0),
    }

    replaced = False
    for idx, old in enumerate(items):
        if old.get("date") == td:
            items[idx] = new_snap
            replaced = True
            break
    if not replaced:
        items.append(new_snap)

    items = sorted(items, key=lambda x: x.get("date", ""))[-90:]
    save_json(hist_path, {"updated_at": swing_data["updated_at"], "items": items})

    latest_close = daily_bars[-1]["close"]
    latest_high = daily_bars[-1]["high"]
    latest_low = daily_bars[-1]["low"]

    win_cnt = 0
    loss_cnt = 0
    for sn in items:
        s_dt = sn["date"]
        after_bars = [b for b in daily_bars if b["date"] >= s_dt]
        if not after_bars:
            continue
        max_h = max(b["high"] for b in after_bars)
        min_close = min(b["close"] for b in after_bars)
        if max_h >= sn["s1"]:
            win_cnt += 1
        elif min_close < sn["defense"]:
            loss_cnt += 1

    total_cnt = len(items)
    win_rate = round((win_cnt / total_cnt) * 100.0, 1) if total_cnt > 0 else 0.0

    cur_sn = items[-1]
    after_cur = [b for b in daily_bars if b["date"] >= cur_sn["date"]]
    tr_h = max((b["high"] for b in after_cur), default=latest_high)
    tr_l = min((b["low"] for b in after_cur), default=latest_low)
    tr_min_close = min((b["close"] for b in after_cur), default=latest_close)
    base_p = max(1, cur_sn["price"])
    h_pct = (tr_h - base_p) / base_p * 100.0
    l_pct = (tr_l - base_p) / base_p * 100.0
    c_pct = (latest_close - base_p) / base_p * 100.0

    if tr_h >= cur_sn["s1"]:
        verdict_txt = f"🎯 1차 일부익절({cur_sn['s1']:,}원) 도달 성공 (적중)"
    elif tr_min_close < cur_sn["defense"]:
        verdict_txt = f"⚠️ 종가 기준 방어선({cur_sn['defense']:,}원) 이탈 (최저종가 {tr_min_close:,}원) — 예측 실패 복기 대상"
    else:
        verdict_txt = f"⏳ 스윙진행중 ({len(after_cur)}일차 {c_pct:+.2f}% · 종가 방어선 유지)"

    ai_prompt = "\n".join([
        f"================ [삼성전자(005930) 장기스윙 복기 리포트 · {cur_sn['date']}] ================",
        f"1. 당시 판단: {cur_sn['action_badge']} (KRX기준가 {base_p:,}원 | 매수점수 {cur_sn['buy_score']}점 / 매도점수 {cur_sn['sell_score']}점)",
        f"2. 설정 구간: 1차분할매수 {cur_sn['b1']:,}원 / 2차 {cur_sn['b2']:,}원 | 1차일부익절 {cur_sn['s1']:,}원 / 2차 {cur_sn['s2']:,}원 | 종가방어선 {cur_sn['defense']:,}원",
        f"3. 당시 지표: 6개월위치 {cur_sn['pos_6m']:.1f}% | 20일선이격 {cur_sn['ma20_gap']:+.2f}% | 외국인 {cur_sn['frgn_net']:+,}주 · 기관 {cur_sn['orgn_net']:+,}주",
        f"4. 분봉 흐름: {cur_sn['tf3_summary']} ({cur_sn['tf3_bars']}봉)",
        f"5. 실제 결과({len(after_cur)}영업일 추적): 고가 {tr_h:,}원({h_pct:+.2f}%) · 저가 {tr_l:,}원({l_pct:+.2f}%) · 최근종가 {latest_close:,}원({c_pct:+.2f}%)",
        f"6. 최종 판정(종가 방어선 기준): {verdict_txt}",
        "==================================================================================",
        "[AI 요청사항] 위 삼성전자 장기 스윙·분할 매수/매도 복기 데이터를 바탕으로, 분할 간격·매수/매도 점수 기준선·수급/분봉 필터 중 무엇을 어떻게 수정할지 제안해 주세요."
    ])

    save_json(os.path.join(DATA_DIR, "review.json"), {
        "updated_at": swing_data["updated_at"],
        "summary": {
            "total": total_cnt,
            "win": win_cnt,
            "loss": loss_cnt,
            "winRate": win_rate,
        },
        "briefing": f"삼성전자(005930) 장기 스윙 복기 {total_cnt}건 (적중 {win_cnt} · 종가이탈 실패 {loss_cnt} · 적중률 {win_rate}%)",
        "ai_share_prompt": ai_prompt,
    })


def main():
    log("=== 삼성전자(005930) KRX 기준가 우선 · 1년치 누적 · 종가 방어선 복기 수집 시작 (v29.5) ===")
    daily_bars = fetch_samsung_daily_1y()
    if not daily_bars:
        log("[ERROR] 일봉 데이터가 비어 있어 중단합니다.")
        return

    trade_ymd = daily_bars[-1]["date"].replace("-", "")
    quote_info = fetch_realtime_quote_and_supply()
    bars_1m = fetch_intraday_1m_bars(trade_ymd)
    tf_signals = build_timeframe_signals(bars_1m)

    swing_data = build_realistic_swing_plan(daily_bars, quote_info, tf_signals)
    save_json(os.path.join(DATA_DIR, "samsung_swing.json"), swing_data)

    fetch_indices_and_history()
    fetch_dart_and_news()
    update_swing_history_and_review(swing_data, daily_bars)
    log("=== 삼성전자(005930) 전용 데이터 생성 완료 (v29.5 종가 방어선 판정 적용) ===")


if __name__ == "__main__":
    main()

