#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GoldStockInfo 자동 데이터 수집 및 삼성전자(005930) 전용 장기 스윙 · 분할 매수/매도 · 차트도우미 추격변동 파이프라인 (v26)
- 오늘 날짜 기준 이전 최소 1년치(370일 달력일 / 약 250거래일) 삼성전자 일봉(data/samsung_daily_1y.json) 및
  주요 시장 지수·환율·반도체지수 시황(data/market_history_1y.json) 초기 백필 + 일별 증분 누적 저장
- 타깃 단일화: 삼성전자(005930) 주력 · 며칠~수개월 장기 스윙 보유 관점 (당일 강제청산 제거)
- 그리드 분할 매수/매도 엔진: 1년치 일봉 추세(5/10/20/60/120/200이평·연중고저위치·20일진폭) 기반 1~4차 분할 매수 및 일부 분할 매도 구간 산출
- 차트도우미 25 로직 이식: 키움 1/3/5/10분봉 박스권·상방돌파·바가지눌림·5/10이평선행신호·호가잔량·외국인/기관/프로그램 수급 정밀 추적
- 예측 실패 시 AI 공유용 복기 멘트 자동 생성 (원엽 님이 복사하여 바로 개선점 진단 가능)
"""

import os
import re
import json
from datetime import datetime, timedelta, timezone
import requests
from bs4 import BeautifulSoup

KST = timezone(timedelta(hours=9))
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# 환경변수 우선 + 미설정 시 기본 폴백 키 적용
DEFAULT_KIWOOM_APPKEY = "v9GN71Ix3xzXmTDjQCfxjRwL-Q8DmnDEnTmH7ngKt6A"
DEFAULT_KIWOOM_SECRET = "Fp3Ur0WAlHX9bEiwUKygcDM50NmpVxzWl5RW4Bdvo1A"
DEFAULT_DART_API_KEY = "847518aa4784782380d7810de3c6809a0adaca84"

TARGET_CODE = "005930"
TARGET_NAME = "삼성전자"
TARGET_CORP_CODE = "00126380"  # DART 고유번호 (삼성전자)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://finance.naver.com/",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}

POSITIVE_CATALYST_KW = [
    "수주", "공급계약", "계약 체결", "독점", "최초 개발", "상용화", "승인", "HBM",
    "파운드리", "양산", "흑자전환", "사상 최대", "어닝 서프라이즈", "대규모 투자",
    "합작", "MOU", "국책과제", "특허", "수출", "지분 확보", "자사주", "배당", "AI칩"
]

NEGATIVE_NOISE_KW = [
    "급락", "하락", "손실", "적자", "유출", "해지", "중단", "우려", "악재",
    "유상증자", "횡령", "배임", "공매도 과열", "순유출", "소송", "리콜", "파업"
]

SAMSUNG_FILTER_KW = [
    "삼성전자", "삼전", "005930", "HBM", "D램", "낸드", "파운드리", "반도체",
    "이재용", "갤럭시", "AI칩", "메모리", "코스피", "외국인"
]

BACKFILL_CALENDAR_DAYS = 380  # 오늘 기준 최소 1년치(약 250~260거래일) 확보용 달력 일수
MAX_CANDLE_COUNT = 260        # 1년(약 250~260거래일) 일봉 분석

# 차트도우미 25 분석 파라미터 이식
ANALYSIS_TIMEFRAMES = (1, 3, 5, 10)
DEFAULT_BREAKOUT_MIN_PCT = 0.6
DEFAULT_VOL_MULT_MIN = 1.5
SCALPING_HOLD_BARS = 2
PULLBACK_LOOKBACK_BARS = 36
PULLBACK_MIN_DROP_PCT = 1.00
PULLBACK_MAX_DROP_PCT = 5.50
PULLBACK_MIN_BASE_BARS = 2


def log(msg: str):
    now = datetime.now(KST).strftime("%H:%M:%S")
    print(f"[{now}] {msg}", flush=True)


def save_json(filename: str, payload):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def load_json(filename: str, default=None):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def safe_float(val, default=0.0):
    if val is None:
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = re.sub(r"[^0-9.\-]", "", str(val))
    try:
        return float(s) if s not in ("", "-", ".", "-.") else default
    except Exception:
        return default


def safe_int(val, default=0):
    return int(round(safe_float(val, float(default))))


def format_signed_qty(val):
    v = int(round(float(val or 0.0)))
    return f"+{v:,}" if v > 0 else f"{v:,}"


def get_kiwoom_credentials():
    appkey = (os.getenv("KIWOOM_APPKEY") or os.getenv("KIWOOM_APP_KEY") or DEFAULT_KIWOOM_APPKEY).strip()
    secret = (os.getenv("KIWOOM_SECRET") or os.getenv("KIWOOM_SECRETKEY") or os.getenv("KIWOOM_APP_SECRET") or DEFAULT_KIWOOM_SECRET).strip()
    return appkey, secret


def get_kiwoom_token():
    appkey, secret = get_kiwoom_credentials()
    if not appkey or not secret:
        return None
    try:
        resp = requests.post(
            "https://api.kiwoom.com/oauth2/token",
            headers={"Content-Type": "application/json;charset=UTF-8"},
            json={
                "grant_type": "client_credentials",
                "appkey": appkey,
                "secretkey": secret,
            },
            timeout=8,
        )
        data = resp.json()
        token = data.get("token") or data.get("access_token")
        if token:
            log("[KIWOOM-DBG] 키움 API 토큰 발급 성공")
            return token
        msg = data.get("return_msg") or data.get("message") or str(data)
        log(f"[KIWOOM-DBG] 키움 토큰 미발급 -> {msg}")
    except Exception as e:
        log(f"[KIWOOM-DBG] 키움 토큰 예외 -> {e}")
    return None


def _fetch_naver_daily_range(code: str, start_ymd: str, end_ymd: str):
    """네이버 일봉 시세 API로 지정 기간(start_ymd ~ end_ymd) 전체 일봉 조회"""
    try:
        url = (
            f"https://api.finance.naver.com/siseJson.naver?symbol={code}"
            f"&requestType=1&startTime={start_ymd}&endTime={end_ymd}&timeframe=day"
        )
        resp = requests.get(url, headers=HEADERS, timeout=10)
        text = resp.text.strip()
        lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith('["20')]
        candles = []
        for ln in lines:
            parts = [p.strip().strip('"').strip("'") for p in ln.strip("[]").split(",")]
            if len(parts) >= 6 and len(parts[0]) == 8:
                d = parts[0]
                dt_fmt = f"{d[:4]}-{d[4:6]}-{d[6:8]}"
                o = safe_int(parts[1])
                h = safe_int(parts[2])
                l = safe_int(parts[3])
                c = safe_int(parts[4])
                v = safe_int(parts[5])
                amt_eok = int(round((c * v) / 100_000_000)) if (c > 0 and v > 0) else 0
                if c > 0:
                    candles.append({
                        "date": dt_fmt, "open": o, "high": h, "low": l,
                        "close": c, "volume": v, "amount_eok": amt_eok
                    })
        candles.sort(key=lambda x: x["date"])
        return candles
    except Exception:
        return []


def _fetch_kiwoom_daily_range(code: str, kiwoom_token: str, min_date_fmt: str, max_pages: int = 5):
    """키움 ka10081 연속 조회로 min_date_fmt(YYYY-MM-DD) 이전까지 일봉 수집"""
    if not kiwoom_token:
        return []
    today_ymd = datetime.now(KST).strftime("%Y%m%d")
    appkey, secret = get_kiwoom_credentials()
    collected = []
    cont_yn = "N"
    next_key = ""
    try:
        for _page in range(max_pages):
            hdrs = {
                "Content-Type": "application/json;charset=UTF-8",
                "authorization": f"Bearer {kiwoom_token}",
                "appkey": appkey,
                "appsecret": secret,
                "api-id": "ka10081",
            }
            if cont_yn == "Y" and next_key:
                hdrs["cont-yn"] = "Y"
                hdrs["next-key"] = next_key

            resp = requests.post(
                "https://api.kiwoom.com/api/dostk/chart",
                headers=hdrs,
                json={
                    "stk_cd": code,
                    "base_dt": today_ymd,
                    "upd_stkpc_tp": "1",
                },
                timeout=8,
            )
            data = resp.json()
            rows = data.get("stk_dt_pole_chart_qry") or data.get("output2") or []
            if not rows:
                break
            oldest_dt = "9999-99-99"
            for r in rows:
                dt_raw = str(r.get("dt") or r.get("stck_bsop_date") or "").strip()
                if len(dt_raw) == 8:
                    dt_fmt = f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]}"
                else:
                    continue
                if dt_fmt < oldest_dt:
                    oldest_dt = dt_fmt
                o = abs(safe_int(r.get("open_pric") or r.get("stck_oprc")))
                h = abs(safe_int(r.get("high_pric") or r.get("stck_hgpr")))
                l = abs(safe_int(r.get("low_pric") or r.get("stck_lwpr")))
                c = abs(safe_int(r.get("cur_prc") or r.get("stck_clpr")))
                v = abs(safe_int(r.get("trde_qty") or r.get("acml_vol")))
                amt = abs(safe_int(r.get("trde_prica") or r.get("acml_tr_pbmn")))
                if amt == 0 and c > 0 and v > 0:
                    amt = int((c * v) / 100_000_000)
                else:
                    amt = int(amt / 100) if amt > 10_000_000 else amt
                if c > 0:
                    collected.append({
                        "date": dt_fmt, "open": o, "high": h, "low": l,
                        "close": c, "volume": v, "amount_eok": amt
                    })
            if oldest_dt <= min_date_fmt:
                break
            cont_yn = str(resp.headers.get("cont-yn") or "N").strip()
            next_key = str(resp.headers.get("next-key") or "").strip()
            if cont_yn != "Y" or not next_key:
                break
    except Exception:
        pass

    dedup = {x["date"]: x for x in collected}
    return sorted(dedup.values(), key=lambda x: x["date"])


def sync_samsung_1y_daily_history(kiwoom_token: str = None):
    """
    오늘 날짜 기준 이전 최소 1년치(380일 달력일 / 약 250~260거래일) 삼성전자 일봉을 확보하고,
    data/samsung_daily_1y.json 에 영구 누적 저장(이미 저장된 과거 데이터 보존 + 신규 일봉 병합)합니다.
    """
    now = datetime.now(KST)
    today_ymd = now.strftime("%Y%m%d")
    one_year_ago_dt = now - timedelta(days=BACKFILL_CALENDAR_DAYS)
    one_year_ago_ymd = one_year_ago_dt.strftime("%Y%m%d")
    one_year_ago_fmt = one_year_ago_dt.strftime("%Y-%m-%d")

    stored = load_json("samsung_daily_1y.json", default={}) or {}
    existing_items = stored.get("items") if isinstance(stored.get("items"), list) else []
    by_date = {
        x["date"]: x for x in existing_items
        if isinstance(x, dict) and x.get("date") and safe_int(x.get("close")) > 0
    }

    need_full_backfill = (len(by_date) < 220) or (min(by_date.keys()) > (now - timedelta(days=355)).strftime("%Y-%m-%d"))

    if need_full_backfill:
        log(f"[1Y-BACKFILL] 삼성전자(005930) 오늘({now.strftime('%Y-%m-%d')}) 기준 이전 1년치({one_year_ago_fmt}~) 일봉 초기 백필 시작")
        naver_1y = _fetch_naver_daily_range(TARGET_CODE, one_year_ago_ymd, today_ymd)
        for row in naver_1y:
            by_date[row["date"]] = row

        kw_1y = _fetch_kiwoom_daily_range(TARGET_CODE, kiwoom_token, min_date_fmt=one_year_ago_fmt, max_pages=5)
        for row in kw_1y:
            by_date[row["date"]] = row
    else:
        # 이미 1년치 이상 축적되어 있으면 최근 15영업일 구간만 조회해 빠진 날짜 및 오늘 당일봉 갱신
        recent_start_ymd = (now - timedelta(days=20)).strftime("%Y%m%d")
        recent_naver = _fetch_naver_daily_range(TARGET_CODE, recent_start_ymd, today_ymd)
        for row in recent_naver:
            by_date[row["date"]] = row

        recent_kw = _fetch_kiwoom_daily_range(
            TARGET_CODE,
            kiwoom_token,
            min_date_fmt=(now - timedelta(days=20)).strftime("%Y-%m-%d"),
            max_pages=1,
        )
        for row in recent_kw:
            by_date[row["date"]] = row

    ordered_all = sorted(by_date.values(), key=lambda x: x["date"])
    if ordered_all:
        payload = {
            "updated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "code": TARGET_CODE,
            "name": TARGET_NAME,
            "start_date": ordered_all[0]["date"],
            "end_date": ordered_all[-1]["date"],
            "total_days": len(ordered_all),
            "items": ordered_all,
        }
        save_json("samsung_daily_1y.json", payload)
        log(
            f"[1Y-SYNC] 삼성전자 일봉 누적 저장 완료 -> 총 {len(ordered_all)}거래일 "
            f"({ordered_all[0]['date']} ~ {ordered_all[-1]['date']})"
        )
    return ordered_all


def _fetch_naver_index_history_range(symbol: str, start_ymd: str, end_ymd: str):
    """네이버 지수 일봉 API로 지정 기간(1년치) KOSPI / KOSDAQ / KPI200 히스토리 조회"""
    try:
        url = (
            f"https://api.finance.naver.com/siseJson.naver?symbol={symbol}"
            f"&requestType=1&startTime={start_ymd}&endTime={end_ymd}&timeframe=day"
        )
        resp = requests.get(url, headers=HEADERS, timeout=10)
        lines = [ln.strip() for ln in resp.text.splitlines() if ln.strip().startswith('["20')]
        out = {}
        for ln in lines:
            parts = [p.strip().strip('"').strip("'") for p in ln.strip("[]").split(",")]
            if len(parts) >= 5 and len(parts[0]) == 8:
                d = parts[0]
                dt_fmt = f"{d[:4]}-{d[4:6]}-{d[6:8]}"
                c = round(safe_float(parts[4]), 2)
                if c > 0:
                    out[dt_fmt] = c
        return out
    except Exception:
        return {}


def _fetch_naver_world_or_fx_history(api_url_tmpl: str, pages: int = 14):
    """네이버 모바일 시황/해외지수 일별 히스토리 페이지네이션 조회 (14페이지 * 20일 ≈ 280거래일)"""
    out = {}
    for pg in range(1, pages + 1):
        try:
            url = api_url_tmpl.format(page=pg)
            resp = requests.get(url, headers=HEADERS, timeout=7)
            if resp.status_code != 200:
                break
            data = resp.json()
            rows = data if isinstance(data, list) else (data.get("items") or data.get("result") or data.get("list") or [])
            if not rows:
                break
            for r in rows:
                if not isinstance(r, dict):
                    continue
                raw_dt = re.sub(r"[^0-9]", "", str(r.get("localTradedAt") or r.get("tradedAt") or r.get("dt") or ""))
                if len(raw_dt) >= 8:
                    dt_fmt = f"{raw_dt[:4]}-{raw_dt[4:6]}-{raw_dt[6:8]}"
                else:
                    continue
                px = safe_float(r.get("closePrice") or r.get("calcPrice") or r.get("nowVal") or 0.0)
                if px > 0:
                    out[dt_fmt] = round(px, 2)
        except Exception:
            break
    return out


def sync_market_1y_history(latest_indices: list):
    """
    오늘 날짜 기준 이전 최소 1년치 주요 시장 지수·환율·반도체지수 시황 히스토리를 확보하고,
    data/market_history_1y.json 에 날짜별로 누적 저장합니다.
    """
    now = datetime.now(KST)
    today_str = now.strftime("%Y-%m-%d")
    today_ymd = now.strftime("%Y%m%d")
    start_ymd = (now - timedelta(days=BACKFILL_CALENDAR_DAYS)).strftime("%Y%m%d")

    stored = load_json("market_history_1y.json", default={}) or {}
    daily_map = stored.get("daily") if isinstance(stored.get("daily"), dict) else {}

    need_backfill = len(daily_map) < 200
    pages_to_fetch = 14 if need_backfill else 2

    if need_backfill:
        log(f"[MKT-1Y-BACKFILL] 주요 지수·환율·반도체 이전 1년치 시황 초기 백필 시작")

    series_sources = {
        "KOSPI": _fetch_naver_index_history_range("KOSPI", start_ymd if need_backfill else (now - timedelta(days=20)).strftime("%Y%m%d"), today_ymd),
        "KOSDAQ": _fetch_naver_index_history_range("KOSDAQ", start_ymd if need_backfill else (now - timedelta(days=20)).strftime("%Y%m%d"), today_ymd),
        "원/달러 환율": _fetch_naver_world_or_fx_history(
            "https://m.stock.naver.com/front-api/marketIndex/prices?category=exchange&reutersCode=FX_USDKRW&page={page}&pageSize=20",
            pages=pages_to_fetch,
        ),
        "필라델피아 반도체": _fetch_naver_world_or_fx_history(
            "https://api.stock.naver.com/index/.SOX/price?page={page}&pageSize=20",
            pages=pages_to_fetch,
        ),
        "NASDAQ": _fetch_naver_world_or_fx_history(
            "https://api.stock.naver.com/index/.IXIC/price?page={page}&pageSize=20",
            pages=pages_to_fetch,
        ),
        "S&P 500": _fetch_naver_world_or_fx_history(
            "https://api.stock.naver.com/index/.INX/price?page={page}&pageSize=20",
            pages=pages_to_fetch,
        ),
        "VIX (공포지수)": _fetch_naver_world_or_fx_history(
            "https://api.stock.naver.com/index/.VIX/price?page={page}&pageSize=20",
            pages=pages_to_fetch,
        ),
    }

    for idx_name, dt_dict in series_sources.items():
        for dt_fmt, val in dt_dict.items():
            if dt_fmt not in daily_map or not isinstance(daily_map[dt_fmt], dict):
                daily_map[dt_fmt] = {}
            daily_map[dt_fmt][idx_name] = val

    # 오늘자 실시간 지수 스냅샷도 함께 병합
    if latest_indices:
        if today_str not in daily_map or not isinstance(daily_map[today_str], dict):
            daily_map[today_str] = {}
        for item in latest_indices:
            nm = item.get("name")
            px = safe_float(item.get("price"), 0.0)
            if nm and px > 0:
                daily_map[today_str][nm] = round(px, 2)

    sorted_dates = sorted(daily_map.keys())
    ordered_daily = {d: daily_map[d] for d in sorted_dates}
    items_list = [{"date": d, **ordered_daily[d]} for d in sorted_dates]

    payload = {
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "start_date": sorted_dates[0] if sorted_dates else today_str,
        "end_date": sorted_dates[-1] if sorted_dates else today_str,
        "total_days": len(sorted_dates),
        "daily": ordered_daily,
        "items": items_list,
    }
    save_json("market_history_1y.json", payload)
    log(
        f"[MKT-1Y-SYNC] 시장 시황 히스토리 누적 저장 완료 -> 총 {len(sorted_dates)}일 "
        f"({payload['start_date']} ~ {payload['end_date']})"
    )
    return payload


def fetch_samsung_1m_candles(kiwoom_token: str, target_ymd: str):
    """차트도우미 25 동일 방식: 키움 ka10080으로 삼성전자 당일/기준일 1분봉 수집"""
    if not kiwoom_token:
        return []
    appkey, secret = get_kiwoom_credentials()
    parsed = []
    cont_yn = "N"
    next_key = ""
    try:
        for _page in range(5):
            hdrs = {
                "content-type": "application/json;charset=UTF-8",
                "authorization": f"Bearer {kiwoom_token}",
                "appkey": appkey,
                "appsecret": secret,
                "api-id": "ka10080",
            }
            if cont_yn == "Y" and next_key:
                hdrs["cont-yn"] = "Y"
                hdrs["next-key"] = next_key

            r_min = requests.post(
                "https://api.kiwoom.com/api/dostk/chart",
                headers=hdrs,
                json={"stk_cd": TARGET_CODE, "tic_scope": "1", "upd_stkpc_tp": "1"},
                timeout=6,
            )
            rows = (r_min.json() or {}).get("stk_min_pole_chart_qry") or []
            if not rows:
                break
            min_date_in_page = "99999999"
            for row in rows:
                if not isinstance(row, dict):
                    continue
                raw_tm = re.sub(r"[^0-9]", "", str(row.get("cntr_tm") or row.get("dt") or ""))
                if len(raw_tm) >= 12:
                    d_part = raw_tm[:8]
                    t_part = raw_tm[8:14].ljust(6, "0")
                else:
                    continue
                if d_part < min_date_in_page:
                    min_date_in_page = d_part
                c = abs(safe_float(row.get("cur_prc")))
                o = abs(safe_float(row.get("open_pric") or c))
                h = abs(safe_float(row.get("high_pric") or c))
                l = abs(safe_float(row.get("low_pric") or c))
                v = abs(safe_float(row.get("trde_qty")))
                if c > 0 and d_part == target_ymd:
                    parsed.append({
                        "dt": f"{d_part}{t_part}",
                        "date": d_part,
                        "time": t_part,
                        "open": o,
                        "high": h,
                        "low": l,
                        "close": c,
                        "volume": v,
                    })
            if min_date_in_page <= target_ymd:
                break
            cont_yn = str(r_min.headers.get("cont-yn") or "N").strip()
            next_key = str(r_min.headers.get("next-key") or "").strip()
            if cont_yn != "Y" or not next_key:
                break
    except Exception as e:
        log(f"[SAM-1M-DBG] 삼성전자 1분봉 조회 예외: {e}")

    dedup = {x["dt"]: x for x in parsed}
    return sorted(dedup.values(), key=lambda x: x["dt"])


def fetch_samsung_supply_and_hoga(kiwoom_token: str, target_ymd: str, is_today: bool = True):
    """차트도우미 25 동일 방식: 현재가/등락률(ka10001) + 호가잔량(ka10004) + 외국인/기관(ka10059) + 프로그램(ka90004)"""
    sup = {
        "cur_price": 0,
        "change_pct": 0.0,
        "ask_tot": 0,
        "bid_tot": 0,
        "ask1_qty": 0,
        "bid1_qty": 0,
        "frgn_net": 0,
        "orgn_net": 0,
        "pgm_net": 0,
    }
    if not kiwoom_token:
        return sup

    appkey, secret = get_kiwoom_credentials()
    base_hdr = {
        "content-type": "application/json;charset=UTF-8",
        "authorization": f"Bearer {kiwoom_token}",
        "appkey": appkey,
        "appsecret": secret,
    }

    try:
        r1 = requests.post(
            "https://api.kiwoom.com/api/dostk/stkinfo",
            headers={**base_hdr, "api-id": "ka10001"},
            json={"stk_cd": TARGET_CODE},
            timeout=5,
        )
        d1 = r1.json() if r1.status_code == 200 else {}
        if isinstance(d1, dict):
            cp = abs(safe_int(d1.get("cur_prc") or d1.get("stck_prpr")))
            if cp > 0:
                sup["cur_price"] = cp
            if d1.get("flu_rt") is not None:
                sup["change_pct"] = round(safe_float(d1.get("flu_rt")), 2)
    except Exception:
        pass

    if is_today:
        try:
            r_hoga = requests.post(
                "https://api.kiwoom.com/api/dostk/mrkcond",
                headers={**base_hdr, "api-id": "ka10004"},
                json={"stk_cd": TARGET_CODE},
                timeout=5,
            )
            hd = r_hoga.json() if r_hoga.status_code == 200 else {}
            if isinstance(hd, dict):
                sup["ask_tot"] = abs(safe_int(hd.get("tot_sel_req") or hd.get("sel_fpr_bid_tot_req") or hd.get("tot_askp_rsqn")))
                sup["bid_tot"] = abs(safe_int(hd.get("tot_buy_req") or hd.get("buy_fpr_bid_tot_req") or hd.get("tot_bidp_rsqn")))
                sup["ask1_qty"] = abs(safe_int(hd.get("sel_fpr_req") or hd.get("sel_1th_pre_req") or hd.get("askp_rsqn1")))
                sup["bid1_qty"] = abs(safe_int(hd.get("buy_fpr_req") or hd.get("buy_1th_pre_req") or hd.get("bidp_rsqn1")))
        except Exception:
            pass

    try:
        r_inv = requests.post(
            "https://api.kiwoom.com/api/dostk/stkinfo",
            headers={**base_hdr, "api-id": "ka10059"},
            json={"dt": target_ymd, "stk_cd": TARGET_CODE, "amt_qty_tp": "2", "trde_tp": "0", "unit_tp": "1"},
            timeout=5,
        )
        inv_d = r_inv.json() if r_inv.status_code == 200 else {}
        inv_rows = inv_d.get("stk_invsr_orgn") or inv_d.get("stk_invsr_orgn_qry") or []
        if isinstance(inv_rows, list) and inv_rows:
            row0 = inv_rows[0]
            for r in inv_rows:
                if isinstance(r, dict) and re.sub(r"[^0-9]", "", str(r.get("dt") or ""))[:8] == target_ymd:
                    row0 = r
                    break
            if isinstance(row0, dict):
                sup["frgn_net"] = safe_int(row0.get("frgnr_invsr") or row0.get("frgn_ntby_qty"))
                sup["orgn_net"] = safe_int(row0.get("orgn") or row0.get("orgn_ntby_qty"))
    except Exception:
        pass

    try:
        r_pgm = requests.post(
            "https://api.kiwoom.com/api/dostk/stkinfo",
            headers={**base_hdr, "api-id": "ka90004"},
            json={"dt": target_ymd, "stk_cd": TARGET_CODE, "amt_qty_tp": "2"},
            timeout=5,
        )
        pd = r_pgm.json() if r_pgm.status_code == 200 else {}
        p_rows = pd.get("stk_prm_trde_prst") or pd.get("prm_trde_trnsn") or []
        if isinstance(p_rows, list) and p_rows and isinstance(p_rows[0], dict):
            sup["pgm_net"] = safe_int(
                p_rows[0].get("prm_netprps_qty") or p_rows[0].get("netprps_qty") or p_rows[0].get("all_netprps_qty")
            )
    except Exception:
        pass

    return sup


# ==============================================================================
# 차트도우미 25 분봉 집계 · 박스권 · 돌파 · 눌림목 · 5/10이평 선행 분석 엔진
# ==============================================================================
def aggregate_minute_candles(raw_1m_candles, tf_min):
    tf = max(1, min(10, int(tf_min or 3)))
    if not raw_1m_candles:
        return []
    if tf == 1:
        return [dict(c) for c in raw_1m_candles]

    grouped = []
    cur_bucket = None
    cur_bar = None
    for c in raw_1m_candles:
        d_str = str(c.get("date") or "")
        t_str = str(c.get("time") or "090000").zfill(6)
        try:
            hh = int(t_str[:2])
            mm = int(t_str[2:4])
        except Exception:
            hh, mm = 9, 0
        total_m = hh * 60 + mm
        bucket_m = (total_m // tf) * tf
        b_key = f"{d_str}_{bucket_m}"
        if b_key != cur_bucket:
            if cur_bar is not None:
                grouped.append(cur_bar)
            b_time = f"{bucket_m // 60:02d}{bucket_m % 60:02d}00"
            cur_bucket = b_key
            cur_bar = {
                "dt": f"{d_str}{b_time}",
                "date": d_str,
                "time": b_time,
                "open": float(c["open"]),
                "high": float(c["high"]),
                "low": float(c["low"]),
                "close": float(c["close"]),
                "volume": float(c.get("volume") or 0.0),
            }
        else:
            cur_bar["high"] = max(cur_bar["high"], float(c["high"]))
            cur_bar["low"] = min(cur_bar["low"], float(c["low"]))
            cur_bar["close"] = float(c["close"])
            cur_bar["volume"] += float(c.get("volume") or 0.0)
    if cur_bar is not None:
        grouped.append(cur_bar)
    return grouped


def calc_sma(closes, period):
    out = [None] * len(closes)
    if period <= 0 or len(closes) < period:
        return out
    running = sum(closes[:period])
    out[period - 1] = running / period
    for i in range(period, len(closes)):
        running += closes[i] - closes[i - period]
        out[i] = running / period
    return out


def calc_bar_volume_ratio(candles, bar_idx, lookback=10):
    if not candles or bar_idx < 0 or bar_idx >= len(candles):
        return 1.0
    cur_vol = float(candles[bar_idx].get("volume") or 0.0)
    start_i = max(0, bar_idx - int(lookback))
    prev_vols = [
        float(candles[k].get("volume") or 0.0)
        for k in range(start_i, bar_idx)
        if float(candles[k].get("volume") or 0.0) > 0
    ]
    if not prev_vols:
        return 1.0 if cur_vol <= 0 else 2.0
    avg_vol = sum(prev_vols) / len(prev_vols)
    return (cur_vol / avg_vol) if avg_vol > 0 else 1.0


def evaluate_pullback_rebound_setup(candles, bar_idx, ma5=None, lookback=PULLBACK_LOOKBACK_BARS):
    if not candles or bar_idx < 6 or bar_idx >= len(candles):
        return False, {"reason": "봉수부족"}
    cur_bar = candles[bar_idx]
    cur_date = str(cur_bar.get("date") or "")
    start_i = max(0, bar_idx - int(lookback))
    while start_i < bar_idx and cur_date and str(candles[start_i].get("date") or "") != cur_date:
        start_i += 1
    if bar_idx - start_i < 6:
        return False, {"reason": "당일봉수부족"}

    search_end = bar_idx - 2
    if search_end <= start_i:
        return False, {"reason": "탐색구간부족"}

    left_hi_idx = max(range(start_i, search_end + 1), key=lambda k: float(candles[k]["high"]))
    left_hi = float(candles[left_hi_idx]["high"])
    if left_hi <= 0 or bar_idx - left_hi_idx < 3:
        return False, {"reason": "눌림기간짧음"}

    bot_idx = min(range(left_hi_idx + 1, bar_idx), key=lambda k: float(candles[k]["low"]))
    bot_lo = float(candles[bot_idx]["low"])
    if bot_lo <= 0 or bot_lo >= left_hi:
        return False, {"reason": "눌림없음"}

    drop_pct = ((left_hi - bot_lo) / left_hi) * 100.0
    if drop_pct < PULLBACK_MIN_DROP_PCT or drop_pct > PULLBACK_MAX_DROP_PCT:
        return False, {"reason": f"눌림폭부적합({drop_pct:.2f}%)"}

    base_zone_hi = bot_lo * 1.008
    base_dwell_cnt = sum(1 for k in range(left_hi_idx + 1, bar_idx) if float(candles[k]["low"]) <= base_zone_hi)
    if base_dwell_cnt < PULLBACK_MIN_BASE_BARS:
        return False, {"reason": f"바닥다짐부족({base_dwell_cnt}봉)"}

    cur_lo = float(cur_bar["low"])
    cur_cl = float(cur_bar["close"])
    cur_op = float(cur_bar["open"])
    if cur_lo < bot_lo * 0.998 or cur_cl < cur_op:
        return False, {"reason": "반등양봉미확인"}

    vs_left_hi_pct = ((cur_cl - left_hi) / left_hi) * 100.0
    if vs_left_hi_pct < -1.50 or vs_left_hi_pct > 0.80:
        return False, {"reason": f"우측어깨위치부적합({vs_left_hi_pct:+.2f}%)"}

    if ma5 is not None and bar_idx >= 1 and ma5[bar_idx] is not None and ma5[bar_idx - 1] is not None:
        if cur_cl < float(ma5[bar_idx]) or float(ma5[bar_idx]) < float(ma5[bar_idx - 1]) * 0.9995:
            return False, {"reason": "5이평미회복"}

    return True, {
        "left_hi": int(round(left_hi)),
        "bot_lo": int(round(bot_lo)),
        "drop_pct": round(drop_pct, 2),
        "base_dwell": base_dwell_cnt,
        "vs_left_hi_pct": round(vs_left_hi_pct, 2),
    }


def detect_ma5_10_early_signals(candles, ma5, ma10):
    signals = []
    n = len(candles)
    if n < 5 or len(ma5) != n or len(ma10) != n:
        return signals
    for i in range(2, n):
        m5_0, m10_0 = ma5[i], ma10[i]
        m5_1, m10_1 = ma5[i - 1], ma10[i - 1]
        m5_2 = ma5[i - 2]
        if None in (m5_0, m10_0, m5_1, m10_1, m5_2):
            continue
        bar = candles[i]
        if bar["date"] != candles[i - 1]["date"]:
            continue
        c_px = float(bar["close"])
        o_px = float(bar["open"])
        is_bull = c_px >= o_px
        vol_r = calc_bar_volume_ratio(candles, i, lookback=10)
        pb_ok, pb_meta = evaluate_pullback_rebound_setup(candles, i, ma5=ma5)

        if (m5_1 <= m10_1) and (m5_0 > m10_0) and (c_px >= m5_0):
            pb_tag = f"·바가지눌림-{pb_meta['drop_pct']:.1f}%" if pb_ok else ""
            signals.append({
                "idx": i,
                "time": bar["time"][:4],
                "close": int(round(c_px)),
                "type": "GC",
                "vol_ratio": round(vol_r, 2),
                "is_pullback_rebound": bool(pb_ok),
                "label": f"5·10이평 골든크로스{pb_tag} ({int(round(c_px)):,}원·거래량{vol_r:.1f}배)",
            })
        elif (m5_0 > m10_0) and (m5_1 > m10_1) and (m5_2 >= m5_1) and (m5_0 > m5_1) and is_bull and (c_px > m5_0):
            if not signals or signals[-1]["idx"] < i - 1:
                pb_tag = f"·바가지눌림-{pb_meta['drop_pct']:.1f}%" if pb_ok else ""
                signals.append({
                    "idx": i,
                    "time": bar["time"][:4],
                    "close": int(round(c_px)),
                    "type": "TURN",
                    "vol_ratio": round(vol_r, 2),
                    "is_pullback_rebound": bool(pb_ok),
                    "label": f"5이평 상향턴 재출발{pb_tag} ({int(round(c_px)):,}원·거래량{vol_r:.1f}배)",
                })
    return signals


def get_timeframe_box_profile(tf_min):
    tf = max(1, min(10, int(tf_min or 3)))
    if tf == 1:
        return {"tail_bars": 12, "min_bars": 5, "max_width_pct": 2.5, "hist_max_width_pct": 4.2}
    elif tf == 3:
        return {"tail_bars": 11, "min_bars": 5, "max_width_pct": 3.5, "hist_max_width_pct": 5.5}
    elif tf == 5:
        return {"tail_bars": 9, "min_bars": 4, "max_width_pct": 4.5, "hist_max_width_pct": 7.0}
    return {"tail_bars": 8, "min_bars": 4, "max_width_pct": 6.0, "hist_max_width_pct": 9.0}


def analyze_intraday_box_and_signals(candles, tf_min=3):
    """차트도우미 25 분봉 박스권·상방돌파·눌림목·이평선행 요약"""
    n = len(candles)
    if n < 8:
        return {
            "tf_min": tf_min,
            "bar_count": n,
            "active_box": None,
            "up_breakouts": [],
            "dn_breakouts": [],
            "latest_ma_signal": None,
            "pullback_detected": False,
            "summary": f"{tf_min}분봉 데이터 대기중({n}봉)",
        }

    prof = get_timeframe_box_profile(tf_min)
    thr_pct = DEFAULT_BREAKOUT_MIN_PCT
    vol_thr = DEFAULT_VOL_MULT_MIN

    closes_vec = [float(c["close"]) for c in candles]
    ma5_vec = calc_sma(closes_vec, 5)
    ma10_vec = calc_sma(closes_vec, 10)

    up_breakouts = []
    dn_breakouts = []
    pullback_detected = False

    i = 0
    while i <= n - 6:
        init_win = candles[i:i + 6]
        b_high = max(x["high"] for x in init_win)
        b_low = min(x["low"] for x in init_win)
        if b_low <= 0 or b_high <= b_low:
            i += 1
            continue
        band_w = (b_high - b_low) / b_low * 100.0
        if not (0.18 <= band_w <= prof["hist_max_width_pct"]):
            i += 1
            continue

        end_idx = i + 5
        for j in range(i + 6, n):
            c_bar = candles[j]
            up_ext = ((c_bar["high"] - b_high) / b_high) * 100.0
            dn_ext = ((b_low - c_bar["low"]) / b_low) * 100.0
            if up_ext < 0.35 and dn_ext < 0.35:
                end_idx = j
                continue

            vol_r = calc_bar_volume_ratio(candles, j, lookback=10)
            look_ahead = candles[j:min(n, j + SCALPING_HOLD_BARS)]
            if up_ext >= 0.35:
                max_up = max(((x["high"] - b_high) / b_high) * 100.0 for x in look_ahead)
                close_settled = c_bar["close"] > b_high
                returned = any(x["close"] <= b_high for x in look_ahead)
                if max_up >= thr_pct and close_settled and (not returned) and vol_r >= vol_thr:
                    pb_ok, _ = evaluate_pullback_rebound_setup(candles, j, ma5=ma5_vec)
                    if pb_ok:
                        pullback_detected = True
                    up_breakouts.append({
                        "time": c_bar["time"][:4],
                        "box_high": int(round(b_high)),
                        "close": int(round(c_bar["close"])),
                        "break_pct": round(max_up, 2),
                        "vol_ratio": round(vol_r, 2),
                        "is_pullback_rebound": bool(pb_ok),
                    })
                end_idx = j
                break
            elif dn_ext >= 0.35:
                max_dn = max(((b_low - x["low"]) / b_low) * 100.0 for x in look_ahead)
                close_settled = c_bar["close"] < b_low
                returned = any(x["close"] >= b_low for x in look_ahead)
                if max_dn >= thr_pct and close_settled and (not returned) and vol_r >= vol_thr:
                    dn_breakouts.append({
                        "time": c_bar["time"][:4],
                        "box_low": int(round(b_low)),
                        "close": int(round(c_bar["close"])),
                        "break_pct": round(max_dn, 2),
                        "vol_ratio": round(vol_r, 2),
                    })
                end_idx = j
                break
        i = max(i + 4, end_idx + 1)

    tail = candles[-min(n, prof["tail_bars"]):]
    active_box = None
    if len(tail) >= prof["min_bars"]:
        ref_sub = tail[:-1]
        cur_hi = max(x["high"] for x in ref_sub)
        cur_lo = min(x["low"] for x in ref_sub)
        band_pct = ((cur_hi - cur_lo) / cur_lo * 100.0) if cur_lo > 0 else 0.0
        if cur_hi > cur_lo and (0.15 <= band_pct <= prof["max_width_pct"]):
            active_box = {
                "low": int(round(cur_lo)),
                "high": int(round(cur_hi)),
                "width_pct": round(band_pct, 2),
            }

    ma_sigs = detect_ma5_10_early_signals(candles, ma5_vec, ma10_vec)
    latest_ma = ma_sigs[-1] if (ma_sigs and ma_sigs[-1]["idx"] >= n - 3) else None
    if latest_ma and latest_ma.get("is_pullback_rebound"):
        pullback_detected = True

    last_pb_ok, _ = evaluate_pullback_rebound_setup(candles, n - 1, ma5=ma5_vec)
    if last_pb_ok:
        pullback_detected = True

    box_txt = f"박스 {active_box['low']:,}~{active_box['high']:,}원({active_box['width_pct']:.1f}%)" if active_box else "추세진행중"
    summary = f"{tf_min}분봉: {box_txt} | 상방돌파 {len(up_breakouts)}회 · 하방이탈 {len(dn_breakouts)}회"
    if latest_ma:
        summary += f" | {latest_ma['label']}"

    return {
        "tf_min": tf_min,
        "bar_count": n,
        "active_box": active_box,
        "up_breakouts": up_breakouts[-4:],
        "dn_breakouts": dn_breakouts[-4:],
        "latest_ma_signal": latest_ma,
        "pullback_detected": pullback_detected,
        "summary": summary,
    }


# ==============================================================================
# 기존 10개 지수 + DART 삼성전자 공시 + 삼성전자 중심 속보 수집
# ==============================================================================
def detect_market_session(ref_candles: list):
    now = datetime.now(KST)
    today_str = now.strftime("%Y-%m-%d")
    hm = now.hour * 100 + now.minute

    last_trade_date = ref_candles[-1]["date"] if ref_candles else today_str
    log(f"[MKT-DBG] 삼성전자 일봉 최종 거래일: {last_trade_date} (현재 KST: {now.strftime('%Y-%m-%d %H:%M')})")

    is_open_day = (last_trade_date == today_str)
    is_live_session = is_open_day and (800 <= hm < 1530)
    is_after_close = is_open_day and (hm >= 1530)

    if not is_open_day:
        status_label = f"휴장일 대기 ({today_str} · 직전 영업일 {last_trade_date})"
    elif hm < 800:
        status_label = f"장 시작 전 대기 ({today_str} 08:00 개장 예정)"
    elif hm >= 1530:
        status_label = f"장 마감 후 복기 완료 ({today_str} 15:30 기준)"
    else:
        status_label = f"장중 실시간 추적 ({today_str} {now.strftime('%H:%M')} 기준)"

    return {
        "today_str": today_str,
        "last_trade_date": last_trade_date,
        "is_open_day": is_open_day,
        "is_live_session": is_live_session,
        "is_after_close": is_after_close,
        "status_label": status_label,
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
    }


def _parse_standard_index_json(d):
    if not isinstance(d, dict):
        return None
    for k in ("result", "data", "basic", "item"):
        if isinstance(d.get(k), dict):
            d = d[k]
            break
    price = d.get("closePrice") or d.get("calcPrice") or d.get("nowVal") or d.get("lastPrice")
    if price in (None, "", "-"):
        return None
    diff = d.get("compareToPreviousClosePrice") or d.get("changePrice") or "0"
    rate = d.get("fluctuationsRatio") or d.get("changeRate") or "0"
    rf = (d.get("compareToPreviousPrice") or {}).get("name", "")
    diff_val = safe_float(diff)
    rate_val = safe_float(rate)
    if rf in ("FALLING", "LOWER_LIMIT") and diff_val > 0:
        diff_val = -diff_val
    if rf in ("FALLING", "LOWER_LIMIT") and rate_val > 0:
        rate_val = -rate_val
    return {
        "price": str(price),
        "diff": f"{diff_val:+.2f}",
        "rate": f"{rate_val:+.2f}%",
        "rate_num": rate_val,
    }


def _fetch_exchange_usdkrw():
    urls = [
        "https://m.stock.naver.com/api/marketindex/exchange/FX_USDKRW",
        "https://m.stock.naver.com/api/marketindex/exchange/FX_USDKRW/basic",
        "https://api.stock.naver.com/marketindex/exchange/FX_USDKRW",
    ]
    for url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=7)
            if r.status_code == 200:
                parsed = _parse_standard_index_json(r.json())
                if parsed and safe_float(parsed.get("price"), 0) > 0:
                    return parsed
        except Exception:
            continue
    return None


def _fetch_nasdaq_futures():
    urls = [
        "https://api.stock.naver.com/futures/NQcv1",
        "https://api.stock.naver.com/futures/NQcv1/basic",
        "https://m.stock.naver.com/api/futures/NQcv1/basic",
        "https://m.stock.naver.com/api/index/NDX/basic",
    ]
    for url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=7)
            if r.status_code == 200:
                parsed = _parse_standard_index_json(r.json())
                if parsed and safe_float(parsed.get("price"), 0) > 0:
                    return parsed
        except Exception:
            continue
    return None


def _fetch_overseas_index_fallback(symbol: str):
    sym_clean = symbol.lstrip(".")
    for u in (
        f"https://m.stock.naver.com/api/index/.{sym_clean}/basic",
        f"https://m.stock.naver.com/api/index/{sym_clean}/basic",
        f"https://api.stock.naver.com/index/.{sym_clean}/basic",
    ):
        try:
            r = requests.get(u, headers=HEADERS, timeout=7)
            if r.status_code == 200:
                parsed = _parse_standard_index_json(r.json())
                if parsed and parsed.get("price") not in (None, "", "-", "0"):
                    return parsed
        except Exception:
            continue
    return None


def fetch_indices():
    prev_payload = load_json("indices.json", default={}) or {}
    prev_map = {
        x.get("name"): x
        for x in (prev_payload.get("items") or [])
        if isinstance(x, dict) and x.get("name") and x.get("price") not in (None, "", "-", "0")
    }

    domestic_targets = [
        ("KOSPI", "https://m.stock.naver.com/api/index/KOSPI/basic"),
        ("KOSDAQ", "https://m.stock.naver.com/api/index/KOSDAQ/basic"),
        ("코스피200 선물", "https://m.stock.naver.com/api/index/KPI200/basic"),
    ]
    overseas_targets = [
        ("DOW JONES", ".DJI"),
        ("NASDAQ", ".IXIC"),
        ("S&P 500", ".INX"),
        ("필라델피아 반도체", ".SOX"),
        ("VIX (공포지수)", ".VIX"),
    ]

    fetched_map = {}
    for name, url in domestic_targets:
        try:
            r = requests.get(url, headers=HEADERS, timeout=7)
            if r.status_code == 200:
                parsed = _parse_standard_index_json(r.json())
                if parsed and parsed.get("price") not in (None, "", "-", "0"):
                    fetched_map[name] = {"name": name, **parsed}
        except Exception:
            pass

    fx_parsed = _fetch_exchange_usdkrw()
    if fx_parsed:
        fetched_map["원/달러 환율"] = {"name": "원/달러 환율", **fx_parsed}

    nq_parsed = _fetch_nasdaq_futures()
    if nq_parsed:
        fetched_map["나스닥 100 선물"] = {"name": "나스닥 100 선물", **nq_parsed}

    for name, sym in overseas_targets:
        ov_parsed = _fetch_overseas_index_fallback(sym)
        if ov_parsed:
            fetched_map[name] = {"name": name, **ov_parsed}

    order = [
        "KOSPI", "KOSDAQ", "코스피200 선물", "원/달러 환율", "나스닥 100 선물",
        "DOW JONES", "NASDAQ", "S&P 500", "필라델피아 반도체", "VIX (공포지수)",
    ]
    results = []
    for name in order:
        if name in fetched_map:
            results.append(fetched_map[name])
        elif name in prev_map:
            results.append(dict(prev_map[name]))
        else:
            results.append({"name": name, "price": "-", "diff": "0.00", "rate": "0.00%", "rate_num": 0.0})
    return results


def fetch_dart_samsung_disclosures():
    """DART 전자공시 API에서 최근 14일 삼성전자 주요 공시 조회"""
    dart_key = (os.getenv("DART_API_KEY") or DEFAULT_DART_API_KEY).strip()
    if not dart_key:
        return []
    end_ymd = datetime.now(KST).strftime("%Y%m%d")
    bgn_ymd = (datetime.now(KST) - timedelta(days=14)).strftime("%Y%m%d")
    try:
        resp = requests.get(
            "https://opendart.fss.or.kr/api/list.json",
            params={
                "crtfc_key": dart_key,
                "corp_code": TARGET_CORP_CODE,
                "bgn_de": bgn_ymd,
                "end_de": end_ymd,
                "page_count": 10,
            },
            timeout=7,
        )
        data = resp.json() if resp.status_code == 200 else {}
        if data.get("status") != "000":
            return []
        out = []
        for it in (data.get("list") or [])[:8]:
            rcept_no = str(it.get("rcept_no") or "").strip()
            rcept_dt = str(it.get("rcept_dt") or "").strip()
            dt_disp = f"{rcept_dt[4:6]}/{rcept_dt[6:8]}" if len(rcept_dt) == 8 else rcept_dt
            out.append({
                "date": dt_disp,
                "title": str(it.get("report_nm") or "").strip(),
                "flr_nm": str(it.get("flr_nm") or "삼성전자").strip(),
                "url": f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}" if rcept_no else "https://dart.fss.or.kr",
            })
        log(f"[DART-DBG] 삼성전자 최근 공시 {len(out)}건 수집")
        return out
    except Exception as e:
        log(f"[DART-DBG] DART 공시 조회 예외: {e}")
        return []


def fetch_samsung_news(last_trade_date: str = None):
    """삼성전자·반도체·코스피 관련 핵심 속보 우선 수집"""
    news_list = []
    seen = set()
    now_kst = datetime.now(KST)
    api_headers = {
        "User-Agent": HEADERS["User-Agent"],
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://stock.naver.com/",
        "Accept-Language": "ko-KR,ko;q=0.9",
    }

    try:
        r_stk = requests.get(
            f"https://m.stock.naver.com/api/news/stock/{TARGET_CODE}?pageSize=25&page=1",
            headers=api_headers,
            timeout=8,
        )
        if r_stk.status_code == 200:
            raw_list = r_stk.json()
            if isinstance(raw_list, dict):
                raw_list = raw_list.get("items") or raw_list.get("articles") or []
            for group in (raw_list if isinstance(raw_list, list) else []):
                items_in = group.get("items") if isinstance(group, dict) and "items" in group else [group]
                for art in items_in:
                    if not isinstance(art, dict):
                        continue
                    tit = BeautifulSoup(str(art.get("title") or art.get("tit") or ""), "html.parser").get_text().strip()
                    if not tit or tit in seen:
                        continue
                    seen.add(tit)
                    sub = BeautifulSoup(str(art.get("body") or art.get("subcontent") or ""), "html.parser").get_text().strip()
                    oid = str(art.get("officeId") or "").strip()
                    aid = str(art.get("articleId") or "").strip()
                    link = f"https://n.news.naver.com/mnews/article/{oid}/{aid}" if (oid and aid) else "https://m.stock.naver.com/domestic/stock/005930/news"
                    dt_s = re.sub(r"[^0-9]", "", str(art.get("datetime") or art.get("dt") or ""))
                    tm = f"{dt_s[8:10]}:{dt_s[10:12]}" if len(dt_s) >= 12 else now_kst.strftime("%H:%M")
                    news_list.append({
                        "id": len(news_list) + 1,
                        "category": "삼성전자",
                        "is_theme": True,
                        "theme": "삼성전자(005930)",
                        "stock": TARGET_NAME,
                        "picks": [{"name": TARGET_NAME, "code": TARGET_CODE}],
                        "title": tit,
                        "summary": sub or tit,
                        "source": str(art.get("officeName") or art.get("officeHname") or "네이버증권"),
                        "time": tm,
                        "url": link,
                    })
                    if len(news_list) >= 24:
                        break
    except Exception:
        pass

    for api_cat in ("FLASHNEWS", "RANKNEWS"):
        try:
            url = f"https://stock.naver.com/api/domestic/news/list?category={api_cat}&page=1&pageSize=25"
            resp = requests.get(url, headers=api_headers, timeout=8)
            if resp.status_code != 200:
                continue
            articles = (resp.json() or {}).get("articles") or []
            for art in articles:
                if not isinstance(art, dict):
                    continue
                tit = BeautifulSoup(str(art.get("title") or ""), "html.parser").get_text().strip()
                if not tit or tit in seen:
                    continue
                sub = BeautifulSoup(str(art.get("subcontent") or ""), "html.parser").get_text().strip()
                full_t = f"{tit} {sub}"
                is_sam = any(kw in full_t for kw in SAMSUNG_FILTER_KW)
                if not is_sam and len(news_list) >= 15:
                    continue
                seen.add(tit)
                oid = str(art.get("officeId") or "").strip()
                aid = str(art.get("articleId") or "").strip()
                link = f"https://n.news.naver.com/mnews/article/{oid}/{aid}" if (oid and aid) else "https://stock.naver.com/news"
                dt_s = re.sub(r"[^0-9]", "", str(art.get("datetime") or ""))
                tm = f"{dt_s[8:10]}:{dt_s[10:12]}" if len(dt_s) >= 12 else now_kst.strftime("%H:%M")
                news_list.append({
                    "id": len(news_list) + 1,
                    "category": "삼성·반도체" if is_sam else "시장속보",
                    "is_theme": bool(is_sam),
                    "theme": "삼성전자·반도체" if is_sam else "시장일반",
                    "stock": TARGET_NAME if "삼성" in full_t else "",
                    "picks": [{"name": TARGET_NAME, "code": TARGET_CODE}] if "삼성" in full_t else [],
                    "title": tit,
                    "summary": sub or tit,
                    "source": str(art.get("officeHname") or "네이버증권"),
                    "time": tm,
                    "url": link,
                })
                if len(news_list) >= 36:
                    break
        except Exception:
            pass

    log(f"[NEWS-DBG] 삼성전자 중심 뉴스 수집 완료 -> {len(news_list)}건")
    return news_list


# ==============================================================================
# 삼성전자(005930) 장기 스윙 · 그리드 분할 매수/매도 · 시드 증식 정밀 분석 엔진
# ==============================================================================
def analyze_samsung_long_swing(
    candles: list,
    raw_1m: list,
    supply: dict,
    indices: list,
    news_list: list,
    dart_list: list,
    session: dict,
):
    """
    며칠~수개월 장기 스윙 기준 삼성전자(005930) 정밀 분석:
    1) 최소 1년치(약 250거래일) 일봉 추세(5/10/20/60/120/200이평, 6개월/12개월 위치%, 20일 평균진폭)
    2) 1/3/5/10분봉 차트도우미 박스권·돌파·바가지눌림·이평선행 판독
    3) 낮을 때 분할 매수(1~4차) / 높을 때 일부 분할 매도(1~4차) 시드 증식 가이드 생성
    """
    if len(candles) < 20:
        return None

    lookback_days = len(candles)
    lookback_months = max(1, round(lookback_days / 21.0))
    last = candles[-1]
    prev = candles[-2]

    cur_price = int(supply.get("cur_price") or 0)
    if cur_price <= 0:
        cur_price = int(last["close"])
    change_pct = float(supply.get("change_pct") or 0.0)
    if change_pct == 0.0 and prev["close"] > 0:
        change_pct = round((cur_price - prev["close"]) / prev["close"] * 100.0, 2)

    closes_all = [float(c["close"]) for c in candles]
    highs_all = [float(c["high"]) for c in candles]
    lows_all = [float(c["low"]) for c in candles]
    vols_all = [float(c["volume"]) for c in candles]

    ma5 = sum(closes_all[-5:]) / 5.0
    ma10 = sum(closes_all[-10:]) / 10.0
    ma20 = sum(closes_all[-20:]) / 20.0
    ma60 = sum(closes_all[-60:]) / len(closes_all[-60:])
    ma120 = sum(closes_all[-120:]) / len(closes_all[-120:])
    ma200 = sum(closes_all[-200:]) / len(closes_all[-200:])

    gap5_pct = (cur_price - ma5) / ma5 * 100.0
    gap20_pct = (cur_price - ma20) / ma20 * 100.0
    gap60_pct = (cur_price - ma60) / ma60 * 100.0
    gap120_pct = (cur_price - ma120) / ma120 * 100.0

    # 최근 6개월(약 120거래일) 및 전체 1년(약 250거래일) 고저 위치
    high_6m = int(max(highs_all[-120:]))
    low_6m = int(min(lows_all[-120:]))
    pos_6m = ((cur_price - low_6m) / max(1, high_6m - low_6m)) * 100.0

    high_12m = int(max(highs_all[-260:]))
    low_12m = int(min(lows_all[-260:]))
    pos_12m = ((cur_price - low_12m) / max(1, high_12m - low_12m)) * 100.0

    recent20 = candles[-20:]
    high_20d = int(max(c["high"] for c in recent20))
    low_20d = int(min(c["low"] for c in recent20))
    pos_20d = ((cur_price - low_20d) / max(1, high_20d - low_20d)) * 100.0

    daily_ranges = []
    for c in recent20:
        b = c["open"] if c["open"] > 0 else c["close"]
        if b > 0:
            daily_ranges.append((c["high"] - c["low"]) / b * 100.0)
    avg_range20 = sum(daily_ranges) / len(daily_ranges) if daily_ranges else 2.6

    avg_vol20 = sum(vols_all[-21:-1]) / max(1, len(vols_all[-21:-1]))
    vol_ratio20 = (last["volume"] / avg_vol20) if avg_vol20 > 0 else 1.0

    # 차트도우미 분봉(1·3·5·10분) 추격 변동 분석
    tf_reports = {}
    any_pb_rebound = False
    any_up_breakout = False
    any_ma_turn = False
    for tf in ANALYSIS_TIMEFRAMES:
        c_tf = aggregate_minute_candles(raw_1m, tf)
        rep = analyze_intraday_box_and_signals(c_tf, tf_min=tf)
        tf_reports[f"{tf}m"] = rep
        if rep.get("pullback_detected"):
            any_pb_rebound = True
        if rep.get("up_breakouts"):
            any_up_breakout = True
        if rep.get("latest_ma_signal"):
            any_ma_turn = True

    kospi_rt = next((x["rate_num"] for x in indices if x["name"] == "KOSPI"), 0.0)
    sox_rt = next((x["rate_num"] for x in indices if "반도체" in x["name"]), 0.0)
    vix_px = safe_float(next((x["price"] for x in indices if "VIX" in x["name"]), "18.0"), 18.0)

    frgn_net = int(supply.get("frgn_net") or 0)
    orgn_net = int(supply.get("orgn_net") or 0)
    pgm_net = int(supply.get("pgm_net") or 0)
    ask_tot = int(supply.get("ask_tot") or 0)
    bid_tot = int(supply.get("bid_tot") or 0)
    hoga_ratio = round(bid_tot / ask_tot, 2) if ask_tot > 0 else 0.0

    # 장기 스윙 종합 점수 (1년치 + 6개월 위치 기반)
    buy_score = 50
    if pos_12m <= 30.0 or pos_6m <= 28.0:
        buy_score += 22
    elif pos_12m <= 45.0 or pos_6m <= 42.0:
        buy_score += 13
    elif pos_6m >= 78.0:
        buy_score -= 18

    if gap20_pct <= -3.0:
        buy_score += 12
    elif gap20_pct >= 6.0:
        buy_score -= 14

    if any_pb_rebound or any_ma_turn:
        buy_score += 10
    if (frgn_net + orgn_net + pgm_net) > 0:
        buy_score += 8
    elif (frgn_net + orgn_net) < -1_500_000:
        buy_score -= 8
    if sox_rt >= 1.0:
        buy_score += 5
    elif sox_rt <= -2.0:
        buy_score -= 5
    buy_score = max(5, min(95, buy_score))

    sell_score = 50
    if pos_6m >= 75.0 or pos_20d >= 85.0:
        sell_score += 22
    elif pos_6m >= 60.0:
        sell_score += 10
    elif pos_6m <= 32.0:
        sell_score -= 18

    if gap5_pct >= 4.5 or gap20_pct >= 9.0:
        sell_score += 15
    if any_up_breakout and pos_20d >= 80.0:
        sell_score += 8
    if ask_tot > 0 and bid_tot > 0 and ask_tot > bid_tot * 1.4:
        sell_score += 6
    sell_score = max(5, min(95, sell_score))

    if buy_score >= 66 and sell_score < 60:
        action_code = "ACCUMULATE_BUY"
        action_badge = "🔵 낮을 때 일부 분할매수 구간"
        action_desc = (
            f"1년 가격위치 {pos_12m:.0f}% · 6개월 위치 {pos_6m:.0f}% · 20일선 이격 {gap20_pct:+.1f}%로 중·장기 눌림 영역입니다. "
            "장기 스윙 시드의 15~25%씩 분할 매수하여 평균단가를 낮추기 유리합니다."
        )
    elif sell_score >= 66 and buy_score < 60:
        action_code = "PARTIAL_TAKE_PROFIT"
        action_badge = "🔴 높을 때 일부 분할익절 구간"
        action_desc = (
            f"1년 가격위치 {pos_12m:.0f}% · 6개월 위치 {pos_6m:.0f}% · 20일선 이격 {gap20_pct:+.1f}%로 반등 상단 구간입니다. "
            "전량 청산이 아닌 보유 물량의 20~30%를 일부 익절해 현금(시드)을 확보하세요."
        )
    else:
        action_code = "HOLD_AND_GRID"
        action_badge = "🟡 중립 추세홀딩 · 예약 분할대기"
        action_desc = (
            f"현재가 {cur_price:,}원(1년 위치 {pos_12m:.0f}% · 6개월 위치 {pos_6m:.0f}%)은 추세 소화 구간입니다. "
            "무리한 추격 대신 아래 1~4차 분할매수선과 위 1~4차 일부익절선에 걸어두고 장기 홀딩하세요."
        )

    def round_krx_tick(px):
        p = int(round(px))
        if p >= 200_000:
            return int(round(p / 500.0) * 500)
        if p >= 50_000:
            return int(round(p / 100.0) * 100)
        return int(round(p / 50.0) * 50)

    step_unit = max(0.024, (avg_range20 / 100.0) * 1.15)

    buy_levels = [
        {
            "step": "1차 분할매수 (눌림 1단계)",
            "price": round_krx_tick(cur_price * (1.0 - step_unit * 0.8)),
            "drop_pct": round(-step_unit * 0.8 * 100, 1),
            "seed_ratio": "시드 20%",
            "note": "단기 5·10일선 눌림 및 분봉 바가지 반등 확인 구간",
        },
        {
            "step": "2차 분할매수 (지지 2단계)",
            "price": round_krx_tick(min(ma20 * 0.99, cur_price * (1.0 - step_unit * 1.8))),
            "drop_pct": round(((min(ma20 * 0.99, cur_price * (1.0 - step_unit * 1.8)) - cur_price) / cur_price) * 100, 1),
            "seed_ratio": "시드 25%",
            "note": f"20일선({int(round(ma20)):,}원) 하단 및 최근 20일 저점권",
        },
        {
            "step": "3차 분할매수 (중기 3단계)",
            "price": round_krx_tick(min(ma60 * 0.99, cur_price * (1.0 - step_unit * 3.0))),
            "drop_pct": round(((min(ma60 * 0.99, cur_price * (1.0 - step_unit * 3.0)) - cur_price) / cur_price) * 100, 1),
            "seed_ratio": "시드 25%",
            "note": f"60일선({int(round(ma60)):,}원) 중기 수급 방어선",
        },
        {
            "step": "4차 분할매수 (1년저점 4단계)",
            "price": round_krx_tick(max(low_12m, cur_price * (1.0 - step_unit * 4.5))),
            "drop_pct": round(((max(low_12m, cur_price * (1.0 - step_unit * 4.5)) - cur_price) / cur_price) * 100, 1),
            "seed_ratio": "시드 30% (예비현금)",
            "note": f"1년 저점({low_12m:,}원) 방어 구간 · 최종 평단 낮추기",
        },
    ]

    sell_levels = [
        {
            "step": "1차 일부익절 (단기반등)",
            "price": round_krx_tick(cur_price * (1.0 + step_unit * 1.2)),
            "gain_pct": round(step_unit * 1.2 * 100, 1),
            "sell_ratio": "보유량 20% 매도",
            "note": "단기 반등 시 원금 일부 회수 및 재매수 현금 확보",
        },
        {
            "step": "2차 일부익절 (박스상단)",
            "price": round_krx_tick(max(high_20d, cur_price * (1.0 + step_unit * 2.4))),
            "gain_pct": round(((max(high_20d, cur_price * (1.0 + step_unit * 2.4)) - cur_price) / cur_price) * 100, 1),
            "sell_ratio": "보유량 25% 매도",
            "note": f"최근 20일 고점({high_20d:,}원) 저항 돌파 구간",
        },
        {
            "step": "3차 일부익절 (중기추세)",
            "price": round_krx_tick(cur_price * (1.0 + step_unit * 4.0)),
            "gain_pct": round(step_unit * 4.0 * 100, 1),
            "sell_ratio": "보유량 25% 매도",
            "note": "중기 추세 확장 구간 · 확보 현금으로 다음 눌림 대기",
        },
        {
            "step": "4차 핵심익절 (1년전고점)",
            "price": round_krx_tick(max(high_6m * 0.96, cur_price * (1.0 + step_unit * 6.0))),
            "gain_pct": round(((max(high_6m * 0.96, cur_price * (1.0 + step_unit * 6.0)) - cur_price) / cur_price) * 100, 1),
            "sell_ratio": "보유량 30% (코어물량)",
            "note": f"6개월 고점({high_6m:,}원) · 1년 최고({high_12m:,}원) 추세 익절",
        },
    ]

    risk_defense_price = round_krx_tick(low_6m * 0.97)

    sam_catalysts = []
    for d_item in dart_list[:3]:
        sam_catalysts.append(f"[DART {d_item['date']}] {d_item['title']}")
    for n_item in news_list[:4]:
        if any(kw in n_item.get("title", "") for kw in POSITIVE_CATALYST_KW):
            sam_catalysts.append(f"[뉴스] {n_item['title']}")

    return {
        "updated_at": session["updated_at"],
        "trade_date": session["last_trade_date"],
        "code": TARGET_CODE,
        "name": TARGET_NAME,
        "swing_horizon": "며칠 ~ 수개월 장기 스윙 (그리드 분할매수 · 일부 분할매도)",
        "price": cur_price,
        "change_pct": change_pct,
        "action_code": action_code,
        "action_badge": action_badge,
        "action_desc": action_desc,
        "buy_score": buy_score,
        "sell_score": sell_score,
        "moving_averages": {
            "ma5": int(round(ma5)),
            "ma10": int(round(ma10)),
            "ma20": int(round(ma20)),
            "ma60": int(round(ma60)),
            "ma120": int(round(ma120)),
            "ma200": int(round(ma200)),
            "gap5_pct": round(gap5_pct, 2),
            "gap20_pct": round(gap20_pct, 2),
            "gap60_pct": round(gap60_pct, 2),
            "gap120_pct": round(gap120_pct, 2),
        },
        "range_stats": {
            "start_date": candles[0]["date"],
            "end_date": candles[-1]["date"],
            "lookback_days": lookback_days,
            "lookback_months": lookback_months,
            "high_20d": high_20d,
            "low_20d": low_20d,
            "pos_20d": round(pos_20d, 1),
            "high_6m": high_6m,
            "low_6m": low_6m,
            "pos_6m": round(pos_6m, 1),
            "high_12m": high_12m,
            "low_12m": low_12m,
            "pos_12m": round(pos_12m, 1),
            "avg_range20": round(avg_range20, 2),
            "vol_ratio20": round(vol_ratio20, 2),
        },
        "supply": {
            "frgn_net": frgn_net,
            "orgn_net": orgn_net,
            "pgm_net": pgm_net,
            "ask_tot": ask_tot,
            "bid_tot": bid_tot,
            "hoga_ratio": hoga_ratio,
            "summary": (
                f"외국인 {format_signed_qty(frgn_net)}주 · 기관 {format_signed_qty(orgn_net)}주 · "
                f"프로그램 {format_signed_qty(pgm_net)}주 | 호가 매수/매도비 {hoga_ratio:.2f}배"
            ),
        },
        "macro": {
            "kospi_rt": kospi_rt,
            "sox_rt": sox_rt,
            "vix_px": vix_px,
        },
        "intraday_timeframes": tf_reports,
        "buy_levels": buy_levels,
        "sell_levels": sell_levels,
        "risk_defense_price": risk_defense_price,
        "catalysts": sam_catalysts[:5],
        "dart_disclosures": dart_list,
    }


# ==============================================================================
# 예측 실패 시 AI 공유용 복기 멘트 자동 생성 (장기 스윙 · 분할 매수/매도 추적)
# ==============================================================================
def update_samsung_swing_review(swing_data: dict, candles: list, session: dict):
    history = load_json("samsung_swing_history.json", default={}) or {}
    today_str = session["today_str"]
    last_trade_date = session["last_trade_date"]

    if swing_data and session["is_open_day"]:
        if today_str not in history or not history[today_str].get("snapshot"):
            history[today_str] = {
                "date": today_str,
                "snapshot": {
                    "action_code": swing_data["action_code"],
                    "action_badge": swing_data["action_badge"],
                    "ref_price": swing_data["price"],
                    "buy_score": swing_data["buy_score"],
                    "sell_score": swing_data["sell_score"],
                    "buy_1": swing_data["buy_levels"][0]["price"],
                    "buy_2": swing_data["buy_levels"][1]["price"],
                    "sell_1": swing_data["sell_levels"][0]["price"],
                    "sell_2": swing_data["sell_levels"][1]["price"],
                    "risk_defense_price": swing_data["risk_defense_price"],
                    "pos_6m": swing_data["range_stats"]["pos_6m"],
                    "pos_12m": swing_data["range_stats"]["pos_12m"],
                    "gap20_pct": swing_data["moving_averages"]["gap20_pct"],
                    "supply_summary": swing_data["supply"]["summary"],
                    "tf_3m_summary": (swing_data["intraday_timeframes"].get("3m") or {}).get("summary", ""),
                },
                "reviewed": False,
            }

    candle_by_date = {c["date"]: c for c in candles}
    review_days = []

    for dt_key in sorted(history.keys(), reverse=True)[:30]:
        entry = history[dt_key]
        snap = entry.get("snapshot")
        if not snap:
            continue

        future_dates = sorted([d for d in candle_by_date.keys() if d >= dt_key])
        if not future_dates:
            continue
        if dt_key == today_str and not session["is_after_close"]:
            continue

        eval_slice = [candle_by_date[d] for d in future_dates[:5]]
        ref_p = int(snap["ref_price"])
        latest_bar = eval_slice[-1]

        period_high = max(int(x["high"]) for x in eval_slice)
        period_low = min(int(x["low"]) for x in eval_slice)
        latest_close = int(latest_bar["close"])

        high_pct = round((period_high - ref_p) / max(1, ref_p) * 100.0, 2)
        low_pct = round((period_low - ref_p) / max(1, ref_p) * 100.0, 2)
        close_pct = round((latest_close - ref_p) / max(1, ref_p) * 100.0, 2)

        act = snap["action_code"]
        buy1 = int(snap["buy_1"])
        sell1 = int(snap["sell_1"])
        def_px = int(snap["risk_defense_price"])

        is_failed = False
        fail_reason_detail = ""

        if act == "ACCUMULATE_BUY":
            if period_low <= def_px:
                is_failed = True
                verdict_tag = "FAIL_BREAKDOWN"
                verdict_label = f"❌ 예측실패 (지지이탈 {low_pct:+.2f}%)"
                fail_reason_detail = (
                    f"분할매수 구간(매수점수 {snap['buy_score']}점)으로 판정했으나, "
                    f"1차 매수가({buy1:,}원)를 넘어 방어선({def_px:,}원)까지 저점({period_low:,}원, {low_pct:+.2f}%)이 밀렸음."
                )
            elif period_low <= buy1 and latest_close > buy1:
                verdict_tag = "HIT_BUY_REBOUND"
                verdict_label = f"✅ 적중 (1차분할매수 체결 후 반등 {close_pct:+.2f}%)"
            elif close_pct >= 1.0:
                verdict_tag = "HIT_UPTREND"
                verdict_label = f"✅ 적중 (저점매수 유효 · 추세상승 {close_pct:+.2f}%)"
            else:
                is_failed = (close_pct <= -2.5)
                verdict_tag = "FAIL_WEAK_BOUNCE" if is_failed else "HOLDING_PROGRESS"
                verdict_label = (
                    f"❌ 예측실패 (반등실패 하락 {close_pct:+.2f}%)"
                    if is_failed
                    else f"⏳ 스윙진행중 ({len(eval_slice)}일차 {close_pct:+.2f}%)"
                )
                if is_failed:
                    fail_reason_detail = (
                        f"저점 분할매수를 권고했으나 반등 없이 종가 기준 {close_pct:+.2f}% 추가 하락함. "
                        f"당시 20일선 이격({snap['gap20_pct']:+.2f}%)과 수급({snap['supply_summary']}) 필터 보완 필요."
                    )

        elif act == "PARTIAL_TAKE_PROFIT":
            if period_high >= sell1 and latest_close < period_high * 0.99:
                verdict_tag = "HIT_PARTIAL_SELL"
                verdict_label = f"✅ 적중 (1차일부익절 {sell1:,}원 도달 후 눌림)"
            elif close_pct >= 3.5:
                is_failed = True
                verdict_tag = "FAIL_EARLY_SELL"
                verdict_label = f"❌ 예측실패 (조기익절 · 추가급등 {close_pct:+.2f}%)"
                fail_reason_detail = (
                    f"고점 일부익절(매도점수 {snap['sell_score']}점) 신호를 냈으나, "
                    f"이후 강세 돌파가 이어지며 {close_pct:+.2f}% 추가 상승함. 강세장 익절 기준 상향 검토 필요."
                )
            else:
                verdict_tag = "HIT_RESISTANCE"
                verdict_label = f"✅ 적중 (상단 저항 확인 · 종가 {close_pct:+.2f}%)"

        else:  # HOLD_AND_GRID
            if period_low <= buy1 and period_high >= sell1:
                verdict_tag = "HIT_BOTH_GRID"
                verdict_label = "✅ 양방향 그리드 적중 (매수·일부익절 동시 도달)"
            elif period_low <= def_px:
                is_failed = True
                verdict_tag = "FAIL_GRID_DROP"
                verdict_label = f"❌ 예측실패 (박스하단 붕괴 {low_pct:+.2f}%)"
                fail_reason_detail = (
                    f"중립 홀딩·그리드 대기 중 방어선({def_px:,}원) 하향 이탈({low_pct:+.2f}%). "
                    "하락 추세 전환 조기 감지 가중치 보강 필요."
                )
            else:
                verdict_tag = "HIT_GRID_HOLD"
                verdict_label = f"✅ 스윙유지 ({len(eval_slice)}일차 {close_pct:+.2f}%)"

        pos12_txt = f"1년위치 {snap.get('pos_12m', snap['pos_6m']):.1f}% · " if "pos_12m" in snap else ""
        ai_share_prompt = (
            f"================ [삼성전자(005930) 장기스윙 복기 리포트 · {dt_key}] ================\n"
            f"1. 당시 판단: {snap['action_badge']} (기준가 {ref_p:,}원 | 매수점수 {snap['buy_score']}점 / 매도점수 {snap['sell_score']}점)\n"
            f"2. 설정 구간: 1차분할매수 {buy1:,}원 / 2차 {int(snap['buy_2']):,}원 | 1차일부익절 {sell1:,}원 / 2차 {int(snap['sell_2']):,}원 | 방어선 {def_px:,}원\n"
            f"3. 당시 지표: {pos12_txt}6개월위치 {snap['pos_6m']:.1f}% | 20일선이격 {snap['gap20_pct']:+.2f}% | {snap['supply_summary']}\n"
            f"4. 분봉 흐름: {snap['tf_3m_summary']}\n"
            f"5. 실제 결과({len(eval_slice)}영업일 추적): 고가 {period_high:,}원({high_pct:+.2f}%) · 저가 {period_low:,}원({low_pct:+.2f}%) · 최근종가 {latest_close:,}원({close_pct:+.2f}%)\n"
            f"6. 최종 판정: {verdict_label}\n"
            + (f"7. 실패 원인 분석: {fail_reason_detail}\n" if fail_reason_detail else "")
            + "==================================================================================\n"
            + "[AI 요청사항] 위 삼성전자 장기 스윙·분할 매수/매도 복기 데이터를 바탕으로, 분할 간격(step_unit)·매수/매도 점수 기준선·수급/분봉 필터 중 무엇을 어떻게 수정할지 제안해 주세요."
        )

        entry["reviewed"] = True
        history[dt_key] = entry

        review_days.append({
            "date": dt_key,
            "code": TARGET_CODE,
            "name": TARGET_NAME,
            "action_badge": snap["action_badge"],
            "ref_price": ref_p,
            "buy_1": buy1,
            "sell_1": sell1,
            "high": period_high,
            "low": period_low,
            "close": latest_close,
            "high_pct": high_pct,
            "low_pct": low_pct,
            "close_pct": close_pct,
            "is_failed": is_failed,
            "verdict_tag": verdict_tag,
            "verdict_label": verdict_label,
            "fail_reason": fail_reason_detail,
            "ai_share_prompt": ai_share_prompt,
        })

    save_json("samsung_swing_history.json", history)

    fail_cnt = sum(1 for x in review_days if x["is_failed"])
    tot_cnt = len(review_days)
    hit_cnt = tot_cnt - fail_cnt
    win_rate = round((hit_cnt / tot_cnt * 100.0), 1) if tot_cnt > 0 else 0.0

    compat_days = []
    for rd in review_days:
        compat_days.append({
            "date": rd["date"],
            "total": 1,
            "win": 0 if rd["is_failed"] else 1,
            "loss": 1 if rd["is_failed"] else 0,
            "flat": 0,
            "avoid": 0,
            "win_rate": 0.0 if rd["is_failed"] else 100.0,
            "ctx_header": f"[SAMSUNG_SWING|{rd['date']}|{rd['verdict_tag']}]",
            "briefing": rd["ai_share_prompt"],
            "items": [
                {
                    "code": TARGET_CODE,
                    "name": TARGET_NAME,
                    "theme": "삼성전자 장기스윙",
                    "grade": "FAIL" if rd["is_failed"] else "OK",
                    "ref_price": rd["ref_price"],
                    "target_pct": round((rd["sell_1"] - rd["ref_price"]) / max(1, rd["ref_price"]) * 100.0, 1),
                    "stop_pct": round((rd["ref_price"] - rd["buy_1"]) / max(1, rd["ref_price"]) * 100.0, 1),
                    "open": rd["ref_price"],
                    "high": rd["high"],
                    "low": rd["low"],
                    "close": rd["close"],
                    "high_pct": rd["high_pct"],
                    "low_pct": rd["low_pct"],
                    "close_pct": rd["close_pct"],
                    "verdict_tag": rd["verdict_tag"],
                    "verdict_label": rd["verdict_label"],
                    "ai_line": rd["ai_share_prompt"],
                }
            ],
        })

    return {
        "updated_at": session["updated_at"],
        "today_str": today_str,
        "last_trade_date": last_trade_date,
        "is_open_day": session["is_open_day"],
        "is_after_close": session["is_after_close"],
        "total_reviewed": tot_cnt,
        "hit_count": hit_cnt,
        "fail_count": fail_cnt,
        "win_rate": win_rate,
        "status_msg": f"삼성전자(005930) 장기 스윙 복기 {tot_cnt}건 (적중 {hit_cnt} · 실패 {fail_cnt} · 적중률 {win_rate:.1f}%)",
        "items": review_days,
        "days": compat_days,
    }


def build_compat_picks_payload(swing_data: dict, session: dict):
    if not swing_data:
        return {
            "updated_at": session["updated_at"],
            "trade_date": session["last_trade_date"],
            "is_open_day": session["is_open_day"],
            "is_live_session": session["is_live_session"],
            "regime_tag": "삼성전자 단일 장기스윙",
            "regime_desc": "데이터 수집 대기중",
            "premarket": [],
            "trending": [],
            "items": [],
        }

    b1 = swing_data["buy_levels"][0]
    b2 = swing_data["buy_levels"][1]
    s1 = swing_data["sell_levels"][0]
    s2 = swing_data["sell_levels"][1]

    sam_card = {
        "category": "samsung_long_swing",
        "category_label": "삼성전자 장기스윙",
        "code": TARGET_CODE,
        "name": TARGET_NAME,
        "theme": "삼성전자 단일집중 · 분할매매",
        "grade": "A" if swing_data["action_code"] == "ACCUMULATE_BUY" else ("S" if swing_data["action_code"] == "PARTIAL_TAKE_PROFIT" else "B"),
        "grade_label": swing_data["action_badge"],
        "score": max(swing_data["buy_score"], swing_data["sell_score"]),
        "ref_price": swing_data["price"],
        "change_pct": swing_data["change_pct"],
        "target_pct": s1["gain_pct"],
        "stop_pct": abs(b1["drop_pct"]),
        "target_price": s1["price"],
        "stop_price": b1["price"],
        "entry_text": f"1차 {b1['price']:,}원({b1['drop_pct']:+.1f}%) / 2차 {b2['price']:,}원",
        "tp_text": f"1차일부익절 {s1['price']:,}원(+{s1['gain_pct']:.1f}%) / 2차 {s2['price']:,}원",
        "sl_text": f"중기방어선 {swing_data['risk_defense_price']:,}원 (비중재정비)",
        "strength": f"{swing_data['action_desc']} | {swing_data['supply']['summary']}",
        "risk": (swing_data["intraday_timeframes"].get("3m") or {}).get("summary", ""),
    }

    return {
        "updated_at": session["updated_at"],
        "trade_date": session["last_trade_date"],
        "is_open_day": session["is_open_day"],
        "is_live_session": session["is_live_session"],
        "trending_active": session["is_live_session"],
        "trending_status_msg": swing_data["action_badge"],
        "regime_tag": swing_data["action_badge"],
        "regime_desc": swing_data["action_desc"],
        "headwind": False,
        "premarket": [sam_card],
        "trending": [],
        "items": [sam_card],
    }


def main():
    log("=== 삼성전자(005930) 1년치 히스토리 누적 · 장기 스윙 · 분할 매수/매도 파이프라인 시작 (v26) ===")
    kiwoom_token = get_kiwoom_token()

    # 1) 오늘 날짜 기준 이전 최소 1년치 삼성전자 일봉 확보 & 영구 누적 저장
    candles_1y = sync_samsung_1y_daily_history(kiwoom_token=kiwoom_token)
    session = detect_market_session(candles_1y)

    # 2) 실시간 지수 + 오늘 기준 이전 최소 1년치 시장 시황 히스토리 확보 & 영구 누적 저장
    indices = fetch_indices()
    sync_market_1y_history(indices)

    target_ymd = session["last_trade_date"].replace("-", "")
    raw_1m = fetch_samsung_1m_candles(kiwoom_token=kiwoom_token, target_ymd=target_ymd)
    supply = fetch_samsung_supply_and_hoga(
        kiwoom_token=kiwoom_token,
        target_ymd=target_ymd,
        is_today=session["is_open_day"],
    )
    dart_list = fetch_dart_samsung_disclosures()
    news_list = fetch_samsung_news(last_trade_date=session["last_trade_date"])

    swing_data = analyze_samsung_long_swing(
        candles=candles_1y,
        raw_1m=raw_1m,
        supply=supply,
        indices=indices,
        news_list=news_list,
        dart_list=dart_list,
        session=session,
    )
    review_payload = update_samsung_swing_review(swing_data, candles_1y, session)
    picks_payload = build_compat_picks_payload(swing_data, session)

    save_json("indices.json", {"updated_at": session["updated_at"], "items": indices})
    save_json("samsung_swing.json", swing_data or {})
    save_json("news.json", {"updated_at": session["updated_at"], "items": news_list})
    save_json("picks.json", picks_payload)
    save_json("review.json", review_payload)
    save_json("themes.json", {"updated_at": session["updated_at"], "items": []})
    log("=== 삼성전자(005930) 1년치 누적 데이터 & 장기 스윙 JSON 생성 완료 ===")


if __name__ == "__main__":
    main()
