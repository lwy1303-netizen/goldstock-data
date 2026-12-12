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


def fetch_investor_supply(sosok="01", title="코스피 투자자 수급 (억)"):
    # sosok: 01=코스피, 02=코스닥
    try:
        html = http_get(f"https://finance.naver.com/sise/sise_index.naver?code={'KOSPI' if sosok == '01' else 'KOSDAQ'}", encoding="euc-kr")
        m_frg = re.search(r"외국인.*?([+-]?[\d,]+)\s*억", html, flags=re.S)
        m_org = re.search(r"기관.*?([+-]?[\d,]+)\s*억", html, flags=re.S)
        m_ind = re.search(r"개인.*?([+-]?[\d,]+)\s*억", html, flags=re.S)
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


def build_indices():
    out = []

    # 1. 국내 지수 & 선물 (polling API)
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
            out.append(fmt_card(label, nv, cv, cr))
        except Exception as e:
            print(f"[WARN] Dom {label} skip: {e}")

    # 2. 코스피 / 코스닥 투자자 수급
    for sosok, label in [("01", "코스피 투자자 수급 (억)"), ("02", "코스닥 투자자 수급 (억)")]:
        sup = fetch_investor_supply(sosok, label)
        if sup:
            out.append(sup)

    # 3. 원/달러 환율 & WTI 유가 (marketindex HTML 파싱으로 안정화)
    try:
        m_html = http_get("https://finance.naver.com/marketindex/", encoding="euc-kr")
        # USD/KRW
        m_usd = re.search(r'class="head usd".*?class="value">([\d,.]+)</span>.*?class="change">\s*([\d,.]+)</span>.*?class="blind">(상승|하락|보합)', m_html, flags=re.S)
        if m_usd:
            v = parse_num(m_usd.group(1))
            c = parse_num(m_usd.group(2))
            if m_usd.group(3) == "하락":
                c = -abs(c)
            pct = (c / (v - c) * 100.0) if (v - c) else 0.0
            out.append(fmt_card("원/달러 환율", v, c, pct))
        # WTI
        m_wti = re.search(r'class="head oil".*?class="value">([\d,.]+)</span>.*?class="change">\s*([\d,.]+)</span>.*?class="blind">(상승|하락|보합)', m_html, flags=re.S)
        if m_wti:
            v = parse_num(m_wti.group(1))
            c = parse_num(m_wti.group(2))
            if m_wti.group(3) == "하락":
                c = -abs(c)
            pct = (c / (v - c) * 100.0) if (v - c) else 0.0
            out.append(fmt_card("WTI 국제유가", v, c, pct))
    except Exception as e:
        print(f"[WARN] Marketindex HTML skip: {e}")

    # 4. 해외 주요 지수 (네이버 월드 HTML / 모바일 API 폴백)
    world_targets = [
        ("나스닥 100 선물", "NQcv1"),
        ("DOW JONES", "DJI@DJI"),
        ("NASDAQ", "NAS@IXIC"),
        ("S&P 500", "SPI@SPX"),
        ("필라델피아 반도체", "NAS@SOX"),
    ]
    for label, sym in world_targets:
        added = False
        for api_url in [
            f"https://api.stock.naver.com/index/{sym}/basic",
            f"https://api.stock.naver.com/futures/{sym}/basic",
        ]:
            try:
                js = json.loads(http_get(api_url, headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/"}))
                val = parse_num(js.get("closePrice") or js.get("nowVal") or js.get("calcPrice"))
                chg = parse_num(js.get("compareToPreviousClosePrice") or js.get("changeVal"))
                pct = parse_num(js.get("fluctuationsRatio") or js.get("changeRate"))
                code = str((js.get("compareToPreviousPrice") or {}).get("code", ""))
                if code in ("4", "5"):
                    chg = -abs(chg)
                    pct = -abs(pct)
                if val > 0:
                    out.append(fmt_card(label, val, chg, pct))
                    added = True
                    break
            except Exception:
                continue
        if not added:
            print(f"[WARN] World {label} ({sym}) unavailable")

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "indices": out}


def build_news():
    items = []
    # 1순위: 네이버 증권 모바일 속보 JSON API (주말/장외에도 항상 최신 목록 반환)
    try:
        api_url = "https://m.stock.naver.com/api/news/list?category=FLASHNEWS&page=1&pageSize=24"
        js = json.loads(http_get(api_url, headers={"Origin": "https://m.stock.naver.com", "Referer": "https://m.stock.naver.com/"}))
        news_list = js if isinstance(js, list) else (js.get("items") or js.get("newsList") or [])
        for idx, row in enumerate(news_list[:24], start=1):
            title = re.sub(r"<[^>]+>", "", str(row.get("tit") or row.get("title") or "")).strip()
            if not title:
                continue
            sub = re.sub(r"<[^>]+>", "", str(row.get("subcontent") or row.get("summary") or title)).strip()
            oid = str(row.get("oid") or row.get("officeId") or "")
            aid = str(row.get("aid") or row.get("articleId") or "")
            url = f"https://n.news.naver.com/mnews/article/{oid}/{aid}" if (oid and aid) else "https://finance.naver.com/news/news_list.naver?mode=LSS2D&section_id=101&section_id2=258"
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
    except Exception as e:
        print(f"[WARN] Mobile news API skip: {e}")

    # 2순위 폴백: PC 네이버 금융 속보 HTML
    if not items:
        try:
            html = http_get("https://finance.naver.com/news/news_list.naver?mode=LSS2D&section_id=101&section_id2=258", encoding="euc-kr")
            pairs = re.findall(r'class="articleSubject"[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, flags=re.S)
            for idx, (href, raw_t) in enumerate(pairs[:24], start=1):
                title = re.sub(r"<[^>]+>", "", raw_t).strip()
                if not title:
                    continue
                full_url = href if href.startswith("http") else f"https://finance.naver.com{href}"
                items.append({
                    "id": idx,
                    "category": "속보",
                    "theme": "실시간 시황",
                    "stock": "시장 속보",
                    "picks": [],
                    "time": datetime.now(KST).strftime("%H:%M"),
                    "url": full_url,
                    "title": title,
                    "summary": title,
                    "detail": title,
                })
        except Exception as e:
            print(f"[WARN] PC news HTML skip: {e}")

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "items": items}


def build_themes():
    themes = {}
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
                    if len(clean_nums) >= 8:
                        cur = int(parse_num(clean_nums[0]))
                        diff = int(parse_num(clean_nums[1]))
                        chg = float(parse_num(clean_nums[2]))
                        if chg < 0 and diff > 0:
                            diff = -diff
                        bid = int(parse_num(clean_nums[3]))
                        ask = int(parse_num(clean_nums[4]))
                        vol = int(parse_num(clean_nums[5]))
                        amt = int(parse_num(clean_nums[6]))
                        prev_vol = int(parse_num(clean_nums[7]))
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
