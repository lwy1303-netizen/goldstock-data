import html as html_lib
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

os.makedirs("data", exist_ok=True)


def dbg(msg):
    ts = datetime.now(KST).strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def decode_bytes(raw, preferred="utf-8"):
    if preferred == "utf-8":
        try:
            return raw.decode("utf-8")
        except Exception:
            return raw.decode("euc-kr", errors="replace")
    else:
        try:
            return raw.decode("euc-kr")
        except Exception:
            return raw.decode("utf-8", errors="replace")


def http_get_debug(url, headers=None, timeout=12, encoding="utf-8"):
    hdrs = {
        "User-Agent": UA,
        "Referer": "https://finance.naver.com/",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json,*/*;q=0.8",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            ctype = (resp.headers.get("Content-Type") or "").lower()
            raw = resp.read()
        enc = "euc-kr" if "euc-kr" in ctype else encoding
        text = decode_bytes(raw, enc)
        return status, text, None
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_body = decode_bytes(e.read(), "utf-8")[:200]
        except Exception:
            pass
        return e.code, err_body, f"HTTPError {e.code}: {e.reason}"
    except Exception as e:
        return 0, "", f"{type(e).__name__}: {e}"


def http_post_json_debug(url, payload, headers=None, timeout=12):
    hdrs = {
        "Content-Type": "application/json;charset=UTF-8",
        "User-Agent": UA,
    }
    if headers:
        hdrs.update(headers)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            raw_text = decode_bytes(resp.read(), "utf-8")
        try:
            parsed = json.loads(raw_text)
            return status, parsed, raw_text, None
        except Exception as je:
            return status, None, raw_text[:250], f"JSONDecodeError: {je}"
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_body = decode_bytes(e.read(), "utf-8")[:200]
        except Exception:
            pass
        return e.code, None, err_body, f"HTTPError {e.code}: {e.reason}"
    except Exception as e:
        return 0, None, "", f"{type(e).__name__}: {e}"


def parse_num(s):
    s = re.sub(r"[^\d.-]", "", str(s or ""))
    if not s or s in ("-", "."):
        return 0
    return float(s) if "." in s else int(s)


def clean_html_text(s):
    txt = re.sub(r"<[^>]+>", " ", str(s or ""))
    txt = html_lib.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def fmt_card(label, val, chg, pct, is_comma_int=False):
    val_f = float(val)
    chg_f = float(chg)
    pct_f = float(pct)
    is_dn = pct_f < 0 or chg_f < 0
    arrow = "▼" if is_dn else ("▲" if (pct_f > 0 or chg_f > 0) else "-")
    sign = "+" if pct_f > 0 else ""
    val_str = f"{int(round(val_f)):,}" if is_comma_int else f"{val_f:,.2f}"
    return {
        "name": label,
        "val": val_str,
        "diff": f"{arrow} {abs(chg_f):,.2f} {sign}{pct_f:.2f}%",
        "dir": "dn" if is_dn else ("up" if (pct_f > 0 or chg_f > 0) else "flat"),
    }


def load_json_safe(path, default_val):
    if not os.path.exists(path):
        return default_val
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default_val


def load_existing_indices_map():
    js = load_json_safe("data/indices.json", {})
    return {item.get("name"): item for item in (js.get("indices") or []) if item.get("name")}


def load_existing_themes_map():
    js = load_json_safe("data/themes.json", {})
    th = js.get("themes") if isinstance(js, dict) else None
    return th if isinstance(th, dict) else {}


def extract_quote_fields_recursive(obj, depth=0):
    if depth > 4 or obj is None:
        return None
    if isinstance(obj, list):
        for item in obj:
            found = extract_quote_fields_recursive(item, depth + 1)
            if found:
                return found
        return None
    if not isinstance(obj, dict):
        return None

    val_keys = (
        "closePrice", "nowVal", "calcPrice", "tradePrice", "price",
        "basePrice", "dealPrice", "salePrice", "indexPrice", "lastPrice",
    )
    chg_keys = (
        "compareToPreviousClosePrice", "changeVal", "fluctuations",
        "changePrice", "diff", "comparePrice",
    )
    pct_keys = (
        "fluctuationsRatio", "changeRate", "rate", "fluctuationsRate", "changeRatio",
    )

    raw_val = next((obj.get(k) for k in val_keys if obj.get(k) not in (None, "", 0, "0")), None)
    if raw_val is not None:
        val = parse_num(raw_val)
        if val > 0:
            raw_chg = next((obj.get(k) for k in chg_keys if obj.get(k) not in (None, "")), 0)
            raw_pct = next((obj.get(k) for k in pct_keys if obj.get(k) not in (None, "")), 0)
            chg = parse_num(raw_chg)
            pct = parse_num(raw_pct)
            comp = obj.get("compareToPreviousPrice")
            code = str(comp.get("code", "")) if isinstance(comp, dict) else str(obj.get("risefall") or obj.get("rf") or "")
            name_hint = str(comp.get("name", "")) if isinstance(comp, dict) else ""
            if code in ("4", "5") or "하락" in name_hint or "하한" in name_hint:
                chg = -abs(chg)
                pct = -abs(pct)
            return val, chg, pct

    for v in obj.values():
        if isinstance(v, (dict, list)):
            found = extract_quote_fields_recursive(v, depth + 1)
            if found:
                return found
    return None


def fetch_stock_api_quote(label, url):
    st, txt, err = http_get_debug(
        url,
        headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/"},
    )
    if err or not txt:
        return None
    try:
        js = json.loads(txt)
        parsed = extract_quote_fields_recursive(js)
        if parsed:
            val, chg, pct = parsed
            return fmt_card(label, val, chg, pct)
    except Exception:
        pass
    return None


def fetch_naver_marketindex_html_fallback():
    out = {}
    st, html, err = http_get_debug("https://finance.naver.com/marketindex/", encoding="euc-kr")
    if err or not html:
        return out

    patterns = [
        ("원/달러 환율", r"미국\s*USD.*?<span class=\"value\">([\d,.]+)</span>.*?<span class=\"change\">([\d,.]+)</span>.*?<span class=\"blind\">(상승|하락|보합)</span>"),
        ("WTI 국제유가", r"WTI.*?<span class=\"value\">([\d,.]+)</span>.*?<span class=\"change\">([\d,.]+)</span>.*?<span class=\"blind\">(상승|하락|보합)</span>"),
        ("금 시세", r"국제\s*금.*?<span class=\"value\">([\d,.]+)</span>.*?<span class=\"change\">([\d,.]+)</span>.*?<span class=\"blind\">(상승|하락|보합)</span>"),
    ]
    for label, pat in patterns:
        m = re.search(pat, html, flags=re.S | re.I)
        if not m:
            continue
        val = float(parse_num(m.group(1)))
        chg = float(parse_num(m.group(2)))
        direction = m.group(3)
        if val <= 0:
            continue
        if direction == "하락":
            chg = -abs(chg)
        elif direction == "보합":
            chg = 0.0
        base = val - chg
        pct = (chg / base * 100.0) if base > 0 else 0.0
        out[label] = fmt_card(label, val, chg, pct)
    return out


def fetch_investor_supply_flow():
    urls = [
        "https://m.stock.naver.com/api/index/KOSPI/trend",
        "https://m.stock.naver.com/api/domestic/market/KOSPI/investor",
        "https://api.stock.naver.com/index/KOSPI/investor",
    ]
    for u in urls:
        st, txt, err = http_get_debug(
            u,
            headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/domestic/index/KOSPI/total"},
        )
        if err or not txt:
            continue
        try:
            js = json.loads(txt)
            blob = json.dumps(js, ensure_ascii=False)
            m_f = re.search(r'"(?:foreigner|frg)[^"]*"\s*:\s*"?([+-]?[\d,.]+)"?', blob, flags=re.I)
            m_o = re.search(r'"(?:organ|org|institution)[^"]*"\s*:\s*"?([+-]?[\d,.]+)"?', blob, flags=re.I)
            m_i = re.search(r'"(?:individual|ind|person)[^"]*"\s*:\s*"?([+-]?[\d,.]+)"?', blob, flags=re.I)
            if m_f and m_o and m_i:
                return {
                    "foreign": m_f.group(1),
                    "inst": m_o.group(1),
                    "retail": m_i.group(1),
                }
        except Exception:
            continue
    return None


def build_indices():
    prev_map = load_existing_indices_map()
    by_name = {}

    dom_targets = [
        ("KOSPI", "https://polling.finance.naver.com/api/realtime?query=SERVICE_INDEX:KOSPI"),
        ("KOSDAQ", "https://polling.finance.naver.com/api/realtime?query=SERVICE_INDEX:KOSDAQ"),
        ("코스피200 선물", "https://polling.finance.naver.com/api/realtime?query=SERVICE_INDEX:KPI200"),
    ]
    for label, url in dom_targets:
        status, txt, err = http_get_debug(url, encoding="euc-kr")
        if not err and txt:
            try:
                js = json.loads(txt)
                d = js["result"]["areas"][0]["datas"][0]
                nv = float(d.get("nv", 0)) / 100.0
                cv = float(d.get("cv", 0)) / 100.0
                cr = float(d.get("cr", 0))
                rf = str(d.get("rf", "3"))
                if rf in ("4", "5"):
                    cv = -abs(cv)
                    cr = -abs(cr)
                if nv > 0:
                    by_name[label] = fmt_card(label, nv, cv, cr)
            except Exception:
                pass

    quote_specs = [
        ("원/달러 환율", [
            "https://m.stock.naver.com/api/marketindex/exchange/FX_USDKRW",
            "https://api.stock.naver.com/marketindex/exchange/FX_USDKRW",
            "https://m.stock.naver.com/front-api/marketIndex/productDetail?category=exchange&reutersCode=FX_USDKRW",
        ]),
        ("나스닥 100 선물", [
            "https://api.stock.naver.com/futures/NQcv1/basic",
            "https://m.stock.naver.com/api/futures/NQcv1/basic",
            "https://api.stock.naver.com/index/NQcv1/basic",
        ]),
        ("DOW JONES", [
            "https://m.stock.naver.com/api/index/DJI@DJI/basic",
            "https://api.stock.naver.com/index/.DJI/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:DJI@DJI",
        ]),
        ("NASDAQ", [
            "https://m.stock.naver.com/api/index/NAS@IXIC/basic",
            "https://api.stock.naver.com/index/.IXIC/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:NAS@IXIC",
        ]),
        ("S&P 500", [
            "https://m.stock.naver.com/api/index/SPI@SPX/basic",
            "https://api.stock.naver.com/index/.INX/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:SPI@SPX",
        ]),
        ("필라델피아 반도체", [
            "https://m.stock.naver.com/api/index/NAS@SOX/basic",
            "https://api.stock.naver.com/index/.SOX/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:NAS@SOX",
        ]),
        ("VIX (공포지수)", [
            "https://m.stock.naver.com/api/index/SPI@VIX/basic",
            "https://api.stock.naver.com/index/.VIX/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:SPI@VIX",
        ]),
    ]
    for label, urls in quote_specs:
        card = None
        for u in urls:
            if "polling.finance.naver.com" in u:
                st, txt, err = http_get_debug(u, encoding="euc-kr")
                if not err and txt:
                    try:
                        js = json.loads(txt)
                        d = js["result"]["areas"][0]["datas"][0]
                        nv = float(d.get("nv", 0)) / 100.0
                        cv = float(d.get("cv", 0)) / 100.0
                        cr = float(d.get("cr", 0))
                        rf = str(d.get("rf", "3"))
                        if rf in ("4", "5"):
                            cv = -abs(cv)
                            cr = -abs(cr)
                        if nv > 0:
                            card = fmt_card(label, nv, cv, cr)
                    except Exception:
                        pass
            else:
                card = fetch_stock_api_quote(label, u)
            if card:
                break
        if card:
            by_name[label] = card

    if "원/달러 환율" not in by_name:
        html_cards = fetch_naver_marketindex_html_fallback()
        if "원/달러 환율" in html_cards:
            by_name["원/달러 환율"] = html_cards["원/달러 환율"]

    ordered_names = [
        "KOSPI",
        "KOSDAQ",
        "코스피200 선물",
        "원/달러 환율",
        "나스닥 100 선물",
        "DOW JONES",
        "NASDAQ",
        "S&P 500",
        "필라델피아 반도체",
        "VIX (공포지수)",
    ]
    out = []
    for name in ordered_names:
        if name in by_name:
            out.append(by_name[name])
        elif name in prev_map:
            out.append(prev_map[name])

    for name, item in by_name.items():
        if name not in ordered_names:
            out.append(item)

    flow_data = fetch_investor_supply_flow()
    dbg(f"[IDX-DBG] 최종 지수 개수: {len(out)} / {len(ordered_names)} -> {[x['name'] for x in out]}")
    payload = {
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"),
        "indices": out,
    }
    if flow_data:
        payload["flow"] = flow_data
    return payload


THEME_NEWS_KEYWORDS = (
    "특징주", "테마", "관련주", "수혜주", "대장주", "수주", "공급계약",
    "상한가", "급등", "강세", "부각", "임상", "허가", "승인", "MOU",
    "인수", "합병", "지분투자", "흑자전환", "사상최대", "최대실적",
)

POSITIVE_CATALYST_KEYWORDS = (
    "수주", "공급계약", "계약 체결", "단독", "특징주", "임상", "승인", "허가",
    "흑자전환", "사상최대", "최대실적", "호실적", "어닝서프라이즈", "잠정실적",
    "인수", "합병", "지분투자", "개발성공", "상용화", "MOU", "국책과제",
    "상한가", "급등", "신고가", "자사주", "장내매수", "무상증자", "수혜",
)

NEGATIVE_OR_NOISE_KEYWORDS = (
    "폭삭", "급락", "하한가", "유상증자", "감자", "상장폐지", "관리종목",
    "거래정지", "횡령", "배임", "적자전환", "영업손실", "파산", "회생",
    "불성실공시", "전환사채", "증권", "증시포차", "마감체크", "개장체크", "ETF",
)


def classify_news_category(title, summary, default_cat="속보"):
    blob = f"{title} {summary}"
    if default_cat == "테마":
        return "테마"
    if any(k in blob for k in THEME_NEWS_KEYWORDS):
        return "테마"
    return default_cat


def extract_picks_from_row(row, stock_lookup):
    picks = []
    seen = set()
    rel = row.get("relatedStocks") or row.get("items") or row.get("stocks") or []
    if isinstance(rel, list):
        for r in rel:
            if isinstance(r, dict):
                cd = str(r.get("itemCode") or r.get("stockCode") or r.get("code") or "").strip()
                nm = clean_html_text(r.get("stockName") or r.get("itemName") or r.get("name") or "")
                if len(cd) == 6 and cd.isdigit() and nm and cd not in seen:
                    seen.add(cd)
                    picks.append({"name": nm, "code": cd})
    blob = f"{row.get('tit') or row.get('title') or ''} {row.get('subcontent') or row.get('summary') or ''}"
    for nm, cd in stock_lookup.items():
        if len(picks) >= 4:
            break
        if nm in blob and cd not in seen:
            seen.add(cd)
            picks.append({"name": nm, "code": cd})
    return picks


def build_news(themes_map=None):
    stock_lookup = {}
    theme_by_stock = {}
    if isinstance(themes_map, dict):
        for t_name, t_info in themes_map.items():
            for s in (t_info.get("stocks") or []):
                if isinstance(s, list) and len(s) >= 10:
                    s_nm = str(s[0] or "").strip()
                    s_cd = str(s[9] or "").strip()
                    if len(s_nm) >= 2 and len(s_cd) == 6:
                        stock_lookup[s_nm] = s_cd
                        theme_by_stock.setdefault(s_nm, t_name)

    items = []
    seen_titles = set()
    endpoints = [
        ("THEME_FOCUS", "테마", "https://m.stock.naver.com/api/news/list?category=MAINNEWS&page=1&pageSize=24", "https://m.stock.naver.com", "https://m.stock.naver.com/"),
        ("MOB_FLASH", "속보", "https://m.stock.naver.com/api/news/list?category=FLASHNEWS&page=1&pageSize=30", "https://m.stock.naver.com", "https://m.stock.naver.com/"),
        ("PC_FLASH", "속보", "https://stock.naver.com/api/domestic/news/list?category=FLASHNEWS&page=1&pageSize=30", "https://stock.naver.com", "https://stock.naver.com/news/flashnews"),
    ]
    for tag, base_cat, api_url, origin, referer in endpoints:
        status, txt, err = http_get_debug(api_url, headers={"Origin": origin, "Referer": referer})
        if err or not txt:
            continue
        try:
            js = json.loads(txt)
            news_list = js if isinstance(js, list) else (js.get("items") or js.get("newsList") or js.get("result") or [])
            if isinstance(news_list, dict):
                news_list = news_list.get("items") or news_list.get("newsList") or []
            added = 0
            for row in news_list[:30]:
                title = clean_html_text(row.get("tit") or row.get("title") or "")
                if not title or title in seen_titles:
                    continue
                seen_titles.add(title)
                sub = clean_html_text(row.get("subcontent") or row.get("summary") or title)
                oid = str(row.get("oid") or row.get("officeId") or "")
                aid = str(row.get("aid") or row.get("articleId") or "")
                url = (
                    f"https://n.news.naver.com/mnews/article/{oid}/{aid}"
                    if (oid and aid)
                    else "https://stock.naver.com/news/flashnews"
                )
                dt_raw = str(row.get("dt") or row.get("datetime") or "")
                tm = f"{dt_raw[8:10]}:{dt_raw[10:12]}" if len(dt_raw) >= 12 else datetime.now(KST).strftime("%H:%M")
                picks = extract_picks_from_row(row, stock_lookup)
                cat = "테마" if picks else classify_news_category(title, sub, "속보" if base_cat == "속보" else "속보")
                matched_theme = "특징주 · 테마" if cat == "테마" else "실시간 시황"
                if picks and picks[0]["name"] in theme_by_stock:
                    matched_theme = theme_by_stock[picks[0]["name"]]
                stock_label = picks[0]["name"] if picks else str(row.get("ohnm") or row.get("officeName") or "시장 속보")
                items.append({
                    "id": len(items) + 1,
                    "category": cat,
                    "theme": matched_theme,
                    "stock": stock_label,
                    "picks": picks,
                    "time": tm,
                    "url": url,
                    "title": title,
                    "summary": sub[:140],
                    "detail": f"{title}\n\n{sub}",
                })
                added += 1
            dbg(f"[NEWS-DBG] {tag} -> {added}건 추가 (누적 {len(items)}건)")
        except Exception:
            continue

    theme_cnt = sum(1 for x in items if x.get("category") == "테마")
    dbg(f"[NEWS-DBG] 최종 뉴스 {len(items)}건 (테마 {theme_cnt}건 / 속보 {len(items) - theme_cnt}건)")
    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "items": items}


def fetch_kiwoom_token_if_allowed():
    appkey = os.environ.get("KIWOOM_APPKEY", "").strip()
    secret = os.environ.get("KIWOOM_SECRETKEY", "").strip()
    if not appkey or not secret:
        return None, ""

    status, parsed, _, err = http_post_json_debug(
        "https://api.kiwoom.com/oauth2/token",
        {
            "grant_type": "client_credentials",
            "appkey": appkey,
            "secretkey": secret,
        },
    )
    if isinstance(parsed, dict):
        token = str(parsed.get("token") or parsed.get("access_token") or "").strip()
        if token:
            dbg("[KIWOOM-DBG] 키움 토큰 발급 성공")
            return token, "https://api.kiwoom.com"
        msg = str(parsed.get("return_msg") or "")
        dbg(f"[KIWOOM-DBG] 키움 실전 토큰 미발급 -> {msg}")
    return None, ""


def detect_latest_market_trade_date(token, host):
    """키움 REST API(ka10081)를 최우선으로 조회해 실제 국내 증시 최종 거래일(YYYY-MM-DD) 판정"""
    now_kst = datetime.now(KST)
    base_dt = now_kst.strftime("%Y%m%d")

    if token and host:
        try:
            chart_url = f"{host}/api/dostk/chart"
            headers_10081 = {
                "authorization": f"Bearer {token}",
                "api-id": "ka10081",
                "cont-yn": "N",
                "next-key": "",
            }
            body_10081 = {
                "stk_cd": "005930",
                "base_dt": base_dt,
                "upd_stkpc_tp": "1",
            }
            st, parsed, _, err = http_post_json_debug(chart_url, body_10081, headers=headers_10081)
            if not err and isinstance(parsed, dict):
                rows = parsed.get("stk_dt_pole_chart_qry") or []
                if isinstance(rows, list) and rows:
                    raw_dt = str(rows[0].get("dt") or "").strip()
                    if len(raw_dt) == 8 and raw_dt.isdigit():
                        fmt_dt = f"{raw_dt[:4]}-{raw_dt[4:6]}-{raw_dt[6:8]}"
                        dbg(f"[MKT-DBG] 키움 API(ka10081) 기준 최종 거래일: {fmt_dt}")
                        return fmt_dt, "kiwoom"
        except Exception as e:
            dbg(f"[MKT-DBG] 키움 API 거래일 조회 예외 -> {e}")

    # 키움 토큰 미발급 환경(GitHub Actions IP 제한 등) 시 네이버 일봉 API로 실제 거래일 검증
    url = f"https://m.stock.naver.com/api/chart/domestic/item/005930/day?startDateTime=202601010000&endDateTime=202712310000"
    st, txt, err = http_get_debug(
        url,
        headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/domestic/stock/005930/total"},
    )
    if not err and txt:
        try:
            js = json.loads(txt)
            rows = js if isinstance(js, list) else (js.get("priceInfos") or js.get("datas") or [])
            if isinstance(rows, list) and rows:
                last_row = rows[-1]
                raw_dt = str(last_row.get("localDate") or last_row.get("date") or "").strip()[:8]
                if len(raw_dt) == 8 and raw_dt.isdigit():
                    fmt_dt = f"{raw_dt[:4]}-{raw_dt[4:6]}-{raw_dt[6:8]}"
                    dbg(f"[MKT-DBG] 폴백 일봉 기준 최종 거래일: {fmt_dt}")
                    return fmt_dt, "fallback"
        except Exception:
            pass

    return "", "unknown"


def fetch_kiwoom_themes_and_stocks(token, host):
    if not token or not host:
        return {}
    try:
        thme_url = f"{host}/api/dostk/thme"
        headers_90001 = {
            "authorization": f"Bearer {token}",
            "api-id": "ka90001",
            "cont-yn": "N",
            "next-key": "",
        }
        body_90001 = {
            "qry_tp": "0",
            "stk_cd": "",
            "date_tp": "1",
            "thema_nm": "",
            "flu_pl_amt_tp": "3",
            "stex_tp": "1",
        }
        status, parsed, _, err = http_post_json_debug(thme_url, body_90001, headers=headers_90001)
        if err or not isinstance(parsed, dict):
            return {}
        rows = parsed.get("thema_grp") or []
        if not isinstance(rows, list) or not rows:
            return {}

        themes = {}
        for r in rows[:28]:
            t_name = str(r.get("thema_nm") or "").strip()
            if not t_name:
                continue
            t_chg = float(parse_num(r.get("flu_rt") or 0))
            thema_cd = str(r.get("thema_grp_cd") or "").strip()
            stocks = []
            if thema_cd:
                headers_90002 = {
                    "authorization": f"Bearer {token}",
                    "api-id": "ka90002",
                    "cont-yn": "N",
                    "next-key": "",
                }
                body_90002 = {
                    "date_tp": "1",
                    "thema_grp_cd": thema_cd,
                    "stex_tp": "1",
                }
                d_st, d_parsed, _, d_err = http_post_json_debug(thme_url, body_90002, headers=headers_90002)
                if not d_err and isinstance(d_parsed, dict):
                    s_rows = d_parsed.get("thema_comp_stk") or []
                    for sr in s_rows:
                        m_6 = re.search(r"(\d{6})", str(sr.get("stk_cd") or ""))
                        code = m_6.group(1) if m_6 else ""
                        s_name = str(sr.get("stk_nm") or "").strip()
                        if len(code) != 6 or not s_name:
                            continue
                        cur = int(parse_num(sr.get("cur_prc") or 0))
                        diff = int(parse_num(sr.get("pred_pre") or 0))
                        chg = float(parse_num(sr.get("flu_rt") or 0))
                        bid = int(parse_num(sr.get("buy_bid") or 0))
                        ask = int(parse_num(sr.get("sel_bid") or 0))
                        vol = int(parse_num(sr.get("acc_trde_qty") or 0))
                        if chg < 0 and diff > 0:
                            diff = -diff
                        stocks.append([s_name, cur, diff, chg, bid, ask, vol, 0, 0, code])
                time.sleep(0.22)
            themes[t_name] = {"chg": t_chg, "stocks": stocks}
        if themes:
            dbg(f"[KIWOOM-DBG] 키움 테마 로드 완료 -> {len(themes)}개")
            return themes
    except Exception as e:
        dbg(f"[KIWOOM-DBG] 키움 테마 처리 예외 -> {e}")
    return {}


def parse_naver_theme_detail_stocks(theme_no):
    mob_urls = [
        f"https://m.stock.naver.com/api/stocks/theme/{theme_no}?page=1&pageSize=60",
        f"https://m.stock.naver.com/api/domestic/market/theme/{theme_no}/stocks?page=1&pageSize=60",
        f"https://api.stock.naver.com/theme/{theme_no}/stocks?page=1&pageSize=60",
    ]
    for m_url in mob_urls:
        st, txt, err = http_get_debug(
            m_url,
            headers={"Origin": "https://m.stock.naver.com", "Referer": f"https://m.stock.naver.com/domestic/theme/{theme_no}"},
        )
        if err or not txt:
            continue
        try:
            js = json.loads(txt)
            s_rows = js if isinstance(js, list) else (js.get("stocks") or js.get("items") or js.get("datas") or [])
            if isinstance(s_rows, dict):
                s_rows = s_rows.get("stocks") or s_rows.get("items") or []
            if isinstance(s_rows, list) and s_rows:
                stocks = []
                seen = set()
                for sr in s_rows:
                    code = str(sr.get("itemCode") or sr.get("stockCode") or sr.get("code") or "").strip()
                    s_name = clean_html_text(sr.get("stockName") or sr.get("itemName") or sr.get("name") or "")
                    if len(code) != 6 or not code.isdigit() or not s_name or code in seen:
                        continue
                    cur = int(parse_num(sr.get("closePrice") or sr.get("nowVal") or sr.get("tradePrice") or 0))
                    diff = int(parse_num(sr.get("compareToPreviousClosePrice") or sr.get("changeVal") or 0))
                    chg = float(parse_num(sr.get("fluctuationsRatio") or sr.get("changeRate") or 0))
                    p_code = str((sr.get("compareToPreviousPrice") or {}).get("code", ""))
                    if p_code in ("4", "5") or chg < 0:
                        diff = -abs(diff)
                        if chg > 0:
                            chg = -chg
                    bid = int(parse_num(sr.get("buyPrice") or sr.get("bidPrice") or 0))
                    ask = int(parse_num(sr.get("sellPrice") or sr.get("askPrice") or 0))
                    vol = int(parse_num(sr.get("accumulatedTradingVolume") or sr.get("quant") or 0))
                    amt = int(parse_num(sr.get("accumulatedTradingValue") or sr.get("amount") or 0))
                    prev_vol = int(parse_num(sr.get("previousTradingVolume") or 0))
                    seen.add(code)
                    stocks.append([s_name, cur, diff, chg, bid, ask, vol, amt, prev_vol, code])
                if stocks:
                    return stocks
        except Exception:
            continue

    url = f"https://finance.naver.com/sise/sise_group_detail.naver?type=theme&no={theme_no}"
    st, html, err = http_get_debug(url, encoding="euc-kr")
    if err or not html:
        return []

    stocks = []
    seen_codes = set()
    for tr_m in re.finditer(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I):
        tr_html = tr_m.group(1)
        code_m = re.search(r"code=(\d{6})[^>]*>(.*?)</a>", tr_html, flags=re.S | re.I)
        if not code_m:
            continue
        code = code_m.group(1)
        if code in seen_codes:
            continue
        s_name = clean_html_text(code_m.group(2))
        if not s_name:
            continue

        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr_html, flags=re.S | re.I)
        if len(tds) < 8:
            continue

        offset = 1 if len(tds) >= 10 else 0
        cur = int(parse_num(clean_html_text(tds[1 + offset])))
        raw_diff_html = tds[2 + offset]
        diff = int(abs(parse_num(clean_html_text(raw_diff_html))))
        chg = float(parse_num(clean_html_text(tds[3 + offset])))
        if chg < 0 or ("하락" in raw_diff_html or "하한" in raw_diff_html or "nv01" in raw_diff_html):
            diff = -abs(diff)
            if chg > 0:
                chg = -chg
        bid = int(parse_num(clean_html_text(tds[4 + offset]))) if len(tds) > (4 + offset) else 0
        ask = int(parse_num(clean_html_text(tds[5 + offset]))) if len(tds) > (5 + offset) else 0
        vol = int(parse_num(clean_html_text(tds[6 + offset]))) if len(tds) > (6 + offset) else 0
        amt = int(parse_num(clean_html_text(tds[7 + offset]))) if len(tds) > (7 + offset) else 0
        prev_vol = int(parse_num(clean_html_text(tds[8 + offset]))) if len(tds) > (8 + offset) else 0

        seen_codes.add(code)
        stocks.append([s_name, cur, diff, chg, bid, ask, vol, amt, prev_vol, code])

    return stocks


def extract_theme_no_from_row(row):
    for k in ("no", "themeNo", "groupNo", "code", "themeCode", "id"):
        val = str(row.get(k) or "").strip()
        m = re.search(r"(\d+)", val)
        if m:
            return m.group(1)
    for k in ("link", "url", "href", "detailUrl"):
        val = str(row.get(k) or "").strip()
        m = re.search(r"(?:no=|/theme/)(\d+)", val)
        if m:
            return m.group(1)
    return ""


def build_mobile_theme_api_fallback():
    dbg("[THEME-DBG] 네이버 모바일 테마 API 조회 시도")
    api_urls = [
        "https://m.stock.naver.com/api/stocks/theme?page=1&pageSize=30",
        "https://m.stock.naver.com/api/domestic/market/theme?page=1&pageSize=30",
    ]
    for api_url in api_urls:
        st, txt, err = http_get_debug(
            api_url,
            headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/domestic/theme"},
        )
        if err or not txt:
            continue
        try:
            js = json.loads(txt)
            rows = js if isinstance(js, list) else (js.get("themes") or js.get("items") or js.get("groups") or [])
            if not isinstance(rows, list) or not rows:
                continue
            themes = {}
            for r in rows[:28]:
                t_name = str(r.get("name") or r.get("themeName") or "").strip()
                theme_no = extract_theme_no_from_row(r)
                chg_val = float(parse_num(r.get("changeRate") or r.get("fluctuationsRatio") or 0))
                if not t_name:
                    continue
                stocks = parse_naver_theme_detail_stocks(theme_no) if theme_no else []
                themes[t_name] = {"chg": chg_val, "stocks": stocks}
                time.sleep(0.08)
            if themes:
                with_st = sum(1 for v in themes.values() if v.get("stocks"))
                dbg(f"[THEME-DBG] 모바일 테마 API 수집 성공 -> {len(themes)}개 (종목포함 {with_st}개)")
                return themes
        except Exception:
            continue
    return {}


def build_web_theme_fallback():
    dbg("[THEME-DBG] 네이버 증권 실제 테마 목록 파싱 실행")
    theme_candidates = []
    seen_nos = set()

    for page in (1, 2):
        page_url = f"https://finance.naver.com/sise/theme.naver?&page={page}"
        st, html, err = http_get_debug(page_url, encoding="euc-kr")
        if err or not html:
            dbg(f"[THEME-DBG] 테마 목록 조회 실패(page={page}) -> status={st}, err={err}")
            continue

        for tr_m in re.finditer(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I):
            tr_html = tr_m.group(1)
            a_m = re.search(r"<a\b([^>]*)>(.*?)</a>", tr_html, flags=re.S | re.I)
            if not a_m:
                continue
            attrs = a_m.group(1)
            if "sise_group_detail" not in attrs or "type=theme" not in attrs:
                continue
            no_m = re.search(r"[?&;]no=(\d+)", attrs)
            if not no_m:
                continue
            theme_no = no_m.group(1)
            if theme_no in seen_nos:
                continue

            t_name = clean_html_text(a_m.group(2))
            if not t_name:
                continue

            row_text = clean_html_text(tr_html)
            pct_m = re.search(r"([+-]?\d+\.\d+)\s*%", row_text)
            chg_val = float(pct_m.group(1)) if pct_m else 0.0

            seen_nos.add(theme_no)
            theme_candidates.append((t_name, theme_no, chg_val))

    if not theme_candidates:
        dbg("[THEME-DBG] PC 테마 HTML에서 후보를 찾지 못해 모바일 API로 전환합니다.")
        return build_mobile_theme_api_fallback()

    theme_candidates.sort(key=lambda x: x[2], reverse=True)
    themes = {}
    for t_name, theme_no, chg_val in theme_candidates[:28]:
        stocks = parse_naver_theme_detail_stocks(theme_no)
        themes[t_name] = {"chg": chg_val, "stocks": stocks}
        time.sleep(0.1)

    dbg(f"[THEME-DBG] 실제 강세 테마 수집 완료 -> {len(themes)}개")
    return themes


def build_themes(token="", host=""):
    prev_themes = load_existing_themes_map()
    themes = fetch_kiwoom_themes_and_stocks(token, host)
    if not themes:
        themes = build_web_theme_fallback()

    if themes:
        with_stocks = sum(1 for v in themes.values() if isinstance(v, dict) and v.get("stocks"))
        prev_with_stocks = sum(1 for v in prev_themes.values() if isinstance(v, dict) and v.get("stocks"))
        if with_stocks == 0 and prev_with_stocks > 0:
            dbg(f"[THEME-DBG] 신규 테마({len(themes)}개)에 구성종목이 없어 기존 종목 보유 테마({prev_with_stocks}개)를 유지합니다.")
            themes = prev_themes
        elif prev_themes:
            for k, v in themes.items():
                if isinstance(v, dict) and not v.get("stocks") and isinstance(prev_themes.get(k), dict) and prev_themes[k].get("stocks"):
                    v["stocks"] = prev_themes[k]["stocks"]
    elif prev_themes:
        dbg(f"[THEME-DBG] 신규 수집 실패로 기존 themes.json({len(prev_themes)}개)을 보존합니다.")
        themes = prev_themes

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "themes": themes}


def fetch_daily_candles_analysis(code, token="", host=""):
    """키움 API(ka10081) 우선 조회 후 네이버 일봉 API 폴백으로 최근 일봉 및 당일 시가·고가·저가·종가 산출"""
    if token and host:
        try:
            chart_url = f"{host}/api/dostk/chart"
            headers_10081 = {
                "authorization": f"Bearer {token}",
                "api-id": "ka10081",
                "cont-yn": "N",
                "next-key": "",
            }
            body_10081 = {
                "stk_cd": code,
                "base_dt": datetime.now(KST).strftime("%Y%m%d"),
                "upd_stkpc_tp": "1",
            }
            st, parsed, _, err = http_post_json_debug(chart_url, body_10081, headers=headers_10081)
            if not err and isinstance(parsed, dict):
                rows = parsed.get("stk_dt_pole_chart_qry") or []
                if isinstance(rows, list) and len(rows) >= 5:
                    recent = list(reversed(rows[:10]))
                    closes = [abs(float(parse_num(r.get("cur_prc") or 0))) for r in recent]
                    opens = [abs(float(parse_num(r.get("open_pric") or 0))) for r in recent]
                    highs = [abs(float(parse_num(r.get("high_pric") or 0))) for r in recent]
                    lows = [abs(float(parse_num(r.get("low_pric") or 0))) for r in recent]
                    vols = [abs(float(parse_num(r.get("trde_qty") or 0))) for r in recent]
                    closes_valid = [c for c in closes if c > 0]
                    if len(closes_valid) >= 5:
                        cur_close = closes_valid[-1]
                        ma5 = sum(closes_valid[-5:]) / 5.0
                        high10 = max(highs) if highs else max(closes_valid)
                        diff_ma5 = (cur_close - ma5) / ma5 * 100.0 if ma5 > 0 else 0.0
                        pullback_pct = (cur_close - high10) / high10 * 100.0 if high10 > 0 else 0.0
                        has_surge = False
                        anchor_open = opens[-1] if opens else cur_close
                        for i in range(max(1, len(closes_valid) - 4), len(closes_valid)):
                            prev_c = closes_valid[i - 1]
                            day_c = closes_valid[i]
                            day_o = opens[i] if i < len(opens) else prev_c
                            day_v = vols[i] if i < len(vols) else 0
                            day_amt_eok = (day_c * day_v) / 100000000.0
                            day_ret = (day_c - prev_c) / prev_c * 100.0 if prev_c > 0 else 0.0
                            if day_ret >= 6.0 and day_c > day_o and day_amt_eok >= 200.0:
                                has_surge = True
                                anchor_open = day_o
                        raw_dt = str(recent[-1].get("dt") or "")[:8]
                        fmt_dt = f"{raw_dt[:4]}-{raw_dt[4:6]}-{raw_dt[6:8]}" if len(raw_dt) == 8 else ""
                        return {
                            "latest_date": fmt_dt,
                            "open": opens[-1] if opens else cur_close,
                            "high": highs[-1] if highs else cur_close,
                            "low": lows[-1] if lows else cur_close,
                            "close": cur_close,
                            "ma5": ma5,
                            "diff_ma5": diff_ma5,
                            "pullback_pct": pullback_pct,
                            "has_surge_candle": has_surge,
                            "anchor_open": anchor_open,
                        }
        except Exception:
            pass

    url = f"https://m.stock.naver.com/api/chart/domestic/item/{code}/day?startDateTime=202601010000&endDateTime=202712310000"
    st, txt, err = http_get_debug(
        url,
        headers={"Origin": "https://m.stock.naver.com", "Referer": f"https://m.stock.naver.com/domestic/stock/{code}/total"},
    )
    if err or not txt:
        return None
    try:
        js = json.loads(txt)
        rows = js if isinstance(js, list) else (js.get("priceInfos") or js.get("datas") or [])
        if not isinstance(rows, list) or len(rows) < 6:
            return None
        recent = rows[-10:]
        closes = [float(parse_num(r.get("closePrice") or r.get("close") or 0)) for r in recent]
        opens = [float(parse_num(r.get("openPrice") or r.get("open") or 0)) for r in recent]
        highs = [float(parse_num(r.get("highPrice") or r.get("high") or 0)) for r in recent]
        lows = [float(parse_num(r.get("lowPrice") or r.get("low") or 0)) for r in recent]
        vols = [float(parse_num(r.get("accumulatedTradingVolume") or r.get("volume") or 0)) for r in recent]
        closes_valid = [c for c in closes if c > 0]
        if len(closes_valid) < 5:
            return None

        cur_close = closes_valid[-1]
        ma5 = sum(closes_valid[-5:]) / 5.0
        high10 = max(highs) if highs else max(closes_valid)
        diff_ma5 = (cur_close - ma5) / ma5 * 100.0 if ma5 > 0 else 0.0
        pullback_pct = (cur_close - high10) / high10 * 100.0 if high10 > 0 else 0.0

        has_surge_candle = False
        anchor_open = opens[-1] if opens else cur_close
        for i in range(max(1, len(closes_valid) - 4), len(closes_valid)):
            prev_c = closes_valid[i - 1]
            day_c = closes_valid[i]
            day_o = opens[i] if i < len(opens) else prev_c
            day_v = vols[i] if i < len(vols) else 0
            day_amt_eok = (day_c * day_v) / 100000000.0
            day_ret = (day_c - prev_c) / prev_c * 100.0 if prev_c > 0 else 0.0
            if day_ret >= 6.0 and day_c > day_o and day_amt_eok >= 200.0:
                has_surge_candle = True
                anchor_open = day_o

        latest_row = recent[-1]
        raw_dt = str(latest_row.get("localDate") or latest_row.get("date") or "")[:8]
        fmt_dt = f"{raw_dt[:4]}-{raw_dt[4:6]}-{raw_dt[6:8]}" if len(raw_dt) == 8 else ""
        return {
            "latest_date": fmt_dt,
            "open": opens[-1] if opens else cur_close,
            "high": highs[-1] if highs else cur_close,
            "low": lows[-1] if lows else cur_close,
            "close": cur_close,
            "ma5": ma5,
            "diff_ma5": diff_ma5,
            "pullback_pct": pullback_pct,
            "has_surge_candle": has_surge_candle,
            "anchor_open": anchor_open,
        }
    except Exception:
        return None


def find_verified_catalyst_news(code, name, news_items):
    verified = []
    for n in (news_items or []):
        title = clean_html_text(n.get("title") or "")
        summary = clean_html_text(n.get("summary") or "")
        if not title or name not in title:
            continue
        blob = f"{title} {summary}"
        if any(bad in blob for bad in NEGATIVE_OR_NOISE_KEYWORDS):
            continue
        if not any(good in blob for good in POSITIVE_CATALYST_KEYWORDS):
            continue
        verified.append(title)
    return verified


def analyze_market_regime(indices_list):
    is_headwind = False
    reasons = []
    for idx in (indices_list or []):
        nm = str(idx.get("name") or "")
        dr = str(idx.get("dir") or "")
        val_num = float(parse_num(idx.get("val") or 0))
        if nm in ("KOSPI", "KOSDAQ") and dr == "dn":
            is_headwind = True
            reasons.append(f"{nm} 하락세")
        if "VIX" in nm and val_num >= 22.0:
            is_headwind = True
            reasons.append(f"VIX {val_num:.2f} 경계")
    return is_headwind, reasons


def build_picks(themes_map, news_items, indices_list=None, token="", host=""):
    """장전(넥스트장)~오후 1시 데이트레이딩 & 당일 전량 청산(오버나잇 금지) 기준 추천종목 산출"""
    is_headwind, market_reasons = analyze_market_regime(indices_list)

    sorted_themes = sorted(
        (themes_map or {}).items(),
        key=lambda x: float((x[1] or {}).get("chg", 0)),
        reverse=True,
    )

    candidates = []
    seen_codes = set()
    for t_name, t_info in sorted_themes[:10]:
        stocks = (t_info or {}).get("stocks") or []
        if not stocks:
            continue
        ranked = sorted(
            stocks,
            key=lambda s: (float(s[7] or 0) * 0.001) + float(s[3] or 0),
            reverse=True,
        )
        for rank_idx, s in enumerate(ranked[:2]):
            if not isinstance(s, list) or len(s) < 10:
                continue
            name = str(s[0] or "").strip()
            cur = int(s[1] or 0)
            chg = float(s[3] or 0)
            amt_mil = float(s[7] or 0)
            amt_eok = amt_mil / 100.0
            code = str(s[9] or "").strip()
            if not name or len(code) != 6 or code in seen_codes or cur <= 0:
                continue
            if amt_eok < 100.0:
                continue
            seen_codes.add(code)

            candle = fetch_daily_candles_analysis(code, token, host)
            time.sleep(0.06)

            verified_news = find_verified_catalyst_news(code, name, news_items)
            has_news = len(verified_news) > 0

            ma5_diff = candle["diff_ma5"] if candle else 0.0
            pullback = candle["pullback_pct"] if candle else -3.0
            has_surge = candle["has_surge_candle"] if candle else (chg >= 6.0 and amt_eok >= 300.0)

            is_overheated = (chg >= 15.0) or (ma5_diff >= 8.5)
            is_weak_below_ma5 = (ma5_diff < -2.2) or (pullback < -14.0)
            is_day_pullback = (
                not is_overheated
                and not is_weak_below_ma5
                and (-11.0 <= pullback <= -1.0)
                and (-2.0 <= ma5_diff <= 5.0)
            )

            score = 0
            if rank_idx == 0:
                score += 2
            if amt_eok >= 800.0:
                score += 3
            elif amt_eok >= 300.0:
                score += 2
            elif amt_eok >= 150.0:
                score += 1
            if has_surge:
                score += 2
            if is_day_pullback:
                score += 3
            if has_news:
                score += 2
            if is_overheated:
                score -= 5
            if is_weak_below_ma5:
                score -= 3
            if is_headwind:
                score -= 1

            if is_overheated:
                grade_code = "D"
                grade_label = "D등급 · 단기 과열(추격금지)"
            elif is_weak_below_ma5:
                grade_code = "C"
                grade_label = "C등급 · 5일선 하회(오전반등확인)"
            elif score >= 6 and is_day_pullback:
                grade_code = "A"
                grade_label = "A등급 · 오전 공략 적합"
            elif score >= 4:
                grade_code = "B"
                grade_label = "B등급 · 장초반 눌림 관찰"
            else:
                grade_code = "C"
                grade_label = "C등급 · 수급 탄력 확인"

            strengths = []
            if rank_idx == 0:
                strengths.append(f"{t_name} 대장주")
            else:
                strengths.append(f"{t_name} 핵심 관련주")
            strengths.append(f"거래대금 {amt_eok:,.0f}억 유동성")
            if is_day_pullback:
                strengths.append(f"5일선({ma5_diff:+.1f}%)·단기고점({pullback:.1f}%) 오전 반등 유리 구간")
            elif is_overheated:
                strengths.append(f"5일선 대비 {ma5_diff:+.1f}% 단기 이격 과열")
            elif is_weak_below_ma5:
                strengths.append(f"5일선({ma5_diff:+.1f}%) 하회 상태(장초반 회복 여부 체크)")

            if has_news:
                strengths.append(f"직접 호재({verified_news[0][:26]}...)")
            else:
                strengths.append("직접 호재 공시 없음(수급·거래대금 중심)")

            cautions = []
            if is_overheated:
                cautions.append("넥스트장·장초반 갭상승 추격 금지(관망 권장)")
            else:
                cautions.append("13:00 이후 신규 진입 금지 · 당일 종가 전 전량 청산")
            if is_headwind:
                cautions.append("지수·VIX 역풍 구간(비중 50% 축소·짧은 손절 준수)")

            if is_overheated:
                buy_zone_str = "매수 보류 (과열 관망)"
                target_str = "5일선 안착 확인 후 재산출"
                stop_str = "추격 진입 금지"
                buy1_num = 0
                buy2_num = 0
                target_num = 0
                stop_num = 0
            else:
                buy1_num = int(round(cur * (0.985 if is_headwind else 0.990)))
                buy2_num = int(round(cur * (0.970 if is_headwind else 0.975)))
                target_num = int(round(cur * (1.045 if is_headwind else 1.060)))
                stop_num = int(round(cur * (0.972 if is_headwind else 0.968)))
                buy_zone_str = f"{buy1_num:,}~{buy2_num:,}원"
                target_str = f"{target_num:,}원 ({'+4.5%' if is_headwind else '+6.0%'})"
                stop_str = f"{stop_num:,}원 ({'-2.8%' if is_headwind else '-3.2%'})"

            candidates.append({
                "score": score,
                "name": name,
                "code": code,
                "theme": t_name,
                "grade": grade_label,
                "gradeCode": grade_code,
                "isPullback": is_day_pullback,
                "hasNews": has_news,
                "price": cur,
                "chg": chg,
                "tradeAmtText": f"{amt_eok:,.0f}억",
                "highPullback": f"고점대비 {pullback:.1f}%",
                "maStatus": f"5일선 {ma5_diff:+.1f}% · 당일청산기준",
                "strength": " / ".join(strengths),
                "caution": " / ".join(cautions),
                "buyZone": buy_zone_str,
                "targetPrice": target_str,
                "stopLoss": stop_str,
                "buy1Price": buy1_num,
                "buy2Price": buy2_num,
                "targetNum": target_num,
                "stopNum": stop_num,
            })

    candidates.sort(key=lambda x: (x["score"], parse_num(x["tradeAmtText"])), reverse=True)
    max_picks = 6 if is_headwind else 8
    top_picks = candidates[:max_picks]
    for item in top_picks:
        item.pop("score", None)

    dbg(f"[PICKS-DBG] 오늘의 추천종목 산출 완료 -> {len(top_picks)}종목 (역풍가드={'ON' if is_headwind else 'OFF'})")
    return {
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"),
        "trade_style": "장전(넥스트장)~13:00 집중 · 당일 전량 청산(오버나잇 금지)",
        "market_regime": "headwind" if is_headwind else "normal",
        "market_reasons": market_reasons,
        "picks": top_picks,
    }


def is_weekend_date_str(dt_str):
    try:
        dt_obj = datetime.strptime(dt_str[:10], "%Y-%m-%d")
        return dt_obj.weekday() >= 5  # 5: 토요일, 6: 일요일
    except Exception:
        return False


def update_history_and_build_review(picks_payload, last_trade_date, date_source, token="", host=""):
    """키움 API/일봉 기준 실제 거래일(last_trade_date)과 장 마감(15:30 이후)을 검증하여 휴장일 가짜 복기 차단"""
    now_kst = datetime.now(KST)
    today_str = now_kst.strftime("%Y-%m-%d")
    is_trading_day_today = bool(last_trade_date) and (last_trade_date == today_str) and (not is_weekend_date_str(today_str))
    is_market_closed_today = is_trading_day_today and ((now_kst.hour > 15) or (now_kst.hour == 15 and now_kst.minute >= 30))

    history_path = "data/picks_history.json"
    raw_history = load_json_safe(history_path, {})
    if not isinstance(raw_history, dict):
        raw_history = {}

    # 주말 및 실제 거래일과 일치하지 않는 잘못된 휴장일 스냅샷 자동 정리
    history = {}
    for d_key, d_val in raw_history.items():
        if is_weekend_date_str(d_key):
            dbg(f"[REVIEW-DBG] 휴장일(주말) 더미 스냅샷 제거: {d_key}")
            continue
        snap_trade_dt = str((d_val or {}).get("trade_date") or d_key)
        if snap_trade_dt != d_key:
            dbg(f"[REVIEW-DBG] 비영업일 불일치 스냅샷 제거: {d_key} (실제거래일 {snap_trade_dt})")
            continue
        history[d_key] = d_val

    current_picks = picks_payload.get("picks") or []
    # 오늘이 실제 영업일일 때만 오전(13시 이전) 또는 첫 실행 스냅샷을 저장
    if is_trading_day_today:
        if today_str not in history or now_kst.hour < 13:
            history[today_str] = {
                "trade_date": last_trade_date,
                "recorded_at": picks_payload.get("updated_at") or now_kst.strftime("%Y-%m-%d %H:%M:%S"),
                "market_regime": picks_payload.get("market_regime", "normal"),
                "market_reasons": picks_payload.get("market_reasons", []),
                "picks": current_picks,
            }

    sorted_dates_keep = sorted(history.keys(), reverse=True)[:14]
    history = {d: history[d] for d in sorted_dates_keep}
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

    review_dates = []
    for dt_str in sorted(history.keys(), reverse=True)[:7]:
        # 오늘이 실제 영업일이더라도 아직 장 마감(15:30) 전이면 당일 복기는 확정하지 않고 건너뜀
        if dt_str == today_str and not is_market_closed_today:
            dbg(f"[REVIEW-DBG] 금일({dt_str}) 장 진행 중(15:30 이전)이므로 장 마감 후 복기 확정 대기")
            continue

        snap = history.get(dt_str) or {}
        snap_picks = snap.get("picks") or []
        reviewed_items = []
        win_cnt = 0
        loss_cnt = 0
        avoid_cnt = 0
        flat_cnt = 0

        for p in snap_picks:
            code = str(p.get("code") or "").strip()
            name = str(p.get("name") or "").strip()
            base_price = int(p.get("price") or 0)
            grade_code = str(p.get("gradeCode") or "B").upper()
            target_p = int(p.get("targetNum") or 0)
            stop_p = int(p.get("stopNum") or 0)

            candle = fetch_daily_candles_analysis(code, token, host) if code else None
            time.sleep(0.05)

            actual_open = int(candle["open"]) if candle else base_price
            actual_high = int(candle["high"]) if candle else base_price
            actual_low = int(candle["low"]) if candle else base_price
            actual_close = int(candle["close"]) if candle else base_price
            close_chg_pct = ((actual_close - base_price) / base_price * 100.0) if base_price > 0 else 0.0
            high_chg_pct = ((actual_high - base_price) / base_price * 100.0) if base_price > 0 else 0.0

            if grade_code == "D":
                if close_chg_pct < 0:
                    outcome = "관망적중 (고점조정 회피)"
                    outcome_code = "avoid_ok"
                    comment = f"과열 경고 후 종가 {close_chg_pct:+.2f}% 하락 마감 — 추격 금지 원칙 적중"
                else:
                    outcome = "과열관망 (변동성주의)"
                    outcome_code = "avoid_ok"
                    comment = f"고점 이격 부담 속 장중 변동성 확대(고점 {high_chg_pct:+.2f}% / 종가 {close_chg_pct:+.2f}%)"
                avoid_cnt += 1
            elif target_p > 0 and actual_high >= target_p:
                outcome = "목표달성 (익절성공)"
                outcome_code = "win"
                comment = f"장중 고가 {actual_high:,}원({high_chg_pct:+.2f}%) 도달로 1차 목표가({target_p:,}원) 달성"
                win_cnt += 1
            elif stop_p > 0 and actual_low <= stop_p and actual_close < base_price:
                outcome = "손절이탈 (리스크관리)"
                outcome_code = "loss"
                comment = f"장중 저가 {actual_low:,}원으로 손절선({stop_p:,}원) 이탈 — 짧은 손절 준수 필요"
                loss_cnt += 1
            else:
                outcome = "당일청산 (보합·소폭변동)"
                outcome_code = "flat"
                comment = f"목표·손절 미도달, 13:00 데이 청산 기준 종가 {actual_close:,}원({close_chg_pct:+.2f}%) 마감"
                flat_cnt += 1

            reviewed_items.append({
                "name": name,
                "code": code,
                "theme": p.get("theme") or "",
                "grade": p.get("grade") or "",
                "gradeCode": grade_code,
                "basePrice": base_price,
                "buyZone": p.get("buyZone") or "-",
                "targetPrice": p.get("targetPrice") or "-",
                "stopLoss": p.get("stopLoss") or "-",
                "actualOpen": actual_open,
                "actualHigh": actual_high,
                "actualLow": actual_low,
                "actualClose": actual_close,
                "closeChgPct": round(close_chg_pct, 2),
                "highChgPct": round(high_chg_pct, 2),
                "outcome": outcome,
                "outcomeCode": outcome_code,
                "comment": comment,
            })

        total_actionable = win_cnt + loss_cnt + flat_cnt
        win_rate = round((win_cnt / total_actionable * 100.0), 1) if total_actionable > 0 else 0.0

        improvements = []
        if snap.get("market_regime") == "headwind":
            improvements.append("지수·VIX 역풍장에서는 장초반 10시 이전 첫 반등 파동에서만 짧게 익절하고 13시 전 전량 현금화하는 전략이 유효합니다.")
        if loss_cnt > win_cnt:
            improvements.append("손절선 이탈 종목 비중이 높아 진입 시 1차 매수 호가를 현재가 대비 -1.5%~-2% 더 아래 눌림목으로 보수화할 필요가 있습니다.")
        else:
            improvements.append("거래대금 상위 대장주 중심 선별이 유효했으며, 5일선 이격 과열(D등급) 추격 배제 원칙을 지속 유지하세요.")
        if avoid_cnt > 0:
            improvements.append(f"단기 과열(D등급) {avoid_cnt}종목은 매수 보류 처리하여 고점 물림 리스크를 사전 차단했습니다.")

        review_dates.append({
            "date": dt_str,
            "recorded_at": snap.get("recorded_at") or dt_str,
            "summary": {
                "total": len(reviewed_items),
                "win": win_cnt,
                "loss": loss_cnt,
                "flat": flat_cnt,
                "avoid": avoid_cnt,
                "winRate": win_rate,
            },
            "briefing": " ".join(improvements),
            "items": reviewed_items,
        })

    if not is_trading_day_today:
        market_status_msg = f"오늘은 휴장일({today_str})입니다. 장이 열리지 않아 신규 복기를 생성하지 않으며, 직전 실제 영업일({last_trade_date or '없음'}) 기준 데이터만 유지합니다."
    elif not is_market_closed_today:
        market_status_msg = f"금일({today_str})은 실제 영업일이며 장 마감(15:30) 전입니다. 15:30 장 마감 후 당일 추천종목 대비 실제 주가 흐름 복기가 자동 확정됩니다."
    else:
        market_status_msg = f"금일({today_str}) 장 마감 기준 실제 시가·고가·저가·종가 복기가 완료되었습니다."

    dbg(f"[REVIEW-DBG] 종목복기 생성 완료 -> {len(review_dates)}일치 / 상태: {market_status_msg}")
    return {
        "updated_at": now_kst.strftime("%Y-%m-%d %H:%M:%S"),
        "is_trading_day": is_trading_day_today,
        "last_trade_date": last_trade_date,
        "date_source": date_source,
        "market_status_msg": market_status_msg,
        "reviews": review_dates,
    }


if __name__ == "__main__":
    dbg("=== 시장 데이터 수집 시작 ===")
    token, host = fetch_kiwoom_token_if_allowed()
    last_trade_date, date_source = detect_latest_market_trade_date(token, host)

    indices_payload = build_indices()
    with open("data/indices.json", "w", encoding="utf-8") as f:
        json.dump(indices_payload, f, ensure_ascii=False, indent=2)

    themes_payload = build_themes(token, host)
    with open("data/themes.json", "w", encoding="utf-8") as f:
        json.dump(themes_payload, f, ensure_ascii=False, indent=2)

    news_payload = build_news(themes_payload.get("themes"))
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(news_payload, f, ensure_ascii=False, indent=2)

    picks_payload = build_picks(
        themes_payload.get("themes"),
        news_payload.get("items"),
        indices_payload.get("indices"),
        token,
        host,
    )
    with open("data/picks.json", "w", encoding="utf-8") as f:
        json.dump(picks_payload, f, ensure_ascii=False, indent=2)

    review_payload = update_history_and_build_review(
        picks_payload,
        last_trade_date,
        date_source,
        token,
        host,
    )
    with open("data/review.json", "w", encoding="utf-8") as f:
        json.dump(review_payload, f, ensure_ascii=False, indent=2)
    dbg("=== Done generating data/*.json ===")
