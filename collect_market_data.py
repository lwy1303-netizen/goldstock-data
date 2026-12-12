import json
import os
import re
import time
import urllib.request
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

os.makedirs("data", exist_ok=True)


def http_get(url, headers=None, timeout=10, encoding="utf-8"):
    hdrs = {
        "User-Agent": UA,
        "Referer": "https://finance.naver.com/",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    try:
        return raw.decode(encoding)
    except Exception:
        return raw.decode("euc-kr", errors="replace")


def http_post_json(url, payload, headers=None, timeout=10):
    hdrs = {
        "Content-Type": "application/json;charset=UTF-8",
        "User-Agent": UA,
    }
    if headers:
        hdrs.update(headers)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw)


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
    try:
        url = f"https://finance.naver.com/sise/sise_index_day.naver?code={'KOSPI' if sosok == '01' else 'KOSDAQ'}&page=1"
        html = http_get(url, encoding="euc-kr")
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
    except Exception as e:
        print(f"[WARN] Supply {title} skip: {e}")
    return None


def fetch_world_index_from_html(label, code):
    try:
        html = http_get(f"https://finance.naver.com/world/sise.naver?symbol={code}", encoding="euc-kr")
        m_val = re.search(r'<strong class="trade_pt">([^<]+)</strong>', html)
        m_chg = re.search(r'<span class="num_s">([^<]+)</span>', html)
        m_pct = re.search(r'<span class="num_p">([^<]+)</span>', html)
        if m_val:
            val = parse_num(m_val.group(1))
            chg = parse_num(m_chg.group(1)) if m_chg else 0
            pct = parse_num(m_pct.group(1)) if m_pct else 0.0
            if val > 0:
                return fmt_card(label, val, chg, pct)
    except Exception as e:
        print(f"[WARN] World HTML {label} ({code}) skip: {e}")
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
        try:
            js = json.loads(http_get(url, encoding="euc-kr"))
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
            print(f"[WARN] Dom {label} skip: {e}")

    for sosok, label in [("01", "코스피 투자자 수급 (억)"), ("02", "코스닥 투자자 수급 (억)")]:
        sup = fetch_investor_supply(sosok, label)
        if sup:
            by_name[label] = sup

    try:
        m_html = http_get("https://finance.naver.com/marketindex/", encoding="euc-kr")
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
    except Exception as e:
        print(f"[WARN] Marketindex HTML skip: {e}")

    world_targets = [
        ("나스닥 100 선물", "NQcv1"),
        ("DOW JONES", "DJI@DJI"),
        ("NASDAQ", "NAS@IXIC"),
        ("S&P 500", "SPI@SPX"),
        ("필라델피아 반도체", "NAS@SOX"),
    ]
    for label, sym in world_targets:
        card = None
        for api_url in [
            f"https://api.stock.naver.com/index/{sym}/basic",
            f"https://api.stock.naver.com/futures/{sym}/basic",
        ]:
            try:
                js = json.loads(
                    http_get(
                        api_url,
                        headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/"},
                    )
                )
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
            except Exception:
                continue
        if not card:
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
            out.append(prev_map[name])

    for name, item in by_name.items():
        if name not in ordered_names:
            out.append(item)

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "indices": out}


def build_news():
    items = []
    endpoints = [
        "https://stock.naver.com/api/domestic/news/list?category=FLASHNEWS&page=1&pageSize=24",
        "https://m.stock.naver.com/api/news/list?category=FLASHNEWS&page=1&pageSize=24",
    ]
    for api_url in endpoints:
        try:
            js = json.loads(
                http_get(
                    api_url,
                    headers={"Origin": "https://stock.naver.com", "Referer": "https://stock.naver.com/news/flashnews"},
                )
            )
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
            if items:
                break
        except Exception as e:
            print(f"[WARN] News endpoint skip ({api_url}): {e}")

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "items": items}


def fetch_kiwoom_token():
    appkey = os.environ.get("KIWOOM_APPKEY", "").strip()
    secret = os.environ.get("KIWOOM_SECRETKEY", "").strip()
    if not appkey or not secret:
        print("[INFO] Kiwoom keys not set in env.")
        return None

    for token_url in [
        "https://api.kiwoom.com/oauth2/token",
        "https://mockapi.kiwoom.com/oauth2/token",
    ]:
        try:
            res = http_post_json(
                token_url,
                {
                    "grant_type": "client_credentials",
                    "appkey": appkey,
                    "secretkey": secret,
                },
            )
            token = res.get("token") or res.get("access_token")
            if token:
                print(f"[INFO] Kiwoom token acquired via {token_url}")
                return token
        except Exception as e:
            print(f"[WARN] Kiwoom token failed ({token_url}): {e}")
    return None


def fetch_kiwoom_themes_and_stocks(token):
    if not token:
        return {}
    try:
        headers = {
            "authorization": f"Bearer {token}",
            "api-id": "ka90001",
            "cont-yn": "N",
            "next-key": "",
        }
        body = {
            "qry_tp": "0",
            "stk_cd": "",
            "date_tp": "1",
            "thema_nm": "",
            "flu_pl_amt_tp": "1",
        }
        res = http_post_json("https://api.kiwoom.com/api/dostk/thme", body, headers=headers)
        rows = res.get("thema_grp") or res.get("output") or res.get("list") or []
        if not isinstance(rows, list) or not rows:
            print("[INFO] Kiwoom theme list empty/unmatched; falling back to Naver.")
            return {}

        themes = {}
        for r in rows[:28]:
            t_name = str(r.get("thema_nm") or r.get("name") or "").strip()
            if not t_name:
                continue
            t_chg = float(parse_num(r.get("flu_rt") or r.get("chg") or 0))
            thema_cd = str(r.get("thema_grp_cd") or r.get("code") or "").strip()
            stocks = []
            if thema_cd:
                try:
                    d_headers = {
                        "authorization": f"Bearer {token}",
                        "api-id": "ka90002",
                        "cont-yn": "N",
                        "next-key": "",
                    }
                    d_res = http_post_json(
                        "https://api.kiwoom.com/api/dostk/thme",
                        {"thema_grp_cd": thema_cd},
                        headers=d_headers,
                    )
                    s_rows = d_res.get("thema_comp_stk") or d_res.get("output") or d_res.get("list") or []
                    for sr in s_rows:
                        code = re.sub(r"[^0-9]", "", str(sr.get("stk_cd") or sr.get("code") or ""))[:6]
                        s_name = str(sr.get("stk_nm") or sr.get("name") or "").strip()
                        if len(code) != 6 or not s_name:
                            continue
                        cur = int(parse_num(sr.get("cur_prc") or sr.get("close") or 0))
                        diff = int(parse_num(sr.get("pred_pre") or sr.get("diff") or 0))
                        chg = float(parse_num(sr.get("flu_rt") or sr.get("chg") or 0))
                        bid = int(parse_num(sr.get("buy_fpr_bid") or sr.get("bid") or 0))
                        ask = int(parse_num(sr.get("sel_fpr_bid") or sr.get("ask") or 0))
                        vol = int(parse_num(sr.get("trde_qty") or sr.get("vol") or 0))
                        amt = int(parse_num(sr.get("trde_amt") or sr.get("amt") or 0))
                        prev_vol = int(parse_num(sr.get("prev_trde_qty") or sr.get("prev_vol") or 0))
                        if chg < 0 and diff > 0:
                            diff = -diff
                        stocks.append([s_name, cur, diff, chg, bid, ask, vol, amt, prev_vol, code])
                except Exception as e:
                    print(f"[WARN] Kiwoom theme stocks skip ({t_name}): {e}")
            themes[t_name] = {"chg": t_chg, "stocks": stocks}

        if themes:
            print(f"[INFO] Kiwoom themes loaded: {len(themes)}")
            return themes
    except Exception as e:
        print(f"[WARN] Kiwoom theme fetch skip (fallback to Naver): {e}")
    return {}


def build_themes():
    token = fetch_kiwoom_token()
    themes = fetch_kiwoom_themes_and_stocks(token)
    if themes:
        return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "themes": themes}

    try:
        html = http_get("https://finance.naver.com/sise/theme.naver", encoding="euc-kr")
        trs = re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S)
        theme_links = []
        for tr in trs:
            m_link = re.search(r'href="(/sise/sise_group_detail\.naver\?type=theme&no=\d+)"[^>]*>([^<]+)</a>', tr)
            m_pct = re.search(r'<td class="number col_type2[^"]*"[^>]*>(.*?)</td>', tr, flags=re.S)
            if m_link and m_pct:
                href = m_link.group(1)
                t_name = m_link.group(2).strip()
                t_chg = float(parse_num(re.sub(r"<[^>]+>", "", m_pct.group(1))))
                theme_links.append((href, t_name, t_chg))

        for href, t_name, t_chg in theme_links[:28]:
            stocks = []
            try:
                sub_html = http_get(f"https://finance.naver.com{href}", encoding="euc-kr")
                sub_trs = re.findall(r"<tr[^>]*>(.*?)</tr>", sub_html, flags=re.S)
                for str_row in sub_trs:
                    m_code = re.search(r'/item/main\.naver\?code=(\d{6})"[^>]*>([^<]+)</a>', str_row)
                    if not m_code:
                        continue
                    code, s_name = m_code.group(1), m_code.group(2).strip()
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
            except Exception as e:
                print(f"[WARN] Theme detail {t_name} skip: {e}")

            if stocks:
                themes[t_name] = {"chg": t_chg, "stocks": stocks}
    except Exception as e:
        print(f"[WARN] Theme list skip: {e}")

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "themes": themes}


if __name__ == "__main__":
    with open("data/indices.json", "w", encoding="utf-8") as f:
        json.dump(build_indices(), f, ensure_ascii=False, indent=2)
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(build_news(), f, ensure_ascii=False, indent=2)
    with open("data/themes.json", "w", encoding="utf-8") as f:
        json.dump(build_themes(), f, ensure_ascii=False, indent=2)
    print("Done generating data/*.json")
