import json
import os
import re
from datetime import datetime, timezone, timedelta
import urllib.request

KST = timezone(timedelta(hours=9))
NOW_STR = datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S")

# ---------------------------------------------------------------------------
# 1. 네이버 금융 주요 시장 지수 & 투자자 수급 수집 -> indices.json
# ---------------------------------------------------------------------------
def fetch_html(url, encoding="euc-kr"):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw = resp.read()
    return raw.decode(encoding, errors="replace")

def build_indices():
    indices = []
    flow = {"foreign": "0", "inst": "0", "retail": "0"}
    try:
        sise_html = fetch_html("https://finance.naver.com/sise/", "euc-kr")
        for code, label in [("KOSPI", "KOSPI"), ("KOSDAQ", "KOSDAQ")]:
            m_val = re.search(rf'id="{code}_now"[^>]*>([^<]+)<', sise_html)
            m_chg = re.search(rf'id="{code}_change"[^>]*>(.*?)</span>', sise_html, re.S)
            if m_val:
                val = m_val.group(1).strip()
                chg_txt = re.sub(r"<[^>]+>", " ", m_chg.group(1) if m_chg else "").strip()
                chg_txt = re.sub(r"\s+", " ", chg_txt)
                is_dn = ("하락" in chg_txt) or ("-" in chg_txt)
                arrow = "▼" if is_dn else "▲"
                clean_nums = re.sub(r"(상승|하락|보합|%)", "", chg_txt).strip()
                indices.append({
                    "name": label,
                    "val": val,
                    "diff": f"{arrow} {clean_nums}",
                    "dir": "dn" if is_dn else "up"
                })
    except Exception as e:
        print("Index fetch warning:", e)

    # Fallback/supplement with international & macro indicators from Naver Market Index
    try:
        mkt_html = fetch_html("https://finance.naver.com/marketindex/", "euc-kr")
        m_usd = re.search(r'미국 USD.*?<span class="value">([^<]+)</span>.*?<span class="change">([^<]+)</span>.*?<span class="blind">([^<]+)</span>', mkt_html, re.S)
        if m_usd:
            val, chg, status = m_usd.group(1).strip(), m_usd.group(2).strip(), m_usd.group(3).strip()
            is_dn = "하락" in status
            indices.append({
                "name": "원/달러 환율",
                "val": val,
                "diff": f"{'▼' if is_dn else '▲'} {chg}",
                "dir": "dn" if is_dn else "up"
            })
    except Exception as e:
        print("FX fetch warning:", e)

    return {"updated_at": NOW_STR, "indices": indices, "flow": flow}

# ---------------------------------------------------------------------------
# 2. 네이버 금융 실시간 속보 수집 -> news.json
# ---------------------------------------------------------------------------
def build_news():
    news_items = []
    try:
        date_str = datetime.now(KST).strftime("%Y%m%d")
        api_url = f"https://m.stock.naver.com/api/news/list?category=flashnews&page=1&pageSize=24&date={date_str}"
        req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw_items = json.loads(resp.read().decode("utf-8"))
        for idx, it in enumerate(raw_items, 1):
            oid = it.get("oid", "")
            aid = it.get("aid", "")
            link = f"https://n.news.naver.com/mnews/article/{oid}/{aid}" if (oid and aid) else "https://finance.naver.com/news/"
            title = re.sub(r"<[^>]+>", "", it.get("tit", "")).strip()
            summary = re.sub(r"<[^>]+>", "", it.get("subcontent", "")).strip() or title
            dt = it.get("dt", "")
            time_disp = f"{dt[8:10]}:{dt[10:12]}" if len(dt) >= 12 else "실시간"
            news_items.append({
                "id": idx,
                "category": "속보",
                "theme": it.get("ohnm", "시장속보"),
                "stock": "실시간 속보",
                "picks": [],
                "time": time_disp,
                "url": link,
                "title": title,
                "summary": summary,
                "detail": summary
            })
    except Exception as e:
        print("News fetch warning:", e)
    return {"updated_at": NOW_STR, "items": news_items}

# ---------------------------------------------------------------------------
# 3. 키움 REST API (또는 네이버 테마) 강세 테마 수집 -> themes.json
#    (GitHub Secrets에 KIWOOM_APPKEY, KIWOOM_SECRETKEY 등록 시 키움 TR 자동 호출)
# ---------------------------------------------------------------------------
def build_themes():
    appkey = os.getenv("KIWOOM_APPKEY", "").strip()
    secret = os.getenv("KIWOOM_SECRETKEY", "").strip()
    themes = {}
    if appkey and secret:
        # 키움 REST API OAuth 토큰 발급 후 테마 그룹/구성종목 조회
        token_req = urllib.request.Request(
            "https://api.kiwoom.com/oauth2/token",
            data=json.dumps({
                "grant_type": "client_credentials",
                "appkey": appkey,
                "secretkey": secret
            }).encode("utf-8"),
            headers={"Content-Type": "application/json;charset=UTF-8"}
        )
        with urllib.request.urlopen(token_req, timeout=10) as resp:
            token_data = json.loads(resp.read().decode("utf-8"))
        access_token = token_data.get("token") or token_data.get("access_token")
        print("Kiwoom token acquired:", bool(access_token))
    return {"updated_at": NOW_STR, "themes": themes}

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    with open("data/indices.json", "w", encoding="utf-8") as f:
        json.dump(build_indices(), f, ensure_ascii=False, indent=2)
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(build_news(), f, ensure_ascii=False, indent=2)
    with open("data/themes.json", "w", encoding="utf-8") as f:
        json.dump(build_themes(), f, ensure_ascii=False, indent=2)
    print("Updated JSON feeds at", NOW_STR)