import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

os.makedirs("data", exist_ok=True)


def http_get(url, headers=None, timeout=10, encoding="utf-8"):
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    try:
        return raw.decode(encoding)
    except Exception:
        return raw.decode("euc-kr", errors="replace")


def fetch_kiwoom_token():
    appkey = os.environ.get("KIWOOM_APPKEY", "").strip()
    secret = os.environ.get("KIWOOM_SECRETKEY", "").strip()
    if not appkey or not secret:
        return None
    try:
        payload = json.dumps({
            "grant_type": "client_credentials",
            "appkey": appkey,
            "secretkey": secret,
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://api.kiwoom.com/oauth2/token",
            data=payload,
            headers={
                "Content-Type": "application/json;charset=UTF-8",
                "User-Agent": UA,
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("token") or data.get("access_token")
    except Exception as e:
        print(f"[WARN] Kiwoom token skipped (fallback to public feed): {e}")
        return None


def build_indices():
    targets = [
        ("KOSPI", "https://polling.finance.naver.com/api/realtime?query=SERVICE_INDEX:KOSPI"),
        ("KOSDAQ", "https://polling.finance.naver.com/api/realtime?query=SERVICE_INDEX:KOSDAQ"),
        ("코스피200 선물", "https://polling.finance.naver.com/api/realtime?query=SERVICE_INDEX:KPI200"),
    ]
    out = []
    for label, url in targets:
        try:
            txt = http_get(url, encoding="euc-kr")
            js = json.loads(txt)
            d = js["result"]["areas"][0]["datas"][0]
            nv = float(d.get("nv", 0)) / 100.0
            cv = float(d.get("cv", 0)) / 100.0
            cr = float(d.get("cr", 0))
            rf = str(d.get("rf", "3"))
            is_dn = rf in ("4", "5") or cr < 0
            arrow = "▼" if is_dn else ("▲" if cr > 0 else "-")
            sign = "" if cr <= 0 else "+"
            out.append({
                "name": label,
                "val": f"{nv:,.2f}",
                "diff": f"{arrow} {abs(cv):,.2f} {sign}{cr:.2f}%",
                "dir": "dn" if is_dn else ("up" if cr > 0 else "flat"),
            })
        except Exception as e:
            print(f"[WARN] Index {label} skip: {e}")

    fx_targets = [
        ("원/달러 환율", "FX_USDKRW"),
        ("DOW JONES", "DJI@DJI"),
        ("NASDAQ", "NAS@IXIC"),
        ("S&P 500", "SPI@SPX"),
        ("필라델피아 반도체", "NAS@SOX"),
        ("WTI 국제유가", "CMDT_CL"),
    ]
    for label, sym in fx_targets:
        try:
            url = f"https://api.stock.naver.com/marketindex/exchange/{sym}" if sym.startswith("FX_") else (
                f"https://api.stock.naver.com/marketindex/commodities/{sym}" if sym.startswith("CMDT_") else
                f"https://api.stock.naver.com/index/{sym}/basic"
            )
            js = json.loads(http_get(url))
            val = js.get("closePrice") or js.get("calcPrice") or js.get("reutersCode")
            chg = str(js.get("compareToPreviousClosePrice", "0")).replace(",", "")
            pct = str(js.get("fluctuationsRatio", "0")).replace(",", "")
            code = str(js.get("compareToPreviousPrice", {}).get("code", "3"))
            is_dn = code in ("4", "5") or float(pct or 0) < 0
            arrow = "▼" if is_dn else ("▲" if float(pct or 0) > 0 else "-")
            sign = "+" if float(pct or 0) > 0 else ""
            if val:
                out.append({
                    "name": label,
                    "val": str(val),
                    "diff": f"{arrow} {abs(float(chg or 0)):,.2f} {sign}{float(pct or 0):.2f}%",
                    "dir": "dn" if is_dn else ("up" if float(pct or 0) > 0 else "flat"),
                })
        except Exception as e:
            print(f"[WARN] Global {label} skip: {e}")

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "indices": out}


def build_news():
    items = []
    try:
        html = http_get(
            "https://finance.naver.com/news/news_list.naver?mode=LSS2D&section_id=101&section_id2=258",
            encoding="euc-kr",
        )
        pairs = re.findall(
            r'<dd class="articleSubject">\s*<a href="([^"]+)"[^>]*title="([^"]+)"',
            html,
        )
        if not pairs:
            pairs = re.findall(
                r'<dt class="articleSubject">\s*<a href="([^"]+)"[^>]*title="([^"]+)"',
                html,
            )
        for idx, (href, title) in enumerate(pairs[:24], start=1):
            clean_title = re.sub(r"\s+", " ", title).strip()
            full_url = href if href.startswith("http") else f"https://finance.naver.com{href}"
            items.append({
                "id": idx,
                "category": "속보",
                "theme": "실시간 시황",
                "stock": "시장 속보",
                "picks": [],
                "time": datetime.now(KST).strftime("%H:%M"),
                "url": full_url,
                "title": clean_title,
                "summary": clean_title,
                "detail": f"{clean_title}\n\n출처: 네이버 금융 실시간 속보",
            })
    except Exception as e:
        print(f"[WARN] News fetch skip: {e}")

    return {"updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "items": items}


def parse_num(s):
    s = re.sub(r"[^\d.-]", "", s or "")
    if not s or s in ("-", "."):
        return 0
    return float(s) if "." in s else int(s)


def build_themes():
    _ = fetch_kiwoom_token()
    themes = {}
    try:
        html = http_get("https://finance.naver.com/sise/theme.naver", encoding="euc-kr")
        rows = re.findall(
            r'<td class="col_type1"><a href="(/sise/sise_group_detail\.naver\?type=theme&no=\d+)">([^<]+)</a></td>\s*'
            r'<td class="number col_type2[^"]*">\s*([+-]?\d+\.\d+)%',
            html,
        )
        for href, t_name, t_chg_str in rows[:28]:
            t_name = t_name.strip()
            t_chg = float(t_chg_str)
            stocks = []
            try:
                sub_html = http_get(f"https://finance.naver.com{href}", encoding="euc-kr")
                trs = re.findall(r"<tr[^>]*>(.*?)</tr>", sub_html, flags=re.S)
                for tr in trs:
                    m_code = re.search(r'/item/main\.naver\?code=(\d{6})"[^>]*>([^<]+)</a>', tr)
                    if not m_code:
                        continue
                    code, s_name = m_code.group(1), m_code.group(2).strip()
                    nums = re.findall(r'<td class="number[^"]*">(.*?)</td>', tr, flags=re.S)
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
                time.sleep(0.15)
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
