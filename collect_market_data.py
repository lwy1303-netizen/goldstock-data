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


def http_get_debug(url, headers=None, timeout=12, encoding="utf-8"):
    hdrs = {
        "User-Agent": UA,
        "Referer": "https://finance.naver.com/",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            raw = resp.read()
        try:
            text = raw.decode(encoding)
        except Exception:
            text = raw.decode("euc-kr", errors="replace")
        return status, text, None
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_body = e.read().decode("utf-8", errors="replace")[:400]
        except Exception:
            pass
        return e.code, err_body, f"HTTPError {e.code}: {e.reason} | body={err_body}"
    except Exception as e:
        return 0, "", f"RequestException: {type(e).__name__}: {e}"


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
            raw_text = resp.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw_text)
            return status, parsed, raw_text, None
        except Exception as je:
            return status, None, raw_text[:400], f"JSONDecodeError: {je} | raw={raw_text[:300]}"
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_body = e.read().decode("utf-8", errors="replace")[:400]
        except Exception:
            pass
        return e.code, None, err_body, f"HTTPError {e.code}: {e.reason} | body={err_body}"
    except Exception as e:
        return 0, None, "", f"RequestException: {type(e).__name__}: {e}"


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


def fetch_investor_supply(sosok="01", title="코스피 투자자 수급 (억)"):
    url = f"https://finance.naver.com/sise/sise_index_day.naver?code={'KOSPI' if sosok == '01' else 'KOSDAQ'}&page=1"
    status, html, err = http_get_debug(url, encoding="euc-kr")
    if err or not html:
        dbg(f"[IDX-DBG] 수급({title}) 조회 실패 -> status={status}, err={err}")
        return None
    m_frg = re.search(r"외국인.*?([+-]?[\d,]+)", html, flags=re.S)
    m_org = re.search(r"기관.*?([+-]?[\d,]+)", html, flags=re.S)
    m_ind = re.search(r"개인.*?([+-]?[\d,]+)", html, flags=re.S)
    if m_frg and m_org and m_ind:
        return {
            "name": title,
            "type": "supply",
            "rows": [
                {"label": "외국인", "val": m_frg.group(1)},
                {"label": "기관", "val": m_org.group(1)},
                {"label": "개인", "val": m_ind.group(1)},
            ],
        }
    dbg(f"[IDX-DBG] 수급({title}) 정규식 매칭 실패 (html_len={len(html)})")
    return None


def fetch_world_index_from_html(label, code):
    url = f"https://finance.naver.com/world/sise.naver?symbol={code}"
    status, html, err = http_get_debug(url, encoding="euc-kr")
    if err or not html:
        dbg(f"[IDX-DBG] 해외 HTML({label}, {code}) 실패 -> status={status}, err={err}")
        return None
    m_val = re.search(r'<strong class="trade_pt">([^<]+)</strong>', html)
    m_chg = re.search(r'<span class="num_s">([^<]+)</span>', html)
    m_pct = re.search(r'<span class="num_p">([^<]+)</span>', html)
    if m_val:
        val = parse_num(m_val.group(1))
        chg = parse_num(m_chg.group(1)) if m_chg else 0
        pct = parse_num(m_pct.group(1)) if m_pct else 0.0
        if val > 0:
            return fmt_card(label, val, chg, pct)
    dbg(f"[IDX-DBG] 해외 HTML({label}, {code}) 시세 파싱 실패")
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
        if err:
            dbg(f"[IDX-DBG] 국내지수({label}) 실패 -> status={status}, err={err}")
            continue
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
        except Exception as e:
            dbg(f"[IDX-DBG] 국내지수({label}) JSON 파싱 예외 -> {e}")

    for sosok, label in [("01", "코스피 투자자 수급 (억)"), ("02", "코스닥 투자자 수급 (억)")]:
        sup = fetch_investor_supply(sosok, label)
        if sup:
            by_name[label] = sup

    m_status, m_html, m_err = http_get_debug("https://finance.naver.com/marketindex/", encoding="euc-kr")
    if m_err:
        dbg(f"[IDX-DBG] marketindex 조회 실패 -> status={m_status}, err={m_err}")
    else:
        m_usd = re.search(
            r'class="head usd".*?class="value">([\d,.]+)</span>.*?class="change">\s*([\d,.]+)</span>.*?class="blind">(상승|하락|보합)',
            m_html,
            flags=re.S,
        )
        if m_usd:
            v = parse_num(m_usd.group(1))
            c = parse_num(m_usd.group(2))
            if m_usd.group(3) == "하락":
                c = -abs(c)
            pct = (c / (v - c) * 100.0) if (v - c) else 0.0
            by_name["원/달러 환율"] = fmt_card("원/달러 환율", v, c, pct)
        else:
            dbg("[IDX-DBG] 원/달러 환율 정규식 매칭 실패")

        m_wti = re.search(
            r'class="head oil".*?class="value">([\d,.]+)</span>.*?class="change">\s*([\d,.]+)</span>.*?class="blind">(상승|하락|보합)',
            m_html,
            flags=re.S,
        )
        if m_wti:
            v = parse_num(m_wti.group(1))
            c = parse_num(m_wti.group(2))
            if m_wti.group(3) == "하락":
                c = -abs(c)
            pct = (c / (v - c) * 100.0) if (v - c) else 0.0
            by_name["WTI 국제유가"] = fmt_card("WTI 국제유가", v, c, pct)
        else:
            dbg("[IDX-DBG] WTI 국제유가 정규식 매칭 실패")

    world_targets = [
        ("나스닥 100 선물", "NQcv1"),
        ("DOW JONES", "DJI@DJI"),
        ("NASDAQ", "NAS@IXIC"),
        ("S&P 500", "SPI@SPX"),
        ("필라델피아 반도체", "NAS@SOX"),
    ]
    for label, sym in world_targets:
        card = None
        last_err = ""
        for api_url in [
            f"https://api.stock.naver.com/index/{sym}/basic",
            f"https://api.stock.naver.com/futures/{sym}/basic",
        ]:
            st, txt, err = http_get_debug(
                api_url,
                headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/"},
            )
            if err:
                last_err = f"{api_url} -> {err}"
                continue
            try:
                js = json.loads(txt)
                val = parse_num(js.get("closePrice") or js.get("nowVal") or js.get("calcPrice"))
                chg = parse_num(js.get("compareToPreviousClosePrice") or js.get("changeVal"))
                pct = parse_num(js.get("fluctuationsRatio") or js.get("changeRate"))
                code = str((js.get("compareToPreviousPrice") or {}).get("code", ""))
                if code in ("4", "5"):
                    chg = -abs(chg)
                    pct = -abs(pct)
                if val > 0:
                    card = fmt_card(label, val, chg, pct)
                    break
                last_err = f"{api_url} -> val<=0 (keys={list(js.keys())[:8]})"
            except Exception as e:
                last_err = f"{api_url} -> parse err: {e}"
        if not card:
            dbg(f"[IDX-DBG] 해외API 실패 [{label}] {last_err}")
            card = fetch_world_index_from_html(label, sym)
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
            dbg(f"[IDX-DBG] '{name}' 신규수집 실패 -> 이전 저장값(prev_map) 유지")
            out.append(prev_map[name])
        else:
            dbg(f"[IDX-DBG] '{name}' 신규수집 및 이전값 모두 없음")

    for name, item in by_name.items():
        if name not in ordered_names:
            out.append(item)

    dbg(f"[IDX-DBG] 최종 indices 개수: {len(out)} / {len(ordered_names)}")
    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "indices": out}


def build_news():
    items = []
    endpoints = [
        ("PC_API", "https://stock.naver.com/api/domestic/news/list?category=FLASHNEWS&page=1&pageSize=24", "https://stock.naver.com", "https://stock.naver.com/news/flashnews"),
        ("MOB_API", "https://m.stock.naver.com/api/news/list?category=FLASHNEWS&page=1&pageSize=24", "https://m.stock.naver.com", "https://m.stock.naver.com/"),
    ]
    for tag, api_url, origin, referer in endpoints:
        status, txt, err = http_get_debug(api_url, headers={"Origin": origin, "Referer": referer})
        if err:
            dbg(f"[NEWS-DBG] {tag} 실패 -> status={status}, err={err}")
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
        except Exception as e:
            dbg(f"[NEWS-DBG] {tag} JSON 파싱 예외 -> {e}")

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "items": items}


def fetch_kiwoom_token_debug():
    appkey = os.environ.get("KIWOOM_APPKEY", "").strip()
    secret = os.environ.get("KIWOOM_SECRETKEY", "").strip()
    dbg(f"[KIWOOM-DBG] 환경변수 확인 -> appkey_len={len(appkey)}, secretkey_len={len(secret)}")
    if not appkey or not secret:
        dbg("[KIWOOM-DBG] KIWOOM_APPKEY 또는 KIWOOM_SECRETKEY가 비어 있습니다.")
        return None, ""

    for host in ["https://api.kiwoom.com", "https://mockapi.kiwoom.com"]:
        token_url = f"{host}/oauth2/token"
        status, parsed, raw_txt, err = http_post_json_debug(
            token_url,
            {
                "grant_type": "client_credentials",
                "appkey": appkey,
                "secretkey": secret,
            },
        )
        if err:
            dbg(f"[KIWOOM-DBG] 토큰 요청 실패 ({token_url}) -> status={status}, err={err}")
            continue
        token = ""
        if isinstance(parsed, dict):
            token = str(parsed.get("token") or parsed.get("access_token") or "").strip()
            if not token:
                dbg(f"[KIWOOM-DBG] 토큰 필드 없음 ({token_url}) -> status={status}, keys={list(parsed.keys())}, body={str(parsed)[:300]}")
        if token:
            dbg(f"[KIWOOM-DBG] 토큰 발급 성공 ({token_url}) -> token_len={len(token)}")
            return token, host
    return None, ""


def fetch_kiwoom_themes_and_stocks_debug(token, host):
    if not token or not host:
        return {}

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
    status, parsed, raw_txt, err = http_post_json_debug(thme_url, body_90001, headers=headers_90001)
    if err:
        dbg(f"[KIWOOM-DBG] ka90001 호출 실패 -> status={status}, err={err}")
        return {}

    if not isinstance(parsed, dict):
        dbg(f"[KIWOOM-DBG] ka90001 비정상 응답 -> status={status}, raw={raw_txt[:300]}")
        return {}

    ret_code = parsed.get("return_code")
    ret_msg = parsed.get("return_msg")
    rows = parsed.get("thema_grp") or parsed.get("output") or parsed.get("list") or []
    dbg(f"[KIWOOM-DBG] ka90001 응답 -> status={status}, return_code={ret_code}, return_msg={ret_msg}, keys={list(parsed.keys())}, rows={len(rows) if isinstance(rows, list) else 'non-list'}")

    if not isinstance(rows, list) or not rows:
        dbg("[KIWOOM-DBG] ka90001 테마 리스트가 비어있어 네이버 테마 폴백으로 전환합니다.")
        return {}

    themes = {}
    sample_logged = False
    for r in rows[:28]:
        t_name = str(r.get("thema_nm") or r.get("name") or "").strip()
        if not t_name:
            continue
        t_chg = float(parse_num(r.get("flu_rt") or r.get("chg") or 0))
        thema_cd = str(r.get("thema_grp_cd") or r.get("code") or "").strip()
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
            d_st, d_parsed, d_raw, d_err = http_post_json_debug(thme_url, body_90002, headers=headers_90002)
            if d_err or not isinstance(d_parsed, dict):
                if not sample_logged:
                    dbg(f"[KIWOOM-DBG] ka90002 샘플 실패(thema_cd={thema_cd}, {t_name}) -> status={d_st}, err={d_err}")
                    sample_logged = True
            else:
                s_rows = d_parsed.get("thema_comp_stk") or d_parsed.get("result_list") or d_parsed.get("output") or d_parsed.get("list") or []
                if not sample_logged:
                    dbg(f"[KIWOOM-DBG] ka90002 샘플 응답(thema_cd={thema_cd}, {t_name}) -> return_code={d_parsed.get('return_code')}, return_msg={d_parsed.get('return_msg')}, keys={list(d_parsed.keys())}, s_rows={len(s_rows) if isinstance(s_rows, list) else 0}")
                    sample_logged = True
                for sr in s_rows:
                    raw_code = str(sr.get("stk_cd") or sr.get("code") or "")
                    m_6 = re.search(r"(\d{6})", raw_code)
                    code = m_6.group(1) if m_6 else ""
                    s_name = str(sr.get("stk_nm") or sr.get("name") or "").strip()
                    if len(code) != 6 or not s_name:
                        continue
                    cur = int(parse_num(sr.get("cur_prc") or sr.get("close") or 0))
                    diff = int(parse_num(sr.get("pred_pre") or sr.get("diff") or 0))
                    chg = float(parse_num(sr.get("flu_rt") or sr.get("chg") or 0))
                    bid = int(parse_num(sr.get("buy_fpr_bid") or sr.get("bid") or 0))
                    ask = int(parse_num(sr.get("sel_fpr_bid") or sr.get("ask") or 0))
                    vol = int(parse_num(sr.get("acc_trde_qty") or sr.get("trde_qty") or sr.get("vol") or 0))
                    amt = int(parse_num(sr.get("trde_prica") or sr.get("trde_amt") or sr.get("amt") or 0))
                    prev_vol = int(parse_num(sr.get("prev_trde_qty") or sr.get("prev_vol") or 0))
                    if chg < 0 and diff > 0:
                        diff = -diff
                    stocks.append([s_name, cur, diff, chg, bid, ask, vol, amt, prev_vol, code])
            time.sleep(0.22)
        themes[t_name] = {"chg": t_chg, "stocks": stocks}

    if themes:
        dbg(f"[KIWOOM-DBG] 키움 테마 로드 완료 -> {len(themes)}개 테마")
        return themes
    return {}


def build_themes():
    token, host = fetch_kiwoom_token_debug()
    themes = fetch_kiwoom_themes_and_stocks_debug(token, host)
    if themes:
        return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "themes": themes}

    dbg("[THEME-DBG] 네이버 금융 테마 수집기로 대체 실행 시작")
    status, html, err = http_get_debug("https://finance.naver.com/sise/theme.naver", encoding="euc-kr")
    if err or not html:
        dbg(f"[THEME-DBG] 네이버 테마 목록 요청 실패 -> status={status}, err={err}")
        return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "themes": {}}

    trs = re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S)
    theme_links = []
    for tr in trs:
        m_link = re.search(r'href="(/sise/sise_group_detail\.naver\?type=theme&no=\d+)"[^>]*>([^<]+)</a>', tr)
        m_pct = re.search(r'<td class="number col_type2[^"]*"[^>]*>(.*?)</td>', tr, flags=re.S)
        if m_link and m_pct:
            href = m_link.group(1)
            t_name = re.sub(r"&#183;|&middot;", "·", m_link.group(2)).strip()
            t_chg = float(parse_num(re.sub(r"<[^>]+>", "", m_pct.group(1))))
            theme_links.append((href, t_name, t_chg))

    dbg(f"[THEME-DBG] 네이버 테마 목록 추출 수 -> {len(theme_links)}개")
    for href, t_name, t_chg in theme_links[:28]:
        stocks = []
        s_status, sub_html, s_err = http_get_debug(f"https://finance.naver.com{href}", encoding="euc-kr")
        if s_err or not sub_html:
            dbg(f"[THEME-DBG] 테마 상세 실패({t_name}) -> status={s_status}, err={s_err}")
            continue
        sub_trs = re.findall(r"<tr[^>]*>(.*?)</tr>", sub_html, flags=re.S)
        for str_row in sub_trs:
            m_code = re.search(r'/item/main\.naver\?code=(\d{6})"[^>]*>([^<]+)</a>', str_row)
            if not m_code:
                continue
            code, s_name = m_code.group(1), re.sub(r"&#183;|&middot;", "·", m_code.group(2)).strip()
            nums = re.findall(r'<td class="number[^"]*"[^>]*>(.*?)</td>', str_row, flags=re.S)
            clean_nums = [re.sub(r"<[^>]+>", "", n).strip() for n in nums]
            if len(clean_nums) >= 3:
                cur = int(parse_num(clean_nums[0])) if len(clean_nums) > 0 else 0
                diff = int(parse_num(clean_nums[1])) if len(clean_nums) > 1 else 0
                chg = float(parse_num(clean_nums[2])) if len(clean_nums) > 2 else 0.0
                if chg < 0 and diff > 0:
                    diff = -diff
                bid = int(parse_num(clean_nums[3])) if len(clean_nums) > 3 else 0
                ask = int(parse_num(clean_nums[4])) if len(clean_nums) > 4 else 0
                vol = int(parse_num(clean_nums[5])) if len(clean_nums) > 5 else 0
                amt = int(parse_num(clean_nums[6])) if len(clean_nums) > 6 else 0
                prev_vol = int(parse_num(clean_nums[7])) if len(clean_nums) > 7 else 0
                stocks.append([s_name, cur, diff, chg, bid, ask, vol, amt, prev_vol, code])
        time.sleep(0.12)
        if stocks:
            themes[t_name] = {"chg": t_chg, "stocks": stocks}

    dbg(f"[THEME-DBG] 최종 themes 개수 -> {len(themes)}개")
    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "themes": themes}


if __name__ == "__main__":
    dbg("=== 시장 데이터 수집 시작 ===")
    with open("data/indices.json", "w", encoding="utf-8") as f:
        json.dump(build_indices(), f, ensure_ascii=False, indent=2)
    with open("data/news.json", "w", encoding="utf-8") as f:
        json
