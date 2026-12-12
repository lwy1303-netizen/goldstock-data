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
        "Referer": "https://stock.naver.com/",
        "Accept": "application/json, text/plain, text/html, */*",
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


def load_existing_indices_map():
    path = "data/indices.json"
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            js = json.load(f)
        return {item.get("name"): item for item in (js.get("indices") or []) if item.get("name")}
    except Exception:
        return {}


def fetch_stock_api_quote(label, url):
    st, txt, err = http_get_debug(
        url,
        headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/"},
    )
    if err or not txt:
        return None
    try:
        js = json.loads(txt)
        if not isinstance(js, dict):
            return None
        raw_val = (
            js.get("closePrice")
            or js.get("nowVal")
            or js.get("calcPrice")
            or js.get("tradePrice")
            or js.get("price")
        )
        raw_chg = (
            js.get("compareToPreviousClosePrice")
            or js.get("changeVal")
            or js.get("fluctuations")
            or 0
        )
        raw_pct = js.get("fluctuationsRatio") or js.get("changeRate") or 0
        val = parse_num(raw_val)
        chg = parse_num(raw_chg)
        pct = parse_num(raw_pct)
        code = str((js.get("compareToPreviousPrice") or {}).get("code", ""))
        if code in ("4", "5"):
            chg = -abs(chg)
            pct = -abs(pct)
        if val > 0:
            return fmt_card(label, val, chg, pct)
    except Exception:
        pass
    return None


def fetch_investor_supply_cards():
    cards = []
    for mkt, title in [("KOSPI", "코스피 투자자 수급 (억)"), ("KOSDAQ", "코스닥 투자자 수급 (억)")]:
        urls = [
            f"https://m.stock.naver.com/api/index/{mkt}/trend",
            f"https://m.stock.naver.com/api/domestic/market/{mkt}/investor",
            f"https://api.stock.naver.com/index/{mkt}/investor",
        ]
        for u in urls:
            st, txt, err = http_get_debug(
                u,
                headers={"Origin": "https://m.stock.naver.com", "Referer": f"https://m.stock.naver.com/domestic/index/{mkt}/total"},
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
                    cards.append({
                        "name": title,
                        "type": "supply",
                        "rows": [
                            {"label": "외국인", "val": m_f.group(1)},
                            {"label": "기관", "val": m_o.group(1)},
                            {"label": "개인", "val": m_i.group(1)},
                        ],
                    })
                    break
            except Exception:
                continue
    return cards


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
                by_name[label] = fmt_card(label, nv, cv, cr)
            except Exception:
                pass

    for sup in fetch_investor_supply_cards():
        by_name[sup["name"]] = sup

    quote_specs = [
        ("원/달러 환율", [
            "https://api.stock.naver.com/marketindex/exchange/FX_USDKRW",
            "https://m.stock.naver.com/api/marketindex/exchange/FX_USDKRW",
        ]),
        ("WTI 국제유가", [
            "https://api.stock.naver.com/marketindex/commodities/CMDT_CL",
            "https://m.stock.naver.com/api/marketindex/commodities/CMDT_CL",
        ]),
        ("나스닥 100 선물", [
            "https://api.stock.naver.com/futures/NQcv1/basic",
            "https://m.stock.naver.com/api/futures/NQcv1/basic",
            "https://api.stock.naver.com/index/NQcv1/basic",
        ]),
        ("DOW JONES", [
            "https://m.stock.naver.com/api/index/DJI@DJI/basic",
            "https://api.stock.naver.com/index/.DJI/basic",
            "https://m.stock.naver.com/api/index/.DJI/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:DJI@DJI",
        ]),
        ("NASDAQ", [
            "https://m.stock.naver.com/api/index/NAS@IXIC/basic",
            "https://api.stock.naver.com/index/.IXIC/basic",
            "https://m.stock.naver.com/api/index/.IXIC/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:NAS@IXIC",
        ]),
        ("S&P 500", [
            "https://m.stock.naver.com/api/index/SPI@SPX/basic",
            "https://api.stock.naver.com/index/.INX/basic",
            "https://m.stock.naver.com/api/index/.INX/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:SPI@SPX",
        ]),
        ("필라델피아 반도체", [
            "https://m.stock.naver.com/api/index/NAS@SOX/basic",
            "https://api.stock.naver.com/index/.SOX/basic",
            "https://m.stock.naver.com/api/index/.SOX/basic",
            "https://polling.finance.naver.com/api/realtime?query=SERVICE_WORLD_INDEX:NAS@SOX",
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

    ordered_names = [
        "KOSPI",
        "KOSDAQ",
        "코스피200 선물",
        "코스피 투자자 수급 (억)",
        "코스닥 투자자 수급 (억)",
        "나스닥 100 선물",
        "원/달러 환율",
        "DOW JONES",
        "NASDAQ",
        "S&P 500",
        "필라델피아 반도체",
        "WTI 국제유가",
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

    dbg(f"[IDX-DBG] 최종 지수 개수: {len(out)} / {len(ordered_names)}")
    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "indices": out}


def build_news():
    items = []
    endpoints = [
        ("MOB_API", "https://m.stock.naver.com/api/news/list?category=FLASHNEWS&page=1&pageSize=24", "https://m.stock.naver.com", "https://m.stock.naver.com/"),
        ("PC_API", "https://stock.naver.com/api/domestic/news/list?category=FLASHNEWS&page=1&pageSize=24", "https://stock.naver.com", "https://stock.naver.com/news/flashnews"),
    ]
    for tag, api_url, origin, referer in endpoints:
        status, txt, err = http_get_debug(api_url, headers={"Origin": origin, "Referer": referer})
        if err:
            continue
        try:
            js = json.loads(txt)
            news_list = js if isinstance(js, list) else (js.get("items") or js.get("newsList") or js.get("result") or [])
            if isinstance(news_list, dict):
                news_list = news_list.get("items") or news_list.get("newsList") or []
            for idx, row in enumerate(news_list[:24], start=1):
                title = re.sub(r"<[^>]+>", "", str(row.get("tit") or row.get("title") or "")).strip()
                if not title:
                    continue
                sub = re.sub(r"<[^>]+>", "", str(row.get("subcontent") or row.get("summary") or title)).strip()
                oid = str(row.get("oid") or row.get("officeId") or "")
                aid = str(row.get("aid") or row.get("articleId") or "")
                url = (
                    f"https://n.news.naver.com/mnews/article/{oid}/{aid}"
                    if (oid and aid)
                    else "https://stock.naver.com/news/flashnews"
                )
                dt_raw = str(row.get("dt") or row.get("datetime") or "")
                tm = f"{dt_raw[8:10]}:{dt_raw[10:12]}" if len(dt_raw) >= 12 else datetime.now(KST).strftime("%H:%M")
                items.append({
                    "id": idx,
                    "category": "속보",
                    "theme": "실시간 시황",
                    "stock": str(row.get("ohnm") or row.get("officeName") or "시장 속보"),
                    "picks": [],
                    "time": tm,
                    "url": url,
                    "title": title,
                    "summary": sub[:140],
                    "detail": f"{title}\n\n{sub}",
                })
            dbg(f"[NEWS-DBG] {tag} 성공 -> {len(items)}건 수집")
            if items:
                break
        except Exception:
            continue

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


def parse_theme_list_from_json_obj(obj):
    found = []
    def walk(node):
        if isinstance(node, list):
            for el in node:
                if isinstance(el, dict):
                    name = str(el.get("name") or el.get("themeName") or el.get("themaNm") or el.get("title") or "").strip()
                    code = str(el.get("no") or el.get("code") or el.get("themeId") or el.get("themeNo") or "").strip()
                    chg_raw = el.get("changeRate") or el.get("fluctuationsRatio") or el.get("chg") or el.get("rate") or 0
                    if name and code and len(code) <= 10:
                        found.append((code, name, float(parse_num(chg_raw))))
                walk(el)
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
    walk(obj)
    uniq = {}
    for c, n, ch in found:
        if c not in uniq:
            uniq[c] = (c, n, ch)
    return list(uniq.values())


def parse_stocks_from_json_obj(obj):
    stocks = []
    seen = set()
    def walk(node):
        if isinstance(node, list):
            for el in node:
                if isinstance(el, dict):
                    raw_c = str(el.get("itemCode") or el.get("stockCode") or el.get("code") or el.get("stk_cd") or "")
                    m6 = re.search(r"(\d{6})", raw_c)
                    code = m6.group(1) if m6 else ""
                    s_name = str(el.get("stockName") or el.get("itemName") or el.get("name") or el.get("stk_nm") or "").strip()
                    if len(code) == 6 and s_name and code not in seen:
                        seen.add(code)
                        cur = int(parse_num(el.get("closePrice") or el.get("nowVal") or el.get("cur_prc") or 0))
                        diff = int(parse_num(el.get("compareToPreviousClosePrice") or el.get("changeVal") or el.get("pred_pre") or 0))
                        chg = float(parse_num(el.get("fluctuationsRatio") or el.get("changeRate") or el.get("flu_rt") or 0))
                        vol = int(parse_num(el.get("accumulatedTradingVolume") or el.get("acc_trde_qty") or el.get("vol") or 0))
                        amt = int(parse_num(el.get("accumulatedTradingValue") or el.get("trde_prica") or el.get("amt") or 0))
                        if chg < 0 and diff > 0:
                            diff = -diff
                        stocks.append([s_name, cur, diff, chg, 0, 0, vol, amt, 0, code])
                walk(el)
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
    walk(obj)
    return stocks


def build_naver_themes_fallback():
    dbg("[THEME-DBG] Npay 증권 / 네이버 테마 수집기 실행")

    # 1) Npay 증권 테마 API 후보 시도
    api_candidates = [
        ("STOCK_API_THEMES", "https://stock.naver.com/api/domestic/market/theme?page=1&pageSize=30", "https://stock.naver.com", "https://stock.naver.com/market/stock/kr/theme"),
        ("MOB_API_THEMES", "https://m.stock.naver.com/api/domestic/market/theme?page=1&pageSize=30", "https://m.stock.naver.com", "https://m.stock.naver.com/"),
    ]
    for tag, u, orig, ref in api_candidates:
        st, txt, err = http_get_debug(u, headers={"Origin": orig, "Referer": ref})
        if err or not txt:
            dbg(f"[THEME-DBG] {tag} 실패 -> status={st}, err={err}")
            continue
        try:
            js = json.loads(txt)
            t_list = parse_theme_list_from_json_obj(js)
            dbg(f"[THEME-DBG] {tag} 테마 추출 수 -> {len(t_list)}개")
            if t_list:
                themes = {}
                for t_code, t_name, t_chg in t_list[:28]:
                    stocks = []
                    for d_url in [
                        f"https://stock.naver.com/api/domestic/market/theme/{t_code}/stocks?page=1&pageSize=40",
                        f"https://m.stock.naver.com/api/domestic/market/theme/{t_code}/stocks?page=1&pageSize=40",
                    ]:
                        dst, dtxt, derr = http_get_debug(d_url, headers={"Origin": orig, "Referer": ref})
                        if not derr and dtxt:
                            try:
                                djs = json.loads(dtxt)
                                stocks = parse_stocks_from_json_obj(djs)
                                if stocks:
                                    break
                            except Exception:
                                pass
                    time.sleep(0.1)
                    if stocks:
                        themes[t_name] = {"chg": t_chg, "stocks": stocks}
                if themes:
                    dbg(f"[THEME-DBG] Npay API 테마 로드 완료 -> {len(themes)}개")
                    return themes
        except Exception as e:
            dbg(f"[THEME-DBG] {tag} JSON 파싱 예외 -> {e}")

    # 2) Npay 증권 웹페이지(/market/stock/kr/theme) HTML 파싱 시도
    st, html, err = http_get_debug("https://stock.naver.com/market/stock/kr/theme", encoding="utf-8")
    if not err and html:
        m_nd = re.search(r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, flags=re.S)
        if m_nd:
            try:
                nd_js = json.loads(m_nd.group(1))
                t_list = parse_theme_list_from_json_obj(nd_js)
                dbg(f"[THEME-DBG] __NEXT_DATA__ 테마 추출 수 -> {len(t_list)}개")
                if t_list:
                    themes = {}
                    for t_code, t_name, t_chg in t_list[:28]:
                        themes[t_name] = {"chg": t_chg, "stocks": []}
                    return themes
            except Exception as e:
                dbg(f"[THEME-DBG] __NEXT_DATA__ 파싱 실패 -> {e}")

        raw_pairs = re.findall(r'href=["\']([^"\']*theme[^"\']*)["\'][^>]*>(.*?)</a>', html, flags=re.S | re.I)
        seen = set()
        themes = {}
        for href, raw_n in raw_pairs:
            name = re.sub(r"<[^>]+>", " ", raw_n)
            name = re.sub(r"\s+", " ", name).strip()
            if not name or len(name) > 35 or name in seen:
                continue
            if any(k in href.lower() for k in ["no=", "theme/", "code="]):
                seen.add(name)
                themes[name] = {"chg": 0.0, "stocks": []}
                if len(themes) >= 28:
                    break
        dbg(f"[THEME-DBG] HTML 테마 링크 추출 수 -> {len(themes)}개")
        if themes:
            return themes

    dbg("[THEME-DBG] 모든 테마 소스에서 0개 반환")
    return {}


def build_themes():
    token, host = fetch_kiwoom_token_if_allowed()
    themes = fetch_kiwoom_themes_and_stocks(token, host)
    if not themes:
        themes = build_naver_themes_fallback()
    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "themes": themes}


if __name__ == "__main__":
    dbg("=== 시장 데이터 수집 시작 ===")
    with open("data/indices.json", "w", encoding="utf-8") as f:
        json.dump(build_indices(), f, ensure_ascii=False, indent=2)
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(build_news(), f, ensure_ascii=False, indent=2)
    with open("data/themes.json", "w", encoding="utf-8") as f:
        json.dump(build_themes(), f, ensure_ascii=False, indent=2)
    dbg("=== Done generating data/*.json ===")
