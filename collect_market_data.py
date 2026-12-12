#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GoldStockInfo 자동 데이터 수집 및 장전예측 / 지금뜨는종목 / 종목복기 파이프라인 (v14)
- 주요 지수 10개 + 강세 테마 + 실시간 뉴스(stock.naver.com FLASHNEWS/THEME_FOCUS + HTML 폴백)
- 최근 20거래일(한 달) 일봉 기반 종목별 변동성/고저 위치/거래량 분석 및 차등 목표·손절 산출
- 장 운영 시간(평일 08:00~15:30) 외(장종료 후·장전·휴장일)에는 '지금뜨는종목' 자동 비움 & 대기 상태 전환
- 키움 API(폴백: 네이버 일봉) 실제 거래일 검증으로 휴장일 복기 차단 및 AI 구조화 브리핑 생성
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
    "수주", "공급계약", "계약 체결", "독점", "최초 개발", "상용화", "승인", "품목허가",
    "임상 성공", "흑자전환", "사상 최대", "어닝 서프라이즈", "대규모 투자", "합작",
    "MOU", "국책과제", "특허", "양산", "수출", "인수", "지분 확보", "신제품"
]

NEGATIVE_NOISE_KW = [
    "폭삭", "급락", "하락", "손실", "적자", "유출", "해지", "중단", "우려", "악재",
    "유상증자", "감자", "횡령", "배임", "거래정지", "관리종목", "불성실", "공매도 과열",
    "ETF", "자금 이탈", "순유출", "소송", "리콜"
]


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


def get_kiwoom_token():
    appkey = os.getenv("KIWOOM_APPKEY", "").strip()
    secret = (os.getenv("KIWOOM_SECRET", "") or os.getenv("KIWOOM_SECRETKEY", "")).strip()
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
            log("[KIWOOM-DBG] 키움 실전 토큰 발급 성공")
            return token
        msg = data.get("return_msg") or data.get("message") or str(data)
        log(f"[KIWOOM-DBG] 키움 실전 토큰 미발급 -> {msg}")
    except Exception as e:
        log(f"[KIWOOM-DBG] 키움 토큰 예외 -> {e}")
    return None


def fetch_daily_candles(code: str, kiwoom_token: str = None, count: int = 25):
    """최근 N거래일 일봉 조회 (키움 REST API ka10081 우선 -> 네이버 금융 일봉 폴백)"""
    today_ymd = datetime.now(KST).strftime("%Y%m%d")
    if kiwoom_token:
        try:
            resp = requests.post(
                "https://api.kiwoom.com/api/dostk/chart",
                headers={
                    "Content-Type": "application/json;charset=UTF-8",
                    "authorization": f"Bearer {kiwoom_token}",
                    "api-id": "ka10081",
                },
                json={
                    "stk_cd": code,
                    "base_dt": today_ymd,
                    "upd_stkpc_tp": "1",
                },
                timeout=8,
            )
            data = resp.json()
            rows = data.get("stk_dt_pole_chart_qry") or data.get("output2") or []
            candles = []
            for r in rows[:count]:
                dt_raw = str(r.get("dt") or r.get("stck_bsop_date") or "").strip()
                if len(dt_raw) == 8:
                    dt_fmt = f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]}"
                else:
                    continue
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
                    candles.append({
                        "date": dt_fmt, "open": o, "high": h, "low": l,
                        "close": c, "volume": v, "amount_eok": amt
                    })
            if candles:
                candles.sort(key=lambda x: x["date"])
                return candles
        except Exception:
            pass

    # 네이버 금융 일봉 API 폴백
    try:
        end_dt = datetime.now(KST)
        start_dt = end_dt - timedelta(days=55)
        url = (
            f"https://api.finance.naver.com/siseJson.naver?symbol={code}"
            f"&requestType=1&startTime={start_dt.strftime('%Y%m%d')}"
            f"&endTime={end_dt.strftime('%Y%m%d')}&timeframe=day"
        )
        resp = requests.get(url, headers=HEADERS, timeout=8)
        text = resp.text.strip()
        lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith('["20')]
        candles = []
        for ln in lines[-count:]:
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


def detect_market_session(kiwoom_token: str = None):
    """
    실제 거래일 및 장 운영 상태 판별:
    - is_open_day: 오늘이 실제 개장일인가 (last_trade_date == today)
    - is_live_session: 개장일이면서 08:00 <= 현재시각 < 15:30 인가 (지금뜨는종목 활성 조건)
    - is_after_close: 개장일이면서 15:30 이후인가 (당일 종목복기 확정 조건)
    """
    now = datetime.now(KST)
    today_str = now.strftime("%Y-%m-%d")
    hm = now.hour * 100 + now.minute

    ref_candles = fetch_daily_candles("005930", kiwoom_token=kiwoom_token, count=5)
    last_trade_date = ref_candles[-1]["date"] if ref_candles else today_str
    log(f"[MKT-DBG] 기준 일봉 최종 거래일: {last_trade_date} (현재 KST: {now.strftime('%Y-%m-%d %H:%M')})")

    is_open_day = (last_trade_date == today_str)
    is_live_session = is_open_day and (800 <= hm < 1530)
    is_after_close = is_open_day and (hm >= 1530)

    if not is_open_day:
        status_label = f"휴장일 대기 중 ({today_str} 휴장 · 직전 영업일 {last_trade_date})"
    elif hm < 800:
        status_label = f"장 시작 전 대기 중 ({today_str} 08:00 넥스트장 개장 시 자동 활성화)"
    elif hm >= 1530:
        status_label = f"장 종료 후 대기 중 ({today_str} 15:30 정규장 마감 · 익일 개장 시 재가동)"
    else:
        status_label = f"장 운영 중 실시간 추적 ({today_str} {now.strftime('%H:%M')} 기준)"

    return {
        "today_str": today_str,
        "last_trade_date": last_trade_date,
        "is_open_day": is_open_day,
        "is_live_session": is_live_session,
        "is_after_close": is_after_close,
        "status_label": status_label,
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
    }


def fetch_indices():
    """주요 시장 지수 10개 수집"""
    targets = [
        ("KOSPI", "https://m.stock.naver.com/api/index/KOSPI/basic"),
        ("KOSDAQ", "https://m.stock.naver.com/api/index/KOSDAQ/basic"),
        ("코스피200 선물", "https://m.stock.naver.com/api/index/KPI200/basic"),
        ("원/달러 환율", "https://m.stock.naver.com/api/marketindex/exchange/FX_USDKRW"),
        ("나스닥 100 선물", "https://api.stock.naver.com/futures/NQcv1"),
        ("DOW JONES", "https://api.stock.naver.com/index/.DJI/basic"),
        ("NASDAQ", "https://api.stock.naver.com/index/.IXIC/basic"),
        ("S&P 500", "https://api.stock.naver.com/index/.INX/basic"),
        ("필라델피아 반도체", "https://api.stock.naver.com/index/.SOX/basic"),
        ("VIX (공포지수)", "https://api.stock.naver.com/index/.VIX/basic"),
    ]
    results = []
    for name, url in targets:
        try:
            r = requests.get(url, headers=HEADERS, timeout=7)
            d = r.json()
            price = (
                d.get("closePrice")
                or d.get("calcPrice")
                or d.get("nowVal")
                or d.get("lastPrice")
                or "0"
            )
            diff = (
                d.get("compareToPreviousClosePrice")
                or d.get("changePrice")
                or "0"
            )
            rate = (
                d.get("fluctuationsRatio")
                or d.get("changeRate")
                or "0"
            )
            rf = d.get("compareToPreviousPrice", {}).get("name", "")
            diff_val = safe_float(diff)
            rate_val = safe_float(rate)
            if rf in ("FALLING", "LOWER_LIMIT") and diff_val > 0:
                diff_val = -diff_val
            if rf in ("FALLING", "LOWER_LIMIT") and rate_val > 0:
                rate_val = -rate_val
            results.append({
                "name": name,
                "price": str(price),
                "diff": f"{diff_val:+.2f}",
                "rate": f"{rate_val:+.2f}%",
                "rate_num": rate_val,
            })
        except Exception:
            results.append({
                "name": name,
                "price": "-",
                "diff": "0.00",
                "rate": "0.00%",
                "rate_num": 0.0,
            })
    log(f"[IDX-DBG] 최종 지수 개수: {len(results)} / 10 -> {[x['name'] for x in results]}")
    return results


def fetch_themes_and_stocks():
    """네이버 모바일 테마 API 기반 강세 테마 + 상위 구성종목 수집"""
    themes = []
    try:
        r = requests.get(
            "https://m.stock.naver.com/api/stocks/theme?page=1&pageSize=30",
            headers=HEADERS,
            timeout=10,
        )
        data = r.json()
        items = data.get("groups") or data.get("themes") or data.get("result") or []
        for it in items[:28]:
            t_no = str(it.get("no") or it.get("themeNo") or it.get("id") or "")
            t_name = str(it.get("name") or it.get("themeName") or "").strip()
            t_rate = safe_float(it.get("changeRate") or it.get("fluctuationsRatio") or 0)
            if not t_no or not t_name:
                continue
            stocks = []
            try:
                sr = requests.get(
                    f"https://m.stock.naver.com/api/stocks/theme/{t_no}?page=1&pageSize=8",
                    headers=HEADERS,
                    timeout=7,
                )
                sdata = sr.json()
                slist = sdata.get("stocks") or sdata.get("result") or []
                for idx_s, st in enumerate(slist[:6]):
                    code = str(st.get("itemCode") or st.get("code") or "").strip()
                    sname = str(st.get("stockName") or st.get("name") or "").strip()
                    sprice = safe_int(st.get("closePrice") or st.get("nowVal") or 0)
                    srate = safe_float(st.get("fluctuationsRatio") or st.get("changeRate") or 0)
                    amt_raw = st.get("accumulatedTradingValue")
                    if amt_raw is not None:
                        samt_eok = (
                            safe_int(str(amt_raw).replace("백만", "")) // 100
                            if "백만" in str(amt_raw)
                            else safe_int(amt_raw)
                        )
                    else:
                        samt_eok = 0
                    if code and sname:
                        stocks.append({
                            "code": code,
                            "name": sname,
                            "price": sprice,
                            "rate": srate,
                            "amount_eok": samt_eok,
                            "is_leader": (idx_s == 0),
                        })
            except Exception:
                pass
            themes.append({
                "no": t_no,
                "name": t_name,
                "rate": t_rate,
                "stocks": stocks,
            })
    except Exception as e:
        log(f"[THEME-DBG] 테마 수집 예외: {e}")

    themes.sort(key=lambda x: x["rate"], reverse=True)
    log(f"[THEME-DBG] 테마 수집 완료 -> {len(themes)}개")
    return themes

def _extract_news_dicts(node, out: list):
    """중첩 JSON 응답(dict/list)에서 제목(tit/title/articleTitle)이 있는 뉴스 항목을 재귀 추출"""
    if isinstance(node, list):
        for item in node:
            _extract_news_dicts(item, out)
    elif isinstance(node, dict):
        title_raw = node.get("tit") or node.get("title") or node.get("articleTitle")
        if isinstance(title_raw, str) and len(title_raw.strip()) >= 4:
            out.append(node)
        for v in node.values():
            if isinstance(v, (dict, list)):
                _extract_news_dicts(v, out)


def fetch_news(last_trade_date: str = None):
    """
    실시간 뉴스 수집:
    - stock.naver.com / m.stock.naver.com JSON API 재귀 파싱
    - 실패/0건 시 finance.naver.com 증시 뉴스 HTML 파싱 폴백
    - 각 소스별 상태·건수 로그 출력
    """
    news_list = []
    seen = set()
    now_kst = datetime.now(KST)

    date_list = [now_kst.strftime("%Y%m%d")]
    if last_trade_date:
        ltd = last_trade_date.replace("-", "")
        if ltd and ltd not in date_list:
            date_list.append(ltd)

    api_headers = {
        "User-Agent": HEADERS["User-Agent"],
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://stock.naver.com/",
        "Accept-Language": "ko-KR,ko;q=0.9",
    }

    api_candidates = []
    for d_ymd in date_list:
        api_candidates.append(("테마", f"https://stock.naver.com/api/domestic/news/list?category=THEME_FOCUS&page=1&pageSize=20&date={d_ymd}"))
        api_candidates.append(("속보", f"https://stock.naver.com/api/domestic/news/list?category=FLASHNEWS&page=1&pageSize=25&date={d_ymd}"))

    api_candidates.extend([
        ("테마", "https://m.stock.naver.com/api/news/list?category=theme&pageSize=20"),
        ("속보", "https://m.stock.naver.com/api/news/list?category=flash&pageSize=25"),
    ])

    for ui_cat, url in api_candidates:
        try:
            resp = requests.get(url, headers=api_headers, timeout=8)
            if resp.status_code != 200:
                log(f"[NEWS-DBG] {ui_cat} API HTTP {resp.status_code} ({url.split('?')[0]})")
                continue
            data = resp.json()
            raw_items = []
            _extract_news_dicts(data, raw_items)
            added = 0
            for n in raw_items:
                raw_tit = n.get("tit") or n.get("title") or n.get("articleTitle") or ""
                title = BeautifulSoup(str(raw_tit), "html.parser").get_text().strip()
                if not title or len(title) < 4 or title in seen:
                    continue
                seen.add(title)

                oid = str(n.get("oid") or n.get("officeId") or "").strip()
                aid = str(n.get("aid") or n.get("articleId") or "").strip()
                link = (
                    n.get("link")
                    or n.get("url")
                    or (f"https://n.news.naver.com/mnews/article/{oid}/{aid}" if oid and aid else "https://finance.naver.com/news/")
                )
                dt_str = str(n.get("dt") or n.get("datetime") or n.get("regDate") or n.get("wdate") or "")
                digits = re.sub(r"[^0-9]", "", dt_str)
                if len(digits) >= 12:
                    tm = f"{digits[8:10]}:{digits[10:12]}"
                elif ":" in dt_str and len(dt_str) <= 10:
                    tm = dt_str.strip()
                else:
                    tm = now_kst.strftime("%H:%M")

                news_list.append({
                    "category": ui_cat,
                    "title": title,
                    "source": str(n.get("ohnm") or n.get("officeName") or n.get("press") or "네이버증권"),
                    "time": tm,
                    "url": link,
                })
                added += 1
                if len(news_list) >= 35:
                    break
            if added > 0:
                log(f"[NEWS-DBG] {ui_cat} 소스에서 {added}건 수집 (누적 {len(news_list)}건)")
            if len(news_list) >= 20:
                break
        except Exception as e:
            log(f"[NEWS-DBG] {ui_cat} API 예외: {type(e).__name__}: {e}")

    # API에서 못 가져왔을 때 네이버 금융 증시 뉴스 HTML 폴백
    if not news_list:
        html_urls = [
            "https://finance.naver.com/news/news_list.naver?mode=LSS2D&section_id=101&section_id2=258",
            "https://finance.naver.com/news/mainnews.naver",
        ]
        for h_url in html_urls:
            try:
                resp = requests.get(h_url, headers=HEADERS, timeout=8)
                raw_bytes = resp.content
                try:
                    html_txt = raw_bytes.decode("euc-kr")
                except Exception:
                    html_txt = raw_bytes.decode("utf-8", errors="ignore")
                soup = BeautifulSoup(html_txt, "html.parser")
                added = 0
                for a in soup.find_all("a", href=True):
                    title = a.get_text(" ", strip=True)
                    href = (a.get("href") or "").strip()
                    if not title or len(title) < 10 or title in seen:
                        continue
                    if not any(k in href for k in ("news", "article", "read.naver")):
                        continue
                    if any(skip in title for skip in ("로그인", "회원가입", "전체기사", "이전", "다음", "증권 홈", "뉴스 홈")):
                        continue
                    seen.add(title)
                    if href.startswith("/"):
                        href = "https://finance.naver.com" + href
                    news_list.append({
                        "category": "테마" if added < 8 else "속보",
                        "title": title,
                        "source": "네이버금융",
                        "time": now_kst.strftime("%H:%M"),
                        "url": href,
                    })
                    added += 1
                    if len(news_list) >= 30:
                        break
                if added > 0:
                    log(f"[NEWS-DBG] HTML 폴백({h_url.split('/')[-1]}) -> {added}건 수집")
                    break
                else:
                    log(f"[NEWS-DBG] HTML 폴백({h_url.split('/')[-1]}) HTTP {resp.status_code}, 대상 링크 0건")
            except Exception as e:
                log(f"[NEWS-DBG] HTML 폴백 예외: {type(e).__name__}: {e}")

    t_cnt = sum(1 for x in news_list if x["category"] == "테마")
    f_cnt = sum(1 for x in news_list if x["category"] == "속보")
    log(f"[NEWS-DBG] 최종 뉴스 {len(news_list)}건 (테마 {t_cnt}건 / 속보 {f_cnt}건)")
    return news_list[:35]



def match_direct_catalyst(stock_name: str, news_list: list):
    """가짜 호재 차단: 종목명 직접 포함 + 실질 호재 키워드 + 악재/노이즈 제외"""
    for n in news_list:
        title = n.get("title", "")
        if stock_name not in title:
            continue
        if any(bad in title for bad in NEGATIVE_NOISE_KW):
            continue
        matched_kw = [kw for kw in POSITIVE_CATALYST_KW if kw in title]
        if matched_kw:
            return True, f"직접 호재({matched_kw[0]}: {title[:26]}...)"
    return False, "직접 호재 공시 없음(수급·거래대금 중심)"


def analyze_20d_profile(candles: list):
    """최소 20거래일(약 한 달) 일봉 기반 변동성·고저 위치·거래량·윗꼬리 분석"""
    if len(candles) < 20:
        return None  # 신규 상장 또는 20거래일 미만 고변동 리스크 제외

    recent20 = candles[-20:]
    last = recent20[-1]
    prev = recent20[-2]

    closes = [c["close"] for c in recent20]
    highs = [c["high"] for c in recent20]
    lows = [c["low"] for c in recent20]
    vols = [c["volume"] for c in recent20]
    amts = [c["amount_eok"] for c in recent20]

    ma5 = sum(closes[-5:]) / 5.0
    ma20 = sum(closes) / 20.0
    gap5_pct = ((last["close"] - ma5) / ma5 * 100.0) if ma5 > 0 else 0.0
    gap20_pct = ((last["close"] - ma20) / ma20 * 100.0) if ma20 > 0 else 0.0

    high20 = max(highs)
    low20 = min(lows)
    from_high20_pct = ((last["close"] - high20) / high20 * 100.0) if high20 > 0 else 0.0
    range20_pos = ((last["close"] - low20) / (high20 - low20) * 100.0) if high20 > low20 else 50.0

    # 최근 20일 평균 일중 변동폭 ((고가 - 저가) / 시가)
    daily_ranges = []
    for c in recent20:
        base = c["open"] if c["open"] > 0 else c["close"]
        if base > 0:
            daily_ranges.append((c["high"] - c["low"]) / base * 100.0)
    avg_range20 = sum(daily_ranges) / len(daily_ranges) if daily_ranges else 3.5

    avg_vol20 = sum(vols[:-1]) / max(1, len(vols) - 1)
    vol_ratio20 = (last["volume"] / avg_vol20) if avg_vol20 > 0 else 1.0
    last_amt_eok = last["amount_eok"] if last["amount_eok"] > 0 else int(sum(amts[-3:]) / 3)

    # 고점 장대음봉 / 긴 윗꼬리 과열 압력 체크
    body = abs(last["close"] - last["open"])
    upper_wick = max(0, last["high"] - max(last["open"], last["close"]))
    is_bearish_heavy = (last["close"] < last["open"]) and (vol_ratio20 >= 1.5)
    is_long_wick = (upper_wick > body * 1.3) and (gap5_pct > 5.0)

    return {
        "last_date": last["date"],
        "close": last["close"],
        "open": last["open"],
        "high": last["high"],
        "low": last["low"],
        "change_pct": ((last["close"] - prev["close"]) / prev["close"] * 100.0) if prev["close"] > 0 else 0.0,
        "ma5": round(ma5, 1),
        "ma20": round(ma20, 1),
        "gap5_pct": round(gap5_pct, 2),
        "gap20_pct": round(gap20_pct, 2),
        "from_high20_pct": round(from_high20_pct, 2),
        "range20_pos": round(range20_pos, 1),
        "avg_range20": round(avg_range20, 2),
        "vol_ratio20": round(vol_ratio20, 2),
        "amount_eok": last_amt_eok,
        "is_bearish_heavy": is_bearish_heavy,
        "is_long_wick": is_long_wick,
    }


def build_picks(themes: list, news_list: list, indices: list, session: dict, kiwoom_token: str = None):
    """
    1) 장전예측(premarket): 20일 데이터 기반 종목별 차등 목표·손절 + 넥스트장~장마감 전 청산 전략
    2) 지금뜨는종목(trending): 장 운영 중(08:00~15:30)에만 실시간 강세 테마 상위 종목 산출, 장 종료 후에는 빈 배열([]) & 대기 안내
    """
    kospi_rate = next((x["rate_num"] for x in indices if x["name"] == "KOSPI"), 0.0)
    kosdaq_rate = next((x["rate_num"] for x in indices if x["name"] == "KOSDAQ"), 0.0)
    vix_price = safe_float(next((x["price"] for x in indices if "VIX" in x["name"]), "18.0"), 18.0)

    headwind = (kospi_rate <= -1.0) or (kosdaq_rate <= -1.0) or (vix_price >= 21.0)
    if headwind:
        regime_tag = "역풍 · 당일청산 보수대응"
        regime_desc = (
            f"지수 하락(KOSPI {kospi_rate:+.2f}%) 또는 VIX({vix_price:.2f}) 경계 구간입니다. "
            "비중 50% 축소 · 20일 변동성 기반 종목별 맞춤 목표가 적용 · 장 종료 전 당일 100% 청산하세요."
        )
    else:
        regime_tag = "우호 · 탄력 당일청산 공략"
        regime_desc = (
            "시장 수급과 변동성이 안정적입니다. 강세 테마 주도주·눌림 구간 위주로 공략하되 "
            "오버나잇 없이 장 종료 전 전량 청산 원칙을 준수하세요."
        )

    # 후보군 수집 (강세 테마 상위 12개 섹터)
    cand_map = {}
    for th in themes[:12]:
        for st in th.get("stocks", []):
            code = st["code"]
            if code not in cand_map:
                cand_map[code] = {
                    "code": code,
                    "name": st["name"],
                    "theme": th["name"],
                    "theme_rate": th["rate"],
                    "is_leader": st.get("is_leader", False),
                    "live_price": st.get("price", 0),
                    "live_rate": st.get("rate", 0.0),
                    "live_amt": st.get("amount_eok", 0),
                }

    premarket_picks = []
    for code, item in list(cand_map.items())[:26]:
        candles = fetch_daily_candles(code, kiwoom_token=kiwoom_token, count=25)
        prof = analyze_20d_profile(candles)
        if not prof:
            continue  # 20거래일 미만 신규 상장주 제외

        amt_eok = max(prof["amount_eok"], item["live_amt"])
        if amt_eok < 250 and prof["vol_ratio20"] < 0.85:
            continue  # 거래대금·거래량 공백 종목 필터링

        has_cat, cat_text = match_direct_catalyst(item["name"], news_list)

        # 등급 및 상태 판별 (고점 장대음봉·윗꼬리·이격 과열 D등급 분리)
        is_overheated = (
            prof["gap5_pct"] >= 8.5
            or prof["gap20_pct"] >= 22.0
            or prof["is_bearish_heavy"]
            or prof["is_long_wick"]
        )

        score = 0
        if item["is_leader"]:
            score += 25
        if amt_eok >= 1000:
            score += 25
        elif amt_eok >= 500:
            score += 15
        if -2.5 <= prof["gap5_pct"] <= 4.5 and prof["from_high20_pct"] >= -10.0:
            score += 25
        if has_cat:
            score += 20
        if prof["vol_ratio20"] >= 1.1:
            score += 10

        if is_overheated:
            grade = "D"
            grade_label = "D등급 · 단기 과열·윗꼬리 주의"
        elif score >= 65 and not headwind:
            grade = "A"
            grade_label = "A등급 · 장전·장중 핵심 공략"
        elif score >= 55:
            grade = "A" if not headwind else "B"
            grade_label = "A등급 · 눌림·수급 적합" if grade == "A" else "B등급 · 보수적 분할 공략"
        elif score >= 40:
            grade = "B"
            grade_label = "B등급 · 장중 지지 확인 공략"
        else:
            grade = "C"
            grade_label = "C등급 · 수급 탄력 관찰"

        # 최근 20거래일 평균 변동폭(avg_range20) & 위치 기반 종목별 차등 목표 익절 / 손절 계산
        base_tp = prof["avg_range20"] * (1.05 if has_cat else 0.90)
        if prof["range20_pos"] >= 82.0:
            base_tp *= 0.85  # 한 달 고점 부근 저항 감안
        if headwind:
            base_tp *= 0.82  # 역풍 시 목표치 보수 축소
        target_pct = round(min(7.8, max(2.6, base_tp)), 1)

        base_sl = prof["avg_range20"] * 0.58
        if headwind:
            base_sl *= 0.88
        stop_pct = round(min(4.0, max(1.8, base_sl)), 1)

        ref_price = prof["close"]
        buy_low = int(round(ref_price * (1.0 - min(0.025, stop_pct / 200.0))))
        buy_high = int(round(ref_price * 0.992))
        target_price = int(round(ref_price * (1.0 + target_pct / 100.0)))
        stop_price = int(round(ref_price * (1.0 - stop_pct / 100.0)))

        if grade == "D":
            entry_text = "관망 · 5일선 재안착 대기"
            tp_text = "추격 매수 금지"
            sl_text = f"5일선({int(prof['ma5']):,}원) 이탈 주의"
        else:
            entry_text = f"{buy_high:,}~{buy_low:,}원"
            tp_text = f"{target_price:,}원 (+{target_pct:.1f}%)"
            sl_text = f"{stop_price:,}원 (-{stop_pct:.1f}%)"

        strength_parts = [
            f"{item['theme']} {'대장주' if item['is_leader'] else '핵심주'}",
            f"거래대금 {amt_eok:,}억(20일거래량 {prof['vol_ratio20']:.1f}배)",
            f"20일 평균진폭 {prof['avg_range20']:.1f}% · 한달위치 {prof['range20_pos']:.0f}%",
            cat_text,
        ]
        risk_parts = ["넥스트장~장종료 전 당일 100% 청산(오버나잇 금지)"]
        if grade == "D":
            risk_parts.insert(0, "단기 이격 과열/장대음봉·윗꼬리 부담(추격 금지)")
        elif headwind:
            risk_parts.append("지수·VIX 역풍 구간(평소 대비 비중 50% 축소·짧은 손절 준수)")

        premarket_picks.append({
            "category": "premarket",
            "category_label": "장전예측",
            "code": code,
            "name": item["name"],
            "theme": item["theme"],
            "grade": grade,
            "grade_label": grade_label,
            "score": score,
            "ref_price": ref_price,
            "change_pct": round(prof["change_pct"], 2),
            "amount_eok": amt_eok,
            "from_high20_pct": prof["from_high20_pct"],
            "gap5_pct": prof["gap5_pct"],
            "avg_range20": prof["avg_range20"],
            "range20_pos": prof["range20_pos"],
            "vol_ratio20": prof["vol_ratio20"],
            "has_catalyst": has_cat,
            "target_pct": target_pct,
            "stop_pct": stop_pct,
            "target_price": target_price,
            "stop_price": stop_price,
            "entry_text": entry_text,
            "tp_text": tp_text,
            "sl_text": sl_text,
            "strength": " / ".join(strength_parts),
            "risk": " / ".join(risk_parts),
        })

    # 정렬 (A/B/C 우선, D는 최대 1개 참고용으로 하단 배치)
    non_d = [p for p in premarket_picks if p["grade"] != "D"]
    only_d = [p for p in premarket_picks if p["grade"] == "D"]
    non_d.sort(key=lambda x: (x["grade"], -x["score"], -x["amount_eok"]))
    limit_cnt = 6 if headwind else 8
    final_premarket = (non_d[: limit_cnt - 1] + only_d[:1]) if only_d else non_d[:limit_cnt]

    # 지금뜨는종목: 실제 개장일 08:00~15:30 장 운영 중에만 활성, 장종료 후·휴장일에는 빈 배열([])
    trending_picks = []
    if session["is_live_session"]:
        used_codes = set()
        for th in themes[:6]:
            if th["rate"] <= 0:
                continue
            for st in th.get("stocks", [])[:2]:
                c = st["code"]
                if c in used_codes:
                    continue
                used_codes.add(c)
                trending_picks.append({
                    "category": "trending",
                    "category_label": "지금뜨는종목",
                    "code": c,
                    "name": st["name"],
                    "theme": th["name"],
                    "grade": "LIVE",
                    "grade_label": "실시간 강세테마 추적",
                    "score": 80,
                    "ref_price": st["price"],
                    "change_pct": round(st["rate"], 2),
                    "amount_eok": st["amount_eok"],
                    "from_high20_pct": 0.0,
                    "gap5_pct": 0.0,
                    "avg_range20": 0.0,
                    "range20_pos": 0.0,
                    "vol_ratio20": 1.0,
                    "has_catalyst": False,
                    "target_pct": 0.0,
                    "stop_pct": 0.0,
                    "target_price": 0,
                    "stop_price": 0,
                    "entry_text": "장중 눌림·돌파 수급 확인",
                    "tp_text": "당일 수급 탄력 추종",
                    "sl_text": "당일 시가·추세 이탈 시 청산",
                    "strength": f"{th['name']}({th['rate']:+.2f}%) 실시간 주도 섹터 · 당일 등락 {st['rate']:+.2f}%",
                    "risk": "넥스트장~장종료 전 당일 100% 청산(오버나잇 금지) · 급등주 추격 유의",
                })
                if len(trending_picks) >= 6:
                    break
            if len(trending_picks) >= 6:
                break

    picks_payload = {
        "updated_at": session["updated_at"],
        "trade_date": session["last_trade_date"],
        "is_open_day": session["is_open_day"],
        "is_live_session": session["is_live_session"],
        "trending_active": session["is_live_session"],
        "trending_status_msg": (
            "실시간 강세 테마 상위 종목을 추적 중입니다."
            if session["is_live_session"]
            else f"장 종료 후 대기 중입니다. ({session['status_label']})"
        ),
        "regime_tag": regime_tag,
        "regime_desc": regime_desc,
        "headwind": headwind,
        "premarket": final_premarket,
        "trending": trending_picks,
        "items": final_premarket + trending_picks,
    }
    log(
        f"[PICKS-DBG] 장전예측 {len(final_premarket)}종목 / "
        f"지금뜨는종목 {len(trending_picks)}종목 (장운영중={session['is_live_session']}, 역풍가드={'ON' if headwind else 'OFF'})"
    )
    return picks_payload


def update_history_and_review(picks_payload: dict, session: dict, kiwoom_token: str = None):
    """
    AI 판독 최적화 종목복기 생성:
    - 휴장일(is_open_day=False)에는 스냅샷/복기 신규 생성 원천 차단 및 휴장일 더미 정리
    - 실제 개장일(is_open_day=True):
      1) 15:30 이전: 당일 장전예측 스냅샷만 보존(최초 스냅샷 고정)
      2) 15:30 이후: 당일 장전예측 스냅샷 vs 당일 실제 시가·고가·저가·종가 대조 후 복기 확정
    """
    history = load_json("picks_history.json", default={}) or {}
    today_str = session["today_str"]
    last_trade_date = session["last_trade_date"]

    # 휴장일 더미 스냅샷 자동 정리
    if not session["is_open_day"] and today_str in history:
        del history[today_str]
        log(f"[REVIEW-DBG] 휴장일 더미 스냅샷 제거: {today_str}")

    if session["is_open_day"]:
        if today_str not in history or not history[today_str].get("picks"):
            history[today_str] = {
                "date": today_str,
                "regime_tag": picks_payload["regime_tag"],
                "headwind": picks_payload["headwind"],
                "picks": picks_payload["premarket"],
                "reviewed": False,
            }
            log(f"[REVIEW-DBG] 영업일({today_str}) 장전예측 기준 스냅샷 기록 완료")

        if session["is_after_close"]:
            snap = history[today_str]
            reviewed_items = []
            win_cnt = loss_cnt = flat_cnt = avoid_cnt = 0

            for p in snap.get("picks", []):
                candles = fetch_daily_candles(p["code"], kiwoom_token=kiwoom_token, count=3)
                day_c = next((c for c in candles if c["date"] == today_str), None)
                if not day_c:
                    continue

                ref_p = p["ref_price"]
                o_p, h_p, l_p, c_p = day_c["open"], day_c["high"], day_c["low"], day_c["close"]
                high_pct = ((h_p - ref_p) / ref_p * 100.0) if ref_p > 0 else 0.0
                low_pct = ((l_p - ref_p) / ref_p * 100.0) if ref_p > 0 else 0.0
                close_pct = ((c_p - ref_p) / ref_p * 100.0) if ref_p > 0 else 0.0

                if p["grade"] == "D":
                    verdict_tag = "AVOID_OK"
                    verdict_label = "관망적중 (과열추격 회피)"
                    avoid_cnt += 1
                elif h_p >= p["target_price"] and p["target_price"] > 0:
                    verdict_tag = "TARGET_HIT"
                    verdict_label = f"목표도달 (+{p['target_pct']:.1f}%)"
                    win_cnt += 1
                elif l_p <= p["stop_price"] and p["stop_price"] > 0:
                    verdict_tag = "STOP_HIT"
                    verdict_label = f"손절이탈 (-{p['stop_pct']:.1f}%)"
                    loss_cnt += 1
                elif close_pct > 0.5:
                    verdict_tag = "EOD_PROFIT"
                    verdict_label = f"당일청산 익절 ({close_pct:+.2f}%)"
                    win_cnt += 1
                elif close_pct < -0.5:
                    verdict_tag = "EOD_LOSS"
                    verdict_label = f"당일청산 손실 ({close_pct:+.2f}%)"
                    loss_cnt += 1
                else:
                    verdict_tag = "EOD_FLAT"
                    verdict_label = f"당일청산 보합 ({close_pct:+.2f}%)"
                    flat_cnt += 1

                reviewed_items.append({
                    "code": p["code"],
                    "name": p["name"],
                    "theme": p["theme"],
                    "grade": p["grade"],
                    "ref_price": ref_p,
                    "target_pct": p["target_pct"],
                    "stop_pct": p["stop_pct"],
                    "open": o_p,
                    "high": h_p,
                    "low": l_p,
                    "close": c_p,
                    "high_pct": round(high_pct, 2),
                    "low_pct": round(low_pct, 2),
                    "close_pct": round(close_pct, 2),
                    "verdict_tag": verdict_tag,
                    "verdict_label": verdict_label,
                    "ai_line": (
                        f"{p['name']}({p['code']}) [{p['grade']}등급] 기준 {ref_p:,}원 | "
                        f"목표 +{p['target_pct']:.1f}% / 손절 -{p['stop_pct']:.1f}% | "
                        f"실제 고가 {h_p:,}원({high_pct:+.2f}%) · 저가 {l_p:,}원({low_pct:+.2f}%) · "
                        f"종가 {c_p:,}원({close_pct:+.2f}%) -> [{verdict_tag}]"
                    ),
                })

            total_eval = win_cnt + loss_cnt + flat_cnt
            win_rate = round((win_cnt / total_eval * 100.0), 1) if total_eval > 0 else 0.0
            ctx_header = (
                f"[CTX:{today_str}|EOD_EXIT|REGIME:{snap.get('regime_tag', '')}|"
                f"WIN:{win_cnt}|LOSS:{loss_cnt}|FLAT:{flat_cnt}|AVOID:{avoid_cnt}|WINRATE:{win_rate}%]"
            )
            if loss_cnt > win_cnt:
                action_tip = (
                    "개선액션: 손절이탈 비중이 높아 익일 장전예측 시 거래대금 최소 컷 상향 및 "
                    "20일 변동폭 대비 목표 익절 계수(0.90->0.80) 보수 조정 권장."
                )
            else:
                action_tip = (
                    "개선액션: 당일 청산 기준 목표·손절 밴드가 유효함. 대장주 및 20일 거래량 배수 "
                    "우위 종목 비중 유지 권장."
                )

            snap["reviewed"] = True
            snap["summary"] = {
                "date": today_str,
                "total": len(reviewed_items),
                "win": win_cnt,
                "loss": loss_cnt,
                "flat": flat_cnt,
                "avoid": avoid_cnt,
                "win_rate": win_rate,
                "ctx_header": ctx_header,
                "briefing": f"{ctx_header} {action_tip}",
                "items": reviewed_items,
            }
            history[today_str] = snap

    save_json("picks_history.json", history)

    confirmed_days = [
        v["summary"]
        for k, v in sorted(history.items(), reverse=True)
        if v.get("reviewed") and v.get("summary")
    ]

    if not session["is_open_day"]:
        status_msg = (
            f"오늘은 휴장일({today_str})입니다. 장이 열리지 않아 신규 복기를 생성하지 않으며, "
            f"직전 실제 영업일({last_trade_date}) 기준 데이터만 유지합니다."
        )
    elif not session["is_after_close"]:
        status_msg = (
            f"현재 실제 개장일({today_str}) 장 진행 중입니다. 당일 15:30 장 마감 후 "
            "장전예측 스냅샷과 실제 시가·고가·저가·종가를 대조해 종목복기가 자동 확정됩니다."
        )
    else:
        status_msg = f"실제 개장일({today_str}) 15:30 장 마감 기준 종목복기가 확정되었습니다."

    review_payload = {
        "updated_at": session["updated_at"],
        "today_str": today_str,
        "last_trade_date": last_trade_date,
        "is_open_day": session["is_open_day"],
        "is_after_close": session["is_after_close"],
        "status_msg": status_msg,
        "days": confirmed_days,
    }
    log(f"[REVIEW-DBG] 종목복기 생성 완료 -> {len(confirmed_days)}일치 / 상태: {status_msg}")
    return review_payload


def main():
    log("=== 시장 데이터 수집 시작 ===")
    kiwoom_token = get_kiwoom_token()
    session = detect_market_session(kiwoom_token=kiwoom_token)

    indices = fetch_indices()
    themes = fetch_themes_and_stocks()
    news = fetch_news(last_trade_date=session["last_trade_date"])
    picks = build_picks(themes, news, indices, session, kiwoom_token=kiwoom_token)
    review = update_history_and_review(picks, session, kiwoom_token=kiwoom_token)

    save_json("indices.json", {"updated_at": session["updated_at"], "items": indices})
    save_json("themes.json", {"updated_at": session["updated_at"], "items": themes})
    save_json("news.json", {"updated_at": session["updated_at"], "items": news})
    save_json("picks.json", picks)
    save_json("review.json", review)
    log("=== 데이터 생성 완료/*.json ===")


if __name__ == "__main__":
    main()
