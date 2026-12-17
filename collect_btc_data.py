<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE html>
<html b:version='2' class='v2' expr:dir='data:blog.languageDirection' xmlns='http://www.w3.org/1999/xhtml' xmlns:b='http://www.google.com/2005/gml/b' xmlns:data='http://www.google.com/2005/gml/data' xmlns:expr='http://www.google.com/2005/gml/expr'>
<head>
  <meta charset='utf-8'/>
  <meta content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no' name='viewport'/>
  <title>BTCUSDT 선물 롱·숏 실시간 대시보드</title>
  <b:skin><![CDATA[
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    body {
      background: #0b0e14;
      color: #e6edf3;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans KR", sans-serif;
      font-size: 14px;
      line-height: 1.5;
      padding-bottom: 40px;
    }
    .wrap { max-width: 720px; margin: 0 auto; padding: 12px; }
    .hdr {
      display: flex; align-items: center; justify-content: space-between;
      background: #141923; border: 1px solid #242c3c; border-radius: 14px;
      padding: 12px 14px; margin-bottom: 12px;
    }
    .hdr-left { display: flex; align-items: center; gap: 10px; }
    .btc-ico {
      width: 34px; height: 34px; border-radius: 10px;
      background: linear-gradient(135deg, #f7931a, #ffae33);
      color: #0b0e14; font-weight: 900; font-size: 18px;
      display: flex; align-items: center; justify-content: center;
    }
    .hdr-title { font-size: 15px; font-weight: 800; color: #fff; }
    .hdr-sub { font-size: 11px; color: #8b949e; }
    .btn-refresh {
      background: #1f2937; color: #e6edf3; border: 1px solid #374151;
      border-radius: 9px; padding: 7px 12px; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .btn-refresh:active { transform: scale(0.97); }
    .tabs {
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px;
      background: #141923; padding: 5px; border-radius: 12px;
      border: 1px solid #242c3c; margin-bottom: 12px;
    }
    .tab-btn {
      background: transparent; color: #9ca3af; border: none; border-radius: 8px;
      padding: 9px 4px; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .tab-btn.active { background: #f7931a; color: #0b0e14; }
    .card {
      background: #141923; border: 1px solid #242c3c; border-radius: 14px;
      padding: 14px; margin-bottom: 12px;
    }
    .card-hdr {
      display: flex; align-items: center; justify-content: space-between;
      margin-bottom: 10px;
    }
    .card-title { font-size: 13px; font-weight: 800; color: #fff; }
    .badge {
      font-size: 11px; font-weight: 800; padding: 3px 8px; border-radius: 99px;
      border: 1px solid #334155; color: #cbd5e1; background: #1e293b;
    }
    .badge-live {
      display: inline-flex; align-items: center; gap: 5px;
      background: rgba(16, 185, 129, 0.14); color: #34d399;
      border: 1px solid rgba(16, 185, 129, 0.35);
      font-size: 10px; font-weight: 800; padding: 2px 7px; border-radius: 99px;
    }
    .live-dot {
      width: 6px; height: 6px; border-radius: 50%; background: #34d399;
      animation: pulse 1.4s infinite;
    }
    @keyframes pulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.3; }
    }
    .price-row { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin-top: 4px; }
    .price-main { font-size: 30px; font-weight: 900; color: #fff; letter-spacing: -0.5px; transition: color 0.2s; }
    .price-up { color: #34d399 !important; }
    .price-dn { color: #f87171 !important; }
    .chg-pill {
      font-size: 12px; font-weight: 800; padding: 4px 8px; border-radius: 8px;
      background: rgba(16,185,129,0.15); color: #34d399;
    }
    .chg-pill.neg { background: rgba(248,113,113,0.15); color: #f87171; }
    .sub-line { font-size: 11px; color: #8b949e; margin-top: 4px; }
    .sig-box {
      margin-top: 12px; background: #0f141d; border: 1px solid #242c3c;
      border-radius: 11px; padding: 11px;
    }
    .sig-label { font-size: 13px; font-weight: 800; margin-bottom: 8px; }
    .score-bar {
      display: flex; height: 8px; border-radius: 99px; overflow: hidden;
      background: #1f2937; margin-bottom: 6px;
    }
    .bar-long { background: #10b981; transition: width 0.3s; }
    .bar-short { background: #ef4444; transition: width 0.3s; }
    .score-txt { display: flex; justify-content: space-between; font-size: 11px; font-weight: 700; color: #cbd5e1; }
    .tp-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px; }
    .tp-item {
      background: #0f141d; border: 1px solid #242c3c; border-radius: 10px;
      padding: 9px 6px; text-align: center;
    }
    .tp-item.sl { border-color: rgba(239,68,68,0.45); }
    .tp-item.tp { border-color: rgba(16,185,129,0.35); }
    .tp-lbl { font-size: 10px; color: #94a3b8; margin-bottom: 2px; }
    .tp-val { font-size: 13px; font-weight: 800; color: #34d399; }
    .tp-item.sl .tp-val { color: #f87171; }
    .reason-list { list-style: none; display: flex; flex-direction: column; gap: 5px; }
    .reason-list li {
      font-size: 12px; color: #cbd5e1; padding-left: 12px; position: relative;
    }
    .reason-list li::before {
      content: "•"; color: #f7931a; position: absolute; left: 0; font-weight: 900;
    }
    .metric-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }
    .metric-box {
      background: #0f141d; border: 1px solid #242c3c; border-radius: 10px; padding: 10px;
    }
    .metric-lbl { font-size: 10px; color: #94a3b8; margin-bottom: 3px; }
    .metric-val { font-size: 13px; font-weight: 800; color: #f1f5f9; }
    canvas#btcChart { width: 100%; height: 190px; display: block; border-radius: 8px; background: #0f141d; }
    .log-item {
      background: #0f141d; border: 1px solid #242c3c; border-radius: 9px;
      padding: 9px 10px; margin-bottom: 7px; font-size: 11px; color: #cbd5e1;
    }
    .log-item.win { border-left: 3px solid #10b981; }
    .log-item.loss { border-left: 3px solid #ef4444; }
    textarea.ai-box {
      width: 100%; height: 220px; background: #0f141d; color: #e2e8f0;
      border: 1px solid #242c3c; border-radius: 10px; padding: 10px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px;
      resize: vertical;
    }
    .btn-copy {
      width: 100%; margin-top: 10px; background: #f7931a; color: #0b0e14;
      border: none; border-radius: 10px; padding: 11px; font-size: 13px; font-weight: 800; cursor: pointer;
    }
    .hidden { display: none !important; }
  ]]></b:skin>
</head>
<body>
  <b:section id='main' showaddelement='no'/>
  <div class='wrap'>
    <div class='hdr'>
      <div class='hdr-left'>
        <div class='btc-ico'>₿</div>
        <div>
          <div class='hdr-title'>BTCUSDT 선물 롱·숏</div>
          <div class='hdr-sub' id='hdrUpdated'>좌표 업데이트: 불러오는 중...</div>
        </div>
      </div>
      <button class='btn-refresh' onclick='loadAll()'>갱신</button>
    </div>

    <div class='tabs'>
      <button class='tab-btn active' data-tab='sig' onclick='switchTab("sig")'>롱·숏판정</button>
      <button class='tab-btn' data-tab='deriv' onclick='switchTab("deriv")'>파생·지표</button>
      <button class='tab-btn' data-tab='log' onclick='switchTab("log")'>적중·실패</button>
      <button class='tab-btn' data-tab='ai' onclick='switchTab("ai")'>AI복기</button>
    </div>

    <!-- 탭 1: 롱·숏 판정 -->
    <div id='tab-sig'>
      <div class='card'>
        <div class='card-hdr'>
          <div style='display:flex;align-items:center;gap:6px;'>
            <span class='card-title'>BTCUSDT 무기한 선물</span>
            <span class='badge-live' id='liveBadge'><span class='live-dot'/>LIVE</span>
          </div>
          <span class='badge' id='dirBadge'>WAIT</span>
        </div>
        <div class='price-row'>
          <div class='price-main' id='livePrice'>-</div>
          <div class='chg-pill' id='chg24h'>0.00%</div>
        </div>
        <div class='sub-line' id='hl24h'>24H 고가 - / 저가 -</div>
        <div class='sub-line' id='liveMeta'>실시간 시세 대기중 (OKX 3초 갱신)</div>

        <div class='sig-box'>
          <div class='sig-label' id='sigLabel'>판정 불러오는 중...</div>
          <div class='score-bar'>
            <div class='bar-long' id='barLong' style='width:50%'/>
            <div class='bar-short' id='barShort' style='width:50%'/>
          </div>
          <div class='score-txt'>
            <span id='txtLong'>LONG -점</span>
            <span id='txtShort'>SHORT -점</span>
          </div>
        </div>

        <div class='tp-grid'>
          <div class='tp-item tp'>
            <div class='tp-lbl'>1차 목표(TP1)</div>
            <div class='tp-val' id='tp1Val'>-</div>
          </div>
          <div class='tp-item tp'>
            <div class='tp-lbl'>2차 목표(TP2)</div>
            <div class='tp-val' id='tp2Val'>-</div>
          </div>
          <div class='tp-item sl'>
            <div class='tp-lbl'>무효화(SL)</div>
            <div class='tp-val' id='slVal'>-</div>
          </div>
        </div>
      </div>

      <div class='card'>
        <div class='card-hdr'>
          <div class='card-title'>판정 근거 요약</div>
          <span class='badge' id='atrBadge'>1H ATR -</span>
        </div>
        <ul class='reason-list' id='reasonList'>
          <li>데이터를 불러오는 중입니다.</li>
        </ul>
      </div>

      <div class='card'>
        <div class='card-hdr'>
          <div class='card-title'>15분봉 최근 흐름 (TP1·SL 기준선)</div>
          <span class='badge' id='trend1dBadge'>1D -</span>
        </div>
        <canvas height='190' id='btcChart' width='660'/>
      </div>
    </div>

    <!-- 탭 2: 파생·지표 -->
    <div class='hidden' id='tab-deriv'>
      <div class='card'>
        <div class='card-hdr'>
          <div class='card-title'>선물 파생 · 외부 지수</div>
          <span class='badge' id='srcBadge'>-</span>
        </div>
        <div class='metric-grid'>
          <div class='metric-box'><div class='metric-lbl'>펀딩비 (Funding Rate)</div><div class='metric-val' id='mFunding'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>미결제약정 (OI / 변화율)</div><div class='metric-val' id='mOi'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>테이커·롱숏 비율</div><div class='metric-val' id='mRatio'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>공포·탐욕 지수</div><div class='metric-val' id='mFng'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>나스닥 (NASDAQ)</div><div class='metric-val' id='mNasdaq'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>달러 인덱스 (DXY)</div><div class='metric-val' id='mDxy'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>7D 고가 / 저가</div><div class='metric-val' id='mHl7'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>30D 고가 / 저가</div><div class='metric-val' id='mHl30'>-</div></div>
        </div>
      </div>

      <div class='card'>
        <div class='card-hdr'><div class='card-title'>이동평균선 (1H / 4H / 1D)</div></div>
        <div class='metric-grid'>
          <div class='metric-box'><div class='metric-lbl'>1시간봉 5 / 10 / 20이평</div><div class='metric-val' id='ma1h'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>4시간봉 5 / 10 / 20이평</div><div class='metric-val' id='ma4h'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>일봉 20 / 60 / 120이평</div><div class='metric-val' id='ma1d'>-</div></div>
          <div class='metric-box'><div class='metric-lbl'>과거 유사 구간 승률</div><div class='metric-val' id='mSim'>-</div></div>
        </div>
      </div>
    </div>

    <!-- 탭 3: 적중·실패 -->
    <div class='hidden' id='tab-log'>
      <div class='card'>
        <div class='card-hdr'>
          <div class='card-title'>예상 승패 누적 요약</div>
          <span class='badge' id='winRateBadge'>승률 0%</span>
        </div>
        <div class='metric-grid'>
          <div class='metric-box'><div class='metric-lbl'>누적 예측 건수</div><div class='metric-val' id='sumTotal'>0건</div></div>
          <div class='metric-box'><div class='metric-lbl'>확정 적중 / 실패</div><div class='metric-val' id='sumWL'>0 / 0</div></div>
        </div>
      </div>
      <div class='card'>
        <div class='card-hdr'><div class='card-title'>실패 로그 (SL 터치)</div></div>
        <div id='lossList'>누적된 로그가 없습니다.</div>
      </div>
      <div class='card'>
        <div class='card-hdr'><div class='card-title'>적중 로그 (TP1 도달)</div></div>
        <div id='winList'>누적된 로그가 없습니다.</div>
      </div>
    </div>

    <!-- 탭 4: AI 복기 -->
    <div class='hidden' id='tab-ai'>
      <div class='card'>
        <div class='card-hdr'><div class='card-title'>일괄 복기 리포트 AI 공유</div></div>
        <div class='sub-line' style='margin-bottom:8px;'>현재 판정 + 파생·지수 + 적중/실패 전체 로그를 한 번에 복사해 붙여넣을 수 있습니다.</div>
        <textarea class='ai-box' id='aiPrompt' readonly='readonly'>불러오는 중...</textarea>
        <button class='btn-copy' onclick='copyPrompt()'>BTC 복기 리포트 전체 복사</button>
      </div>
    </div>
  </div>

  <script type='text/javascript'>
  //<![CDATA[
    const REPO_RAW = "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data";
    let lastLivePrice = 0;
    let currentSig = null;

    function fmtNum(n, d = 1) {
      const v = Number(n);
      if (!isFinite(v)) return "-";
      return v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
    }

    function switchTab(name) {
      ["sig", "deriv", "log", "ai"].forEach(t => {
        document.getElementById("tab-" + t).classList.toggle("hidden", t !== name);
        document.querySelector('.tab-btn[data-tab="' + t + '"]').classList.toggle("active", t === name);
      });
      if (name === "sig" && currentSig) drawChart(currentSig);
    }

    function drawChart(sig) {
      const cv = document.getElementById("btcChart");
      if (!cv) return;
      const ctx = cv.getContext("2d");
      const bars = (sig && sig.bars_15m_recent) || [];
      const w = cv.width, h = cv.height;
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = "#0f141d";
      ctx.fillRect(0, 0, w, h);
      if (!bars.length) return;

      const closes = bars.map(b => Number(b.close));
      const allVals = closes.slice();
      if (sig.tp1_price) allVals.push(Number(sig.tp1_price));
      if (sig.sl_price) allVals.push(Number(sig.sl_price));
      const minV = Math.min(...allVals);
      const maxV = Math.max(...allVals);
      const pad = Math.max((maxV - minV) * 0.08, 10);
      const lo = minV - pad, hi = maxV + pad;
      const xStep = (w - 64) / Math.max(bars.length - 1, 1);
      const yOf = v => h - 22 - ((v - lo) / (hi - lo)) * (h - 36);

      // Grid lines
      ctx.strokeStyle = "#1f2937";
      ctx.lineWidth = 1;
      for (let i = 0; i < 3; i++) {
        const val = lo + (hi - lo) * (i / 2);
        const y = yOf(val);
        ctx.beginPath(); ctx.moveTo(10, y); ctx.lineTo(w - 54, y); ctx.stroke();
        ctx.fillStyle = "#64748b";
        ctx.font = "10px sans-serif";
        ctx.fillText(Math.round(val).toLocaleString(), w - 50, y + 3);
      }

      // TP1 & SL dashed lines
      if (sig.tp1_price) {
        const yt = yOf(Number(sig.tp1_price));
        ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = "#10b981";
        ctx.beginPath(); ctx.moveTo(10, yt); ctx.lineTo(w - 54, yt); ctx.stroke();
        ctx.restore();
      }
      if (sig.sl_price) {
        const ys = yOf(Number(sig.sl_price));
        ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = "#ef4444";
        ctx.beginPath(); ctx.moveTo(10, ys); ctx.lineTo(w - 54, ys); ctx.stroke();
        ctx.restore();
      }

      // Close line
      ctx.strokeStyle = "#f7931a";
      ctx.lineWidth = 2;
      ctx.beginPath();
      bars.forEach((b, i) => {
        const x = 10 + i * xStep;
        const y = yOf(Number(b.close));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();

      ctx.fillStyle = "#64748b";
      ctx.font = "10px sans-serif";
      ctx.fillText(bars[0].time.slice(5), 10, h - 6);
      ctx.fillText(bars[bars.length - 1].time.slice(5), w - 125, h - 6);
    }

    async function fetchJsonNoCache(file) {
      const res = await fetch(REPO_RAW + "/" + file + "?t=" + Date.now(), { cache: "no-store" });
      if (!res.ok) throw new Error(file + " " + res.status);
      return await res.json();
    }

    function renderSignal(sig) {
      currentSig = sig;
      document.getElementById("hdrUpdated").textContent = "좌표 업데이트: " + (sig.updated_at || "-");
      document.getElementById("dirBadge").textContent = sig.direction || "WAIT";
      if (lastLivePrice <= 0) {
        document.getElementById("livePrice").textContent = "$" + fmtNum(sig.price, 1);
      }
      const chg = Number(sig.change_pct_24h || 0);
      const chgEl = document.getElementById("chg24h");
      chgEl.textContent = (chg >= 0 ? "+" : "") + chg.toFixed(2) + "%";
      chgEl.classList.toggle("neg", chg < 0);
      document.getElementById("hl24h").textContent = "24H 고가 $" + fmtNum(sig.high_24h, 1) + " / 저가 $" + fmtNum(sig.low_24h, 1);
      document.getElementById("sigLabel").textContent = sig.badge || "관망";

      const lScore = Number(sig.long_score || 50);
      const sScore = Number(sig.short_score || 50);
      const sum = Math.max(lScore + sScore, 1);
      document.getElementById("barLong").style.width = ((lScore / sum) * 100).toFixed(1) + "%";
      document.getElementById("barShort").style.width = ((sScore / sum) * 100).toFixed(1) + "%";
      document.getElementById("txtLong").textContent = "LONG " + lScore + "점";
      document.getElementById("txtShort").textContent = "SHORT " + sScore + "점";

      document.getElementById("tp1Val").textContent = "$" + fmtNum(sig.tp1_price, 1);
      document.getElementById("tp2Val").textContent = "$" + fmtNum(sig.tp2_price, 1);
      document.getElementById("slVal").textContent = "$" + fmtNum(sig.sl_price, 1);
      document.getElementById("atrBadge").textContent = "1H ATR $" + fmtNum(sig.atr_1h, 1);
      document.getElementById("trend1dBadge").textContent = "1D " + (sig.trend_1d || "-");

      const rUl = document.getElementById("reasonList");
      rUl.innerHTML = "";
      (sig.reasons || ["특이 근거 없음"]).forEach(r => {
        const li = document.createElement("li");
        li.textContent = r;
        rUl.appendChild(li);
      });

      const d = sig.derivatives || {};
      const m = sig.macro || { nasdaq: {}, dxy: {} };
      const sim = sig.similar_history || {};
      document.getElementById("srcBadge").textContent = d.source || "-";
      document.getElementById("mFunding").textContent = (Number(d.funding_rate_pct || 0) >= 0 ? "+" : "") + Number(d.funding_rate_pct || 0).toFixed(4) + "%";
      document.getElementById("mOi").textContent = fmtNum(d.open_interest_btc, 1) + " BTC (" + (Number(d.oi_change_pct || 0) >= 0 ? "+" : "") + Number(d.oi_change_pct || 0).toFixed(2) + "%)";
      document.getElementById("mRatio").textContent = fmtNum(d.taker_buy_sell_ratio, 3);
      document.getElementById("mFng").textContent = (d.fear_greed_value ?? "-") + " (" + (d.fear_greed_label || "-") + ")";
      document.getElementById("mNasdaq").textContent = (Number(m.nasdaq?.change_pct || 0) >= 0 ? "+" : "") + Number(m.nasdaq?.change_pct || 0).toFixed(2) + "%";
      document.getElementById("mDxy").textContent = (Number(m.dxy?.change_pct || 0) >= 0 ? "+" : "") + Number(m.dxy?.change_pct || 0).toFixed(2) + "%";
      document.getElementById("mHl7").textContent = "$" + fmtNum(sig.high_7d, 0) + " / $" + fmtNum(sig.low_7d, 0);
      document.getElementById("mHl30").textContent = "$" + fmtNum(sig.high_30d, 0) + " / $" + fmtNum(sig.low_30d, 0);

      const ma = sig.moving_averages || {};
      if (ma["1h"]) document.getElementById("ma1h").textContent = fmtNum(ma["1h"].ma5, 0) + " / " + fmtNum(ma["1h"].ma10, 0) + " / " + fmtNum(ma["1h"].ma20, 0);
      if (ma["4h"]) document.getElementById("ma4h").textContent = fmtNum(ma["4h"].ma5, 0) + " / " + fmtNum(ma["4h"].ma10, 0) + " / " + fmtNum(ma["4h"].ma20, 0);
      if (ma["1d"]) document.getElementById("ma1d").textContent = fmtNum(ma["1d"].ma20, 0) + " / " + fmtNum(ma["1d"].ma60, 0) + " / " + fmtNum(ma["1d"].ma120, 0);
      document.getElementById("mSim").textContent = sim.matched_total ? (sim.win_rate + "% (" + sim.matched_win + "/" + sim.matched_total + ")") : "누적 대기";

      drawChart(sig);
    }

    function renderLogs(elId, items, cls) {
      const box = document.getElementById(elId);
      if (!items || !items.length) { box.textContent = "누적된 로그가 없습니다."; return; }
      box.innerHTML = "";
      items.slice(0, 30).forEach(r => {
        const div = document.createElement("div");
        div.className = "log-item " + cls;
        div.textContent = "[" + (r.created_at || "") + "] " + r.direction + " 진입 $" + fmtNum(r.entry_price, 1) + " · TP1 $" + fmtNum(r.tp1_price, 1) + " / SL $" + fmtNum(r.sl_price, 1) + " → " + (r.reason || "");
        box.appendChild(div);
      });
    }

    async function loadAll() {
      try {
        const [sig, rev, wins, losses] = await Promise.all([
          fetchJsonNoCache("btc_signal.json"),
          fetchJsonNoCache("btc_review.json"),
          fetchJsonNoCache("btc_win_review_log.json"),
          fetchJsonNoCache("btc_loss_review_log.json")
        ]);
        renderSignal(sig);
        const s = (rev && rev.summary) || { total: 0, win: 0, loss: 0, winRate: 0 };
        document.getElementById("winRateBadge").textContent = "승률 " + s.winRate + "%";
        document.getElementById("sumTotal").textContent = s.total + "건";
        document.getElementById("sumWL").textContent = s.win + " / " + s.loss;
        document.getElementById("aiPrompt").value = (rev && rev.ai_share_prompt) || "리포트 없음";
        renderLogs("winList", wins && wins.items, "win");
        renderLogs("lossList", losses && losses.items, "loss");
      } catch (e) {
        document.getElementById("sigLabel").textContent = "데이터 로드 실패: " + e.message;
      }
    }

    // 실시간 현재가 (브라우저 -> OKX 공개 REST API 3초 주기)
    async function pollLivePrice() {
      try {
        const res = await fetch("https://www.okx.com/api/v5/market/ticker?instId=BTC-USDT-SWAP", { cache: "no-store" });
        if (!res.ok) return;
        const j = await res.json();
        const d = j && j.data && j.data[0];
        if (!d) return;
        const px = Number(d.last);
        const open24 = Number(d.open24h);
        if (!isFinite(px) || px <= 0) return;

        const el = document.getElementById("livePrice");
        if (lastLivePrice > 0 && px !== lastLivePrice) {
          el.classList.remove("price-up", "price-dn");
          el.classList.add(px > lastLivePrice ? "price-up" : "price-dn");
          setTimeout(() => el.classList.remove("price-up", "price-dn"), 700);
        }
        lastLivePrice = px;
        el.textContent = "$" + fmtNum(px, 1);

        if (open24 > 0) {
          const chg = ((px - open24) / open24) * 100;
          const chgEl = document.getElementById("chg24h");
          chgEl.textContent = (chg >= 0 ? "+" : "") + chg.toFixed(2) + "%";
          chgEl.classList.toggle("neg", chg < 0);
        }
        document.getElementById("hl24h").textContent = "24H 고가 $" + fmtNum(d.high24h, 1) + " / 저가 $" + fmtNum(d.low24h, 1);
        const nowStr = new Date().toLocaleTimeString("ko-KR", { hour12: false });
        document.getElementById("liveMeta").textContent = "OKX 실시간 체결가 · " + nowStr + " 갱신";
      } catch (e) {
        document.getElementById("liveMeta").textContent = "실시간 시세 재연결 대기중...";
      }
    }

    function copyPrompt() {
      const ta = document.getElementById("aiPrompt");
      ta.select();
      document.execCommand("copy");
      alert("복기 리포트가 복사되었습니다.");
    }

    loadAll();
    pollLivePrice();
    setInterval(pollLivePrice, 3000);
  //]]>
  </script>
</body>
</html>
