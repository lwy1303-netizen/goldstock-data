<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE html>
<html b:css='false' b:defaultwidgetversion='2' b:layoutsVersion='3' b:responsive='true' b:templateUrl='indie.xml' b:templateVersion='1.3.3' expr:dir='data:blog.languageDirection' expr:lang='data:blog.locale' xmlns='http://www.w3.org/1999/xhtml' xmlns:b='http://www.google.com/2005/gml/b' xmlns:data='http://www.google.com/2005/gml/data' xmlns:expr='http://www.google.com/2005/gml/expr'>
  <head>
    <meta content='width=device-width, initial-scale=1, maximum-scale=1' name='viewport'/>
    <title><data:view.title.escaped/></title>
    <b:include data='blog' name='all-head-content'/>

    <b:skin version='1.3.3'><![CDATA[
html, body {
  margin: 0 !important;
  padding: 0 !important;
  background: #0f172a !important;
  color: #0f172a !important;
  font-family: 'Malgun Gothic', -apple-system, BlinkMacSystemFont, sans-serif !important;
  -webkit-font-smoothing: antialiased;
}
.bg-photo-container,
.bg-photo-overlay,
#search_top,
.search,
#FeaturedPost1,
#Blog1,
#Attribution1,
#ReportAbuse1,
#Header1,
.centered-top-container,
.sidebar-container {
  display: none !important;
}
.page_body {
  margin-left: 0 !important;
  margin-top: 0 !important;
  padding-top: 0 !important;
}
.page_body .centered {
  max-width: 100% !important;
  padding: 0 !important;
  margin: 0 auto !important;
  min-height: auto !important;
}
.centered-bottom {
  padding: 0 !important;
}
#page_body.section {
  padding: 0 !important;
  margin-top: 0 !important;
}
#page_body .widget {
  margin: 0 !important;
}

.ss-lock-screen {
  position: fixed;
  inset: 0;
  z-index: 9999999;
  background: radial-gradient(circle at top, #1e293b 0%, #090d16 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}
.ss-lock-screen.unlocked {
  display: none;
}
.ss-lock-card {
  width: 100%;
  max-width: 380px;
  background: #ffffff;
  border-radius: 18px;
  padding: 24px 20px;
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.45);
  text-align: center;
}
.ss-lock-badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 800;
  color: #be185d;
  background: #fdf2f8;
  border: 1px solid #fbcfe8;
  padding: 4px 10px;
  border-radius: 999px;
  margin-bottom: 10px;
}
.ss-lock-title {
  font-size: 20px;
  font-weight: 900;
  color: #0f172a;
  margin: 0 0 14px;
}
.ss-pin-display {
  width: 100%;
  height: 50px;
  border-radius: 12px;
  border: 2px solid #cbd5e1;
  background: #f8fafc;
  font-size: 22px;
  font-weight: 900;
  letter-spacing: 6px;
  text-align: center;
  color: #0f172a;
  margin-bottom: 10px;
  box-sizing: border-box;
}
.ss-pin-display:focus {
  outline: none;
  border-color: #db2777;
  background: #ffffff;
}
.ss-lock-err {
  min-height: 18px;
  font-size: 12px;
  font-weight: 800;
  color: #dc2626;
  margin-bottom: 10px;
}
.ss-keypad {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-bottom: 10px;
}
.ss-key-btn {
  height: 52px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
  color: #0f172a;
  font-size: 18px;
  font-weight: 800;
  cursor: pointer;
  touch-action: manipulation;
}
.ss-key-btn:active {
  background: #fce7f3;
  border-color: #db2777;
  transform: scale(0.97);
}
.ss-unlock-btn {
  width: 100%;
  height: 50px;
  border: none;
  border-radius: 12px;
  background: linear-gradient(90deg, #db2777 0%, #9333ea 100%);
  color: #ffffff;
  font-size: 15px;
  font-weight: 900;
  cursor: pointer;
  touch-action: manipulation;
}

.ss-app, .ss-app * {
  box-sizing: border-box;
  font-family: 'Malgun Gothic', -apple-system, BlinkMacSystemFont, sans-serif;
}
.ss-app {
  width: 100%;
  max-width: 540px;
  margin: 0 auto;
  min-height: 100vh;
  background: #f1f5f9;
  padding: 10px 12px 48px;
}
.ss-topbar {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 14px;
  padding: 10px 12px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
}
.ss-brand-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.ss-logo-img {
  height: 36px;
  width: auto;
  border-radius: 6px;
  display: block;
}
.ss-brand-title {
  font-size: 15px;
  font-weight: 900;
  color: #0f172a;
  line-height: 1.2;
}
.ss-brand-sub {
  font-size: 11px;
  font-weight: 700;
  color: #64748b;
}
.ss-top-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}
.ss-icon-btn {
  height: 36px;
  padding: 0 13px;
  border-radius: 10px;
  border: 1px solid #cbd5e1;
  background: #f8fafc;
  color: #0f172a;
  font-size: 12px;
  font-weight: 800;
  cursor: pointer;
  touch-action: manipulation;
}
.ss-icon-btn.primary {
  background: #0f172a;
  color: #ffffff;
  border-color: #0f172a;
}

.ss-nav {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 5px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 14px;
  padding: 5px;
  margin-bottom: 12px;
  position: sticky;
  top: 6px;
  z-index: 40;
  box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
}
.ss-nav-btn {
  height: 44px;
  border: none;
  border-radius: 10px;
  background: transparent;
  color: #334155;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  touch-action: manipulation;
  transition: all 0.15s ease;
  padding: 0 4px;
}
.ss-nav-btn.active {
  background: linear-gradient(90deg, #db2777 0%, #9333ea 100%);
  color: #ffffff;
  box-shadow: 0 4px 12px rgba(219, 39, 119, 0.25);
}

.ss-sec { display: none; }
.ss-sec.active { display: flex; flex-direction: column; gap: 12px; }

.ss-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  padding: 15px;
  box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
}
.ss-card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}
.ss-card-title {
  font-size: 15px;
  font-weight: 900;
  color: #0f172a;
  margin: 0;
}
.ss-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  font-weight: 800;
  padding: 3px 9px;
  border-radius: 999px;
  background: #ecfdf5;
  color: #047857;
  border: 1px solid #6ee7b7;
}
.ss-pill.warn {
  background: #fffbeb;
  color: #b45309;
  border-color: #fcd34d;
}
.ss-pill.sell {
  background: #fef2f2;
  color: #b91c1c;
  border-color: #fca5a5;
}

.ss-hero-price-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 4px;
}
.ss-price-big {
  font-size: 30px;
  font-weight: 900;
  color: #0f172a;
  letter-spacing: -0.5px;
}
.ss-chg-badge {
  font-size: 14px;
  font-weight: 900;
  padding: 4px 10px;
  border-radius: 8px;
}
.ss-chg-badge.up { background: #fef2f2; color: #dc2626; }
.ss-chg-badge.dn { background: #eff6ff; color: #2563eb; }
.ss-chg-badge.flat { background: #f1f5f9; color: #475569; }

.ss-live-sub-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
  font-size: 11.5px;
  font-weight: 700;
  color: #475569;
}
.ss-live-link-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 9px;
  border-radius: 8px;
  border: 1px solid #86efac;
  background: #f0fdf4;
  color: #15803d;
  font-size: 11px;
  font-weight: 900;
  text-decoration: none;
  flex-shrink: 0;
}

.ss-action-box {
  border-radius: 12px;
  padding: 12px;
  margin: 10px 0;
  border-left: 5px solid #db2777;
  background: #fdf2f8;
}
.ss-action-box.buy {
  border-left-color: #059669;
  background: #ecfdf5;
}
.ss-action-box.sell {
  border-left-color: #dc2626;
  background: #fef2f2;
}
.ss-action-title {
  font-size: 15px;
  font-weight: 900;
  color: #0f172a;
  margin-bottom: 4px;
}
.ss-action-desc {
  font-size: 12.5px;
  font-weight: 600;
  color: #334155;
  line-height: 1.5;
}

.ss-kv-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  margin-top: 8px;
}
.ss-kv-item {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 9px 10px;
}
.ss-kv-lbl {
  font-size: 11px;
  font-weight: 700;
  color: #64748b;
  margin-bottom: 2px;
}
.ss-kv-val {
  font-size: 13.5px;
  font-weight: 900;
  color: #0f172a;
}
.ss-kv-val.up { color: #dc2626; }
.ss-kv-val.dn { color: #2563eb; }
.ss-kv-val.buy { color: #047857; }

.ss-tf-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
  margin-bottom: 10px;
}
.ss-tf-btn {
  height: 40px;
  border-radius: 10px;
  border: 1px solid #cbd5e1;
  background: #f8fafc;
  color: #334155;
  font-size: 12.5px;
  font-weight: 800;
  cursor: pointer;
  touch-action: manipulation;
}
.ss-tf-btn.active {
  background: #0f172a;
  color: #ffffff;
  border-color: #0f172a;
}

.ss-grid-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ss-grid-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
}
.ss-grid-row.buy-row {
  background: #f0fdf4;
  border-color: #bbf7d0;
}
.ss-grid-row.sell-row {
  background: #fef2f2;
  border-color: #fecaca;
}
.ss-grid-step {
  font-size: 12.5px;
  font-weight: 900;
  color: #0f172a;
}
.ss-grid-sub {
  font-size: 11px;
  font-weight: 600;
  color: #475569;
  margin-top: 2px;
}
.ss-grid-price {
  font-size: 14px;
  font-weight: 900;
  text-align: right;
}
.ss-grid-price.buy { color: #047857; }
.ss-grid-price.sell { color: #dc2626; }

.ss-ledger-form {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed #cbd5e1;
}
.ss-form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.ss-form-row-3 {
  display: grid;
  grid-template-columns: 92px 1fr 1fr;
  gap: 6px;
}
.ss-input, .ss-select {
  width: 100%;
  height: 40px;
  border-radius: 10px;
  border: 1px solid #cbd5e1;
  background: #f8fafc;
  color: #0f172a;
  font-size: 13px;
  font-weight: 700;
  padding: 0 10px;
}
.ss-input:focus, .ss-select:focus {
  outline: none;
  border-color: #db2777;
  background: #ffffff;
}
.ss-add-trade-btn {
  width: 100%;
  height: 44px;
  border: none;
  border-radius: 10px;
  background: #0f172a;
  color: #ffffff;
  font-size: 13.5px;
  font-weight: 900;
  cursor: pointer;
  touch-action: manipulation;
}
.ss-backup-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin-top: 8px;
}
.ss-backup-btn {
  height: 40px;
  border-radius: 10px;
  border: 1px solid #cbd5e1;
  background: #f8fafc;
  color: #0f172a;
  font-size: 12.5px;
  font-weight: 800;
  cursor: pointer;
  touch-action: manipulation;
}
.ss-backup-btn.save {
  background: #eff6ff;
  border-color: #93c5fd;
  color: #1d4ed8;
}
.ss-backup-btn.restore {
  background: #f0fdf4;
  border-color: #86efac;
  color: #15803d;
}
.ss-seed-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 7px 10px;
  margin-bottom: 8px;
}
.ss-seed-bar label {
  font-size: 11.5px;
  font-weight: 800;
  color: #475569;
  white-space: nowrap;
}
.ss-seed-input {
  flex: 1;
  min-width: 0;
  height: 32px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 0 8px;
  font-size: 13px;
  font-weight: 800;
  text-align: right;
  background: #ffffff;
}
.ss-seed-save-btn {
  height: 32px;
  padding: 0 10px;
  border: none;
  border-radius: 8px;
  background: #334155;
  color: #ffffff;
  font-size: 11.5px;
  font-weight: 800;
  cursor: pointer;
}
.ss-trade-log-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-top: 10px;
  max-height: 240px;
  overflow-y: auto;
}
.ss-trade-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 10px;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
  font-size: 12px;
}
.ss-trade-badge {
  display: inline-block;
  padding: 2px 7px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 900;
  margin-right: 5px;
}
.ss-trade-badge.buy { background: #dcfce7; color: #166534; }
.ss-trade-badge.sell { background: #fee2e2; color: #991b1b; }
.ss-del-btn {
  border: 1px solid #fecaca;
  background: #fff1f2;
  color: #be123c;
  border-radius: 7px;
  padding: 4px 8px;
  font-size: 11px;
  font-weight: 800;
  cursor: pointer;
  flex-shrink: 0;
}

.ss-chart-box {
  width: 100%;
  background: #0b1120;
  border-radius: 12px;
  padding: 8px;
  border: 1px solid #1e293b;
}
.ss-chart-canvas {
  width: 100%;
  height: 220px;
  display: block;
}

.ss-news-item {
  padding: 11px 12px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
  margin-bottom: 8px;
  cursor: pointer;
}
.ss-news-item:last-child { margin-bottom: 0; }
.ss-news-meta {
  font-size: 11px;
  font-weight: 800;
  color: #be185d;
  margin-bottom: 4px;
}
.ss-news-title {
  font-size: 13.5px;
  font-weight: 800;
  color: #0f172a;
  line-height: 1.4;
  margin-bottom: 3px;
}
.ss-news-sum {
  font-size: 12px;
  color: #475569;
  line-height: 1.4;
}

.ss-prompt-box {
  width: 100%;
  min-height: 230px;
  border-radius: 12px;
  border: 1px solid #cbd5e1;
  background: #0f172a;
  color: #f8fafc;
  padding: 12px;
  font-size: 12.5px;
  line-height: 1.6;
  resize: vertical;
  box-sizing: border-box;
}
.ss-copy-btn {
  width: 100%;
  height: 48px;
  border: none;
  border-radius: 12px;
  background: linear-gradient(90deg, #db2777 0%, #9333ea 100%);
  color: #ffffff;
  font-size: 14px;
  font-weight: 900;
  cursor: pointer;
  margin-top: 10px;
  touch-action: manipulation;
}
.ss-toast {
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%) translateY(16px);
  background: #0f172a;
  color: #ffffff;
  border: 1px solid #f472b6;
  padding: 10px 18px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 800;
  opacity: 0;
  pointer-events: none;
  transition: all 0.2s ease;
  z-index: 99999999;
}
.ss-toast.show {
  opacity: 1;
  transform: translateX(-50%) translateY(0);
}
]]></b:skin>

    <b:template-skin><![CDATA[
      body#layout .hidden,
      body#layout .invisible { display: inherit; }
      body#layout .navigation { display: none; }
      body#layout .page { display: block; width: 100%; }
    ]]></b:template-skin>

    <b:include data='blog' name='google-analytics'/>
  </head>

  <body>
    <div class='ss-lock-screen' id='ssLockScreen'>
      <div class='ss-lock-card'>
        <div class='ss-lock-badge'>PRIVATE SWING MOBILE</div>
        <h1 class='ss-lock-title'>삼성전자(005930) 전용 대시보드</h1>
        <input autocomplete='current-password' class='ss-pin-display' id='ssPinInput' inputmode='numeric' maxlength='12' placeholder='' type='password'/>
        <div class='ss-lock-err' id='ssLockErr'/>
        <div class='ss-keypad'>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;1&quot;)' type='button'>1</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;2&quot;)' type='button'>2</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;3&quot;)' type='button'>3</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;4&quot;)' type='button'>4</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;5&quot;)' type='button'>5</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;6&quot;)' type='button'>6</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;7&quot;)' type='button'>7</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;8&quot;)' type='button'>8</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;9&quot;)' type='button'>9</button>
          <button class='ss-key-btn' onclick='ssClearPin()' type='button'>지움</button>
          <button class='ss-key-btn' onclick='ssAppendPin(&quot;0&quot;)' type='button'>0</button>
          <button class='ss-key-btn' onclick='ssBackspacePin()' type='button'>←</button>
        </div>
        <button class='ss-unlock-btn' onclick='ssUnlock()' type='button'>잠금 해제</button>
      </div>
    </div>

    <div class='page'>
      <div class='page_body'>
        <div class='centered'>
          <main class='centered-bottom' id='main' role='main' tabindex='-1'>
            <b:section class='main' id='page_body' name='Page Body' showaddelement='true'/>

            <div class='ss-app' id='ssApp'>
              <div class='ss-topbar'>
                <div class='ss-brand-wrap'>
                  <img alt='골드주식정보' class='ss-logo-img' src='https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiDIhGGfKP0Z4QgcnCa2pt8PBPdb7_S12H0QWxYglAFpODm9-fj5VfCGTjHMV-RzVzxL80ZKtwl65LAdaUa-ANtCH_Wbw6Z-81kYbr-9S9JJDAIhSW4Oi9CeTndsmuEPp9-G_lUPVy_CwMFrNnWqYADBeS4MHPtoFKVDp77RhUYT5dpvv2gyZ17xwmH_Go/s708/%EA%B3%A8%EB%93%9C%EC%A3%BC%EC%8B%9D%EC%A0%95%EB%B3%B4%20%EB%A1%9C%EA%B3%A0.png'/>
                  <div>
                    <div class='ss-brand-title'>삼성전자(005930) 장기스윙</div>
                    <div class='ss-brand-sub' id='ssUpdatedAt'>연동 중...</div>
                  </div>
                </div>
                <div class='ss-top-actions'>
                  <button class='ss-icon-btn primary' onclick='ssSyncAll()' type='button'>갱신</button>
                </div>
              </div>

              <nav class='ss-nav'>
                <button class='ss-nav-btn active' onclick='ssSwitchTab(&quot;sec-swing&quot;, this)' type='button'>스윙·분할</button>
                <button class='ss-nav-btn' onclick='ssSwitchTab(&quot;sec-chart&quot;, this)' type='button'>차트·시황</button>
                <button class='ss-nav-btn' onclick='ssSwitchTab(&quot;sec-news&quot;, this)' type='button'>뉴스·공시</button>
                <button class='ss-nav-btn' onclick='ssSwitchTab(&quot;sec-review&quot;, this)' type='button'>복기·AI</button>
              </nav>

              <!-- 1. 스윙·분할 탭 -->
              <section class='ss-sec active' id='sec-swing'>
                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>삼성전자 (005930) 현재가 · 스윙판정</h2>
                    <span class='ss-pill' id='ssStatusPill'>연동 대기</span>
                  </div>
                  <div class='ss-hero-price-row'>
                    <div class='ss-price-big' id='ssCurPrice'>-원</div>
                    <div class='ss-chg-badge flat' id='ssCurChg'>0.00%</div>
                  </div>
                  <div class='ss-live-sub-row'>
                    <span id='ssNxtSubText'>KRX 정규장 기준 · 조회 중</span>
                    <a class='ss-live-link-btn' href='https://m.stock.naver.com/domestic/stock/005930/total?domesticStockExchange=KRX' rel='noopener' target='_blank'>네이버 실시간 시세 ↗</a>
                  </div>
                  <div class='ss-action-box' id='ssActionBox'>
                    <div class='ss-action-title' id='ssActionTitle'>스윙 전략 로딩 중...</div>
                    <div class='ss-action-desc' id='ssActionDesc'>1년 일봉 추세와 장중 분봉·수급 데이터를 불러오고 있습니다.</div>
                  </div>
                  <div class='ss-kv-grid'>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>1년 / 6개월 가격위치</div>
                      <div class='ss-kv-val' id='ssPos1y'>-</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>주요 이동평균선 (20/60/120)</div>
                      <div class='ss-kv-val' id='ssMaSummary'>-</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>외국인 · 기관 수급</div>
                      <div class='ss-kv-val' id='ssFlowSummary'>-</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>20일 진폭 · 방어선</div>
                      <div class='ss-kv-val' id='ssAtrSummary'>-</div>
                    </div>
                  </div>
                </div>

                <!-- 내 보유 포지션 & 수동 매수·매도 장부 -->
                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>내 매수 · 매도 장부 및 평단 계산</h2>
                    <span class='ss-pill' id='ssPosBadge'>보유 0주</span>
                  </div>

                  <div class='ss-seed-bar'>
                    <label for='ssTotalSeedInput'>총 운용시드(원)</label>
                    <input class='ss-seed-input' id='ssTotalSeedInput' inputmode='numeric' placeholder='예: 10000000' type='number'/>
                    <button class='ss-seed-save-btn' onclick='ssSaveSeedBudget()' type='button'>시드저장</button>
                  </div>

                  <div class='ss-kv-grid'>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>현재 보유수량 · 평균단가</div>
                      <div class='ss-kv-val' id='ssMyAvgSummary'>0주 · 0원</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>현재가 기준 평가손익</div>
                      <div class='ss-kv-val' id='ssMyUnrealSummary'>0원 (0.00%)</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>누적 실현손익 (일부익절)</div>
                      <div class='ss-kv-val' id='ssMyRealizedSummary'>0원</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>남은 현금 (잔여 예수금)</div>
                      <div class='ss-kv-val buy' id='ssMyCashSummary'>0원</div>
                    </div>
                  </div>

                  <div class='ss-ledger-form'>
                    <div class='ss-form-row-3'>
                      <select class='ss-select' id='ssTradeSide'>
                        <option value='BUY'>매수(+)</option>
                        <option value='SELL'>매도(-)</option>
                      </select>
                      <input class='ss-input' id='ssTradePrice' inputmode='numeric' placeholder='체결단가(원)' type='number'/>
                      <input class='ss-input' id='ssTradeQty' inputmode='numeric' placeholder='수량(주)' type='number'/>
                    </div>
                    <div class='ss-form-row'>
                      <input class='ss-input' id='ssTradeDate' type='date'/>
                      <input class='ss-input' id='ssTradeMemo' placeholder='메모 (예: 1차 분할매수)' type='text'/>
                    </div>
                    <button class='ss-add-trade-btn' onclick='ssAddTradeRecord()' type='button'>체결 내역 추가 및 재계산</button>
                  </div>

                  <div class='ss-backup-row'>
                    <button class='ss-backup-btn save' onclick='ssDownloadLedgerBackup()' type='button'>장부 백업 파일 저장</button>
                    <button class='ss-backup-btn restore' onclick='ssTriggerLedgerRestore()' type='button'>백업 파일 불러오기</button>
                    <input accept='.json,.txt,application/json,text/plain' id='ssLedgerFileInput' onchange='ssHandleLedgerRestore(event)' style='display:none;' type='file'/>
                  </div>

                  <div class='ss-trade-log-list' id='ssTradeLogList'/>
                </div>

                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>분봉 추격 변동 (차트도우미 로직)</h2>
                    <span class='ss-pill warn' id='ssTfSignalBadge'>분봉 판독</span>
                  </div>
                  <div class='ss-tf-row'>
                    <button class='ss-tf-btn' onclick='ssSelectTf(1, this)' type='button'>1분봉</button>
                    <button class='ss-tf-btn active' onclick='ssSelectTf(3, this)' type='button'>3분봉</button>
                    <button class='ss-tf-btn' onclick='ssSelectTf(5, this)' type='button'>5분봉</button>
                    <button class='ss-tf-btn' onclick='ssSelectTf(10, this)' type='button'>10분봉</button>
                  </div>
                  <div class='ss-action-desc' id='ssTfDetail'>분봉 박스권·돌파·눌림 신호를 계산 중입니다.</div>
                </div>

                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>낮을 때 분할 매수선 (시드 일부 투입)</h2>
                    <span class='ss-pill'>저점 분할</span>
                  </div>
                  <div class='ss-grid-list' id='ssBuyGridList'/>
                </div>

                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>높을 때 일부 분할 매도선 (익절·시드확보)</h2>
                    <span class='ss-pill sell'>고점 일부익절</span>
                  </div>
                  <div class='ss-grid-list' id='ssSellGridList'/>
                </div>
              </section>

              <!-- 2. 차트·시황 탭 -->
              <section class='ss-sec' id='sec-chart'>
                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title' id='ssChartTitle'>삼성전자 1년 일봉 누적 차트</h2>
                    <span class='ss-pill' id='ssDailyCountBadge'>0거래일</span>
                  </div>

                  <div class='ss-tf-row'>
                    <button class='ss-tf-btn active' onclick='ssSelectChartPeriod(&quot;1Y&quot;, this)' type='button'>1년</button>
                    <button class='ss-tf-btn' onclick='ssSelectChartPeriod(&quot;6M&quot;, this)' type='button'>6개월</button>
                    <button class='ss-tf-btn' onclick='ssSelectChartPeriod(&quot;3M&quot;, this)' type='button'>3개월</button>
                    <button class='ss-tf-btn' onclick='ssSelectChartPeriod(&quot;1M&quot;, this)' type='button'>1개월</button>
                  </div>

                  <div class='ss-chart-box'>
                    <canvas class='ss-chart-canvas' id='ssDailyCanvas'/>
                  </div>

                  <div class='ss-kv-grid' style='margin-top:10px;'>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>기준 연월일</div>
                      <div class='ss-kv-val' id='ssChartRefDate'>-</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl'>현재가격 (KRX)</div>
                      <div class='ss-kv-val' id='ssChartCurPrice'>-</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl' id='ssHighPeriodLbl'>기간 최고가</div>
                      <div class='ss-kv-val up' id='ssHigh1y'>-</div>
                    </div>
                    <div class='ss-kv-item'>
                      <div class='ss-kv-lbl' id='ssLowPeriodLbl'>기간 최저가</div>
                      <div class='ss-kv-val dn' id='ssLow1y'>-</div>
                    </div>
                  </div>
                </div>

                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>핵심 시장 지수 · 환율</h2>
                    <span class='ss-pill' id='ssIdxCountBadge'>실시간</span>
                  </div>
                  <div class='ss-kv-grid' id='ssIndicesGrid'/>
                </div>
              </section>

              <!-- 3. 뉴스·공시 전용 탭 -->
              <section class='ss-sec' id='sec-news'>
                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>삼성전자 DART 공시 · 핵심 속보</h2>
                    <span class='ss-pill' id='ssNewsCountBadge'>0건</span>
                  </div>
                  <div id='ssNewsList'/>
                </div>
              </section>

              <!-- 4. 복기·AI 탭 -->
              <section class='ss-sec' id='sec-review'>
                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>스윙 복기 요약</h2>
                    <span class='ss-pill' id='ssReviewBadge'>누적 기록</span>
                  </div>
                  <div class='ss-kv-grid' id='ssReviewStats'/>
                  <div class='ss-action-desc' id='ssReviewNote' style='margin-top:10px;'/>
                </div>

                <div class='ss-card'>
                  <div class='ss-card-head'>
                    <h2 class='ss-card-title'>예측 실패 · 복기 AI 전달용 멘트</h2>
                  </div>
                  <div class='ss-action-desc' style='margin-bottom:8px;'>예측이 빗나갔을 때 아래 텍스트를 복사해 AI 대화창에 붙여넣으면 원인과 기준선 조정을 바로 분석합니다.</div>
                  <textarea class='ss-prompt-box' id='ssAiPromptBox' readonly='readonly'/>
                  <button class='ss-copy-btn' onclick='ssCopyAiPrompt()' type='button'>AI 복기 멘트 복사하기</button>
                </div>
              </section>
            </div>

            <div class='ss-toast' id='ssToast'/>
          </main>
        </div>
      </div>
    </div>

    <script type='text/javascript'>
    //<![CDATA[
      var SS_PASSCODE = "07015";
      var SS_AUTH_KEY = "gsi_samsung_swing_auth_v1";
      var SS_LEDGER_KEY = "gsi_samsung_trade_ledger_v1";
      var SS_SEED_KEY = "gsi_samsung_seed_budget_v1";

      var SS_DATA_URLS = {
        swing: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/samsung_swing.json",
        daily1y: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/samsung_daily_1y.json",
        market1y: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/market_history_1y.json",
        indices: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/indices.json",
        news: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/news.json",
        review: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/review.json"
      };

      var ssSwingData = null;
      var ssDailyBars = [];
      var ssIndicesList = [];
      var ssNewsList = [];
      var ssReviewData = null;
      var ssSelectedTf = 3;
      var ssChartPeriod = "1Y";

      function ssShowToast(msg) {
        var el = document.getElementById("ssToast");
        if (!el) return;
        el.textContent = msg;
        el.classList.add("show");
        clearTimeout(window.__ssToastTimer);
        window.__ssToastTimer = setTimeout(function() {
          el.classList.remove("show");
        }, 2000);
      }

      function ssAppendPin(ch) {
        var inp = document.getElementById("ssPinInput");
        if (!inp) return;
        inp.value = (inp.value || "") + String(ch);
        document.getElementById("ssLockErr").textContent = "";
      }

      function ssBackspacePin() {
        var inp = document.getElementById("ssPinInput");
        if (!inp) return;
        inp.value = (inp.value || "").slice(0, -1);
      }

      function ssClearPin() {
        var inp = document.getElementById("ssPinInput");
        if (!inp) return;
        inp.value = "";
        document.getElementById("ssLockErr").textContent = "";
      }

      function ssUnlock() {
        var inp = document.getElementById("ssPinInput");
        var err = document.getElementById("ssLockErr");
        var val = (inp ? inp.value : "").trim();
        if (val === SS_PASSCODE) {
          try { sessionStorage.setItem(SS_AUTH_KEY, "1"); } catch (e) {}
          document.getElementById("ssLockScreen").classList.add("unlocked");
          ssSyncAll();
        } else {
          err.textContent = "비밀번호가 일치하지 않습니다.";
          if (inp) inp.value = "";
        }
      }

      function ssInitLock() {
        var authed = false;
        try { authed = sessionStorage.getItem(SS_AUTH_KEY) === "1"; } catch (e) {}
        if (authed) {
          document.getElementById("ssLockScreen").classList.add("unlocked");
        }
        var inp = document.getElementById("ssPinInput");
        if (inp) {
          inp.addEventListener("keydown", function(ev) {
            if (ev.key === "Enter") ssUnlock();
          });
        }
      }

      function ssSwitchTab(secId, btnEl) {
        document.querySelectorAll(".ss-sec").forEach(function(s) { s.classList.remove("active"); });
        document.querySelectorAll(".ss-nav-btn").forEach(function(b) { b.classList.remove("active"); });
        var sec = document.getElementById(secId);
        if (sec) sec.classList.add("active");
        if (btnEl) btnEl.classList.add("active");
        if (secId === "sec-chart") {
          requestAnimationFrame(ssDrawDailyChart);
        }
      }

      function ssSelectTf(tf, btnEl) {
        ssSelectedTf = tf;
        var card = btnEl ? btnEl.parentNode : null;
        if (card) {
          card.querySelectorAll(".ss-tf-btn").forEach(function(b) { b.classList.remove("active"); });
        }
        if (btnEl) btnEl.classList.add("active");
        ssRenderTfSignal();
      }

      function ssSelectChartPeriod(periodCode, btnEl) {
        ssChartPeriod = periodCode || "1Y";
        var card = btnEl ? btnEl.parentNode : null;
        if (card) {
          card.querySelectorAll(".ss-tf-btn").forEach(function(b) { b.classList.remove("active"); });
        }
        if (btnEl) btnEl.classList.add("active");
        ssDrawDailyChart();
      }

      function ssFmtPrice(n) {
        var num = Number(n || 0);
        if (!num) return "-원";
        return Math.round(num).toLocaleString() + "원";
      }

      function ssFmtSignedWon(n) {
        var v = Math.round(Number(n || 0));
        if (v > 0) return "+" + v.toLocaleString() + "원";
        return v.toLocaleString() + "원";
      }

      function ssFmtSignedQty(n) {
        var v = Math.round(Number(n || 0));
        if (v > 0) return "+" + v.toLocaleString() + "주";
        return v.toLocaleString() + "주";
      }

      function ssFetchJson(url) {
        var sep = url.indexOf("?") !== -1 ? "&" : "?";
        return fetch(url + sep + "_t=" + Date.now(), { cache: "no-store" })
          .then(function(r) {
            if (!r.ok) throw new Error("HTTP " + r.status);
            return r.json();
          });
      }

      function ssLoadSeedBudget() {
        try {
          var raw = localStorage.getItem(SS_SEED_KEY);
          return raw ? Math.max(0, Number(raw)) : 0;
        } catch (e) {
          return 0;
        }
      }

      function ssSaveSeedBudget() {
        var inp = document.getElementById("ssTotalSeedInput");
        var val = Math.max(0, Math.round(Number(inp ? inp.value : 0)));
        try { localStorage.setItem(SS_SEED_KEY, String(val)); } catch (e) {}
        ssRenderLedger();
        ssShowToast("총 운용시드가 저장되었습니다.");
      }

      function ssLoadLedger() {
        try {
          var raw = localStorage.getItem(SS_LEDGER_KEY);
          var arr = raw ? JSON.parse(raw) : [];
          return Array.isArray(arr) ? arr : [];
        } catch (e) {
          return [];
        }
      }

      function ssSaveLedger(list) {
        try { localStorage.setItem(SS_LEDGER_KEY, JSON.stringify(list || [])); } catch (e) {}
      }

      function ssAddTradeRecord() {
        var sideEl = document.getElementById("ssTradeSide");
        var pxEl = document.getElementById("ssTradePrice");
        var qtyEl = document.getElementById("ssTradeQty");
        var dtEl = document.getElementById("ssTradeDate");
        var memoEl = document.getElementById("ssTradeMemo");

        var side = sideEl ? sideEl.value : "BUY";
        var price = Math.round(Number(pxEl ? pxEl.value : 0));
        var qty = Math.round(Number(qtyEl ? qtyEl.value : 0));
        var dt = (dtEl && dtEl.value) ? dtEl.value : new Date().toISOString().slice(0, 10);
        var memo = (memoEl ? memoEl.value : "").trim();

        if (0 >= price || 0 >= qty) {
          ssShowToast("체결단가와 수량을 정확히 입력하세요.");
          return;
        }

        var list = ssLoadLedger();
        list.push({
          id: Date.now() + "_" + Math.floor(Math.random() * 1000),
          side: side,
          price: price,
          qty: qty,
          date: dt,
          memo: memo || (side === "BUY" ? "분할매수" : "일부매도")
        });
        ssSaveLedger(list);

        if (pxEl) pxEl.value = "";
        if (qtyEl) qtyEl.value = "";
        if (memoEl) memoEl.value = "";

        ssRenderLedger();
        ssShowToast("체결 내역이 반영되었습니다.");
      }

      function ssDeleteTradeRecord(id) {
        var list = ssLoadLedger().filter(function(it) { return it.id !== id; });
        ssSaveLedger(list);
        ssRenderLedger();
        ssShowToast("내역이 삭제되었습니다.");
      }

      function ssDownloadLedgerBackup() {
        var seed = ssLoadSeedBudget();
        var trades = ssLoadLedger();
        var payload = {
          app: "samsung_005930_swing_ledger",
          exported_at: new Date().toISOString(),
          seed_budget: seed,
          trades: trades
        };
        var jsonStr = JSON.stringify(payload, null, 2);
        var today = new Date().toISOString().slice(0, 10).replace(/-/g, "");
        var fileName = "삼성전자_스윙장부_백업_" + today + ".json";

        try {
          var blob = new Blob([jsonStr], { type: "application/json;charset=utf-8" });
          var url = URL.createObjectURL(blob);
          var a = document.createElement("a");
          a.href = url;
          a.download = fileName;
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          setTimeout(function() { URL.revokeObjectURL(url); }, 1500);
          ssShowToast("백업 파일이 휴대폰에 저장되었습니다.");
        } catch (e) {
          ssShowToast("파일 저장 중 오류가 발생했습니다.");
        }
      }

      function ssTriggerLedgerRestore() {
        var inp = document.getElementById("ssLedgerFileInput");
        if (inp) {
          inp.value = "";
          inp.click();
        }
      }

      function ssHandleLedgerRestore(ev) {
        var file = ev && ev.target && ev.target.files ? ev.target.files[0] : null;
        if (!file) return;
        var reader = new FileReader();
        reader.onload = function(e) {
          try {
            var parsed = JSON.parse(String(e.target.result || "{}"));
            var trades = Array.isArray(parsed) ? parsed : (Array.isArray(parsed.trades) ? parsed.trades : null);
            if (!trades) {
              ssShowToast("올바른 장부 백업 파일이 아닙니다.");
              return;
            }
            if (parsed && parsed.seed_budget !== undefined) {
              var sVal = Math.max(0, Math.round(Number(parsed.seed_budget || 0)));
              try { localStorage.setItem(SS_SEED_KEY, String(sVal)); } catch (err) {}
            }
            ssSaveLedger(trades);
            ssRenderLedger();
            ssShowToast("백업 파일(" + trades.length + "건)이 복원되었습니다.");
          } catch (err) {
            ssShowToast("백업 파일을 읽을 수 없습니다.");
          }
        };
        reader.readAsText(file, "utf-8");
      }

      function ssRenderLedger() {
        var seedBudget = ssLoadSeedBudget();
        var seedInp = document.getElementById("ssTotalSeedInput");
        if (seedInp && document.activeElement !== seedInp) {
          seedInp.value = seedBudget > 0 ? String(seedBudget) : "";
        }

        var list = ssLoadLedger();
        var curQty = 0;
        var avgPrice = 0;
        var realizedPnl = 0;
        var totalBoughtAmt = 0;
        var totalSoldAmt = 0;

        list.forEach(function(tr) {
          var p = Number(tr.price || 0);
          var q = Number(tr.qty || 0);
          if (0 >= p || 0 >= q) return;
          if (tr.side === "BUY") {
            var newCost = (curQty * avgPrice) + (p * q);
            curQty += q;
            avgPrice = curQty > 0 ? (newCost / curQty) : 0;
            totalBoughtAmt += (p * q);
          } else if (tr.side === "SELL") {
            var sellQty = Math.min(curQty, q);
            if (sellQty > 0) {
              realizedPnl += (p - avgPrice) * sellQty;
              curQty -= sellQty;
              if (curQty === 0) avgPrice = 0;
            }
            totalSoldAmt += (p * q);
          }
        });

        var livePx = Number((ssSwingData && (ssSwingData.price || ssSwingData.current_price)) || 0);
        if (!livePx && ssDailyBars.length > 0) {
          livePx = Number(ssDailyBars[ssDailyBars.length - 1].close || 0);
        }

        var unrealPnl = (curQty > 0 && livePx > 0 && avgPrice > 0) ? ((livePx - avgPrice) * curQty) : 0;
        var unrealPct = (curQty > 0 && livePx > 0 && avgPrice > 0) ? (((livePx - avgPrice) / avgPrice) * 100) : 0;
        var remainCash = seedBudget > 0 ? (seedBudget - totalBoughtAmt + totalSoldAmt) : (totalSoldAmt - totalBoughtAmt);

        var posBadge = document.getElementById("ssPosBadge");
        if (posBadge) posBadge.textContent = "보유 " + curQty.toLocaleString() + "주";

        var avgEl = document.getElementById("ssMyAvgSummary");
        if (avgEl) {
          avgEl.textContent = curQty.toLocaleString() + "주 · " + (avgPrice > 0 ? Math.round(avgPrice).toLocaleString() + "원" : "0원");
        }

        var unrealEl = document.getElementById("ssMyUnrealSummary");
        if (unrealEl) {
          var sign = unrealPct > 0 ? "+" : "";
          unrealEl.textContent = ssFmtSignedWon(unrealPnl) + " (" + sign + unrealPct.toFixed(2) + "%)";
          unrealEl.className = "ss-kv-val " + (unrealPnl > 0 ? "up" : (0 > unrealPnl ? "dn" : ""));
        }

        var realEl = document.getElementById("ssMyRealizedSummary");
        if (realEl) {
          realEl.textContent = ssFmtSignedWon(realizedPnl);
          realEl.className = "ss-kv-val " + (realizedPnl > 0 ? "up" : (0 > realizedPnl ? "dn" : ""));
        }

        var cashEl = document.getElementById("ssMyCashSummary");
        if (cashEl) {
          cashEl.textContent = Math.round(remainCash).toLocaleString() + "원";
          cashEl.className = "ss-kv-val " + (remainCash >= 0 ? "buy" : "up");
        }

        var logWrap = document.getElementById("ssTradeLogList");
        if (logWrap) {
          logWrap.innerHTML = "";
          if (!list.length) {
            logWrap.innerHTML = "<div class='ss-action-desc'>입력된 매수·매도 내역이 없습니다. 위 폼에서 체결 내역을 추가하면 평단과 손익이 자동 계산됩니다.</div>";
          } else {
            list.slice().reverse().forEach(function(tr) {
              var item = document.createElement("div");
              item.className = "ss-trade-item";
              var isBuy = tr.side === "BUY";
              var badgeHtml = "<span class='ss-trade-badge " + (isBuy ? "buy" : "sell") + "'>" + (isBuy ? "매수" : "매도") + "</span>";
              var infoDiv = document.createElement("div");
              infoDiv.innerHTML = badgeHtml + "<b>" + Number(tr.price).toLocaleString() + "원 × " + Number(tr.qty).toLocaleString() + "주</b>" +
                "<div style='font-size:11px;color:#64748b;margin-top:2px;'>" + (tr.date || "") + " · " + (tr.memo || "") + "</div>";
              var delBtn = document.createElement("button");
              delBtn.type = "button";
              delBtn.className = "ss-del-btn";
              delBtn.textContent = "삭제";
              delBtn.onclick = function() { ssDeleteTradeRecord(tr.id); };
              item.appendChild(infoDiv);
              item.appendChild(delBtn);
              logWrap.appendChild(item);
            });
          }
        }
      }

      function ssRenderSwing() {
        var d = ssSwingData;
        if (!d) return;

        var updEl = document.getElementById("ssUpdatedAt");
        if (updEl) {
          updEl.textContent = "기준일 " + (d.trade_date || "-") + " · " + (d.updated_at || "");
        }

        var price = Number(d.price || d.current_price || 0);
        var chg = Number(d.change_pct || 0);
        var priceEl = document.getElementById("ssCurPrice");
        var chgEl = document.getElementById("ssCurChg");
        if (priceEl) priceEl.textContent = ssFmtPrice(price);
        if (chgEl) {
          var sign = chg > 0 ? "+" : "";
          chgEl.textContent = sign + chg.toFixed(2) + "%";
          chgEl.className = "ss-chg-badge " + (chg > 0 ? "up" : (0 > chg ? "dn" : "flat"));
        }

        var nxtSubEl = document.getElementById("ssNxtSubText");
        if (nxtSubEl) {
          var nxtPx = Number(d.nxt_price || 0);
          var nxtRt = Number(d.nxt_change_pct || 0);
          if (nxtPx > 0) {
            var nSign = nxtRt > 0 ? "+" : "";
            nxtSubEl.textContent = "KRX 기준 · NXT 애프터 " + Math.round(nxtPx).toLocaleString() + "원 (" + nSign + nxtRt.toFixed(2) + "%)";
          } else {
            nxtSubEl.textContent = "KRX 정규장 기준 체결가";
          }
        }

        var actionCode = String(d.action_code || (d.swing_action && d.swing_action.code) || "HOLD").toUpperCase();
        var actBox = document.getElementById("ssActionBox");
        var actTitle = document.getElementById("ssActionTitle");
        var actDesc = document.getElementById("ssActionDesc");
        var pill = document.getElementById("ssStatusPill");

        if (actBox) {
          actBox.className = "ss-action-box " + (actionCode.indexOf("BUY") !== -1 ? "buy" : (actionCode.indexOf("SELL") !== -1 ? "sell" : ""));
        }
        if (actTitle) actTitle.textContent = d.action_badge || (d.swing_action && d.swing_action.title) || "장기 스윙 추세 관망";
        if (actDesc) actDesc.textContent = d.action_desc || (d.swing_action && d.swing_action.reason) || "분할 매수/매도 기준선을 참고해 대응하세요.";
        if (pill) {
          var bScore = d.buy_score !== undefined ? d.buy_score : "-";
          var sScore = d.sell_score !== undefined ? d.sell_score : "-";
          pill.textContent = "매수 " + bScore + " · 매도 " + sScore;
          pill.className = "ss-pill " + (actionCode.indexOf("SELL") !== -1 ? "sell" : (actionCode.indexOf("BUY") !== -1 ? "" : "warn"));
        }

        var rs = d.range_stats || {};
        var pos1y = rs.pos_12m !== undefined ? Number(rs.pos_12m).toFixed(0) + "%" : (d.pos_1y !== undefined ? Number(d.pos_1y).toFixed(0) + "%" : "-");
        var pos6m = rs.pos_6m !== undefined ? Number(rs.pos_6m).toFixed(0) + "%" : "-";
        var posEl = document.getElementById("ssPos1y");
        if (posEl) posEl.textContent = "1년 " + pos1y + " · 6개월 " + pos6m;

        var ma = d.moving_averages || d.ma_summary || {};
        var maEl = document.getElementById("ssMaSummary");
        if (maEl) {
          if (ma.ma20 && ma.ma60 && ma.ma120) {
            maEl.textContent = Math.round(ma.ma20 / 1000) + "k / " + Math.round(ma.ma60 / 1000) + "k / " + Math.round(ma.ma120 / 1000) + "k";
          } else {
            maEl.textContent = ma.alignment || ma.label || "중기 추세 점검";
          }
        }

        var sup = d.supply || {};
        var flowEl = document.getElementById("ssFlowSummary");
        if (flowEl) {
          var fVal = sup.frgn_net !== undefined ? sup.frgn_net : (sup.foreign_net || 0);
          var iVal = sup.orgn_net !== undefined ? sup.orgn_net : (sup.inst_net || 0);
          flowEl.textContent = "외 " + ssFmtSignedQty(fVal) + " / 기 " + ssFmtSignedQty(iVal);
        }

        var atrEl = document.getElementById("ssAtrSummary");
        if (atrEl) {
          var atrVal = rs.avg_range_20d !== undefined ? Number(rs.avg_range_20d).toFixed(2) + "%" : (d.avg_range_20d !== undefined ? Number(d.avg_range_20d).toFixed(2) + "%" : "-");
          var defPx = d.defense_price ? ssFmtPrice(d.defense_price) : "-";
          atrEl.textContent = atrVal + " · 방어 " + defPx;
        }

        ssRenderTfSignal();
        ssRenderLedger();

        var buyList = document.getElementById("ssBuyGridList");
        if (buyList) {
          buyList.innerHTML = "";
          var buys = Array.isArray(d.buy_levels) ? d.buy_levels : [];
          buys.forEach(function(b) {
            var row = document.createElement("div");
            row.className = "ss-grid-row buy-row";
            var left = document.createElement("div");
            var wPct = b.seed_pct !== undefined ? b.seed_pct : (b.weight_pct || 25);
            left.innerHTML = "<div class='ss-grid-step'>" + (b.label || b.step || "분할매수") + " · 시드 " + wPct + "%</div>" +
              "<div class='ss-grid-sub'>" + (b.desc || b.note || "지지·눌림 구간 일부 매수") + "</div>";
            var right = document.createElement("div");
            right.className = "ss-grid-price buy";
            var diffTxt = b.diff_pct !== undefined ? " (" + Number(b.diff_pct).toFixed(1) + "%)" : "";
            right.textContent = ssFmtPrice(b.price) + diffTxt;
            row.appendChild(left);
            row.appendChild(right);
            buyList.appendChild(row);
          });
        }

        var sellList = document.getElementById("ssSellGridList");
        if (sellList) {
          sellList.innerHTML = "";
          var sells = Array.isArray(d.sell_levels) ? d.sell_levels : [];
          sells.forEach(function(s) {
            var row = document.createElement("div");
            row.className = "ss-grid-row sell-row";
            var left = document.createElement("div");
            var sPct = s.hold_pct !== undefined ? s.hold_pct : (s.sell_pct || 25);
            left.innerHTML = "<div class='ss-grid-step'>" + (s.label || s.step || "일부매도") + " · 보유량 " + sPct + "%</div>" +
              "<div class='ss-grid-sub'>" + (s.desc || s.note || "저항·과열 구간 일부 익절") + "</div>";
            var right = document.createElement("div");
            right.className = "ss-grid-price sell";
            var diffTxt = s.diff_pct !== undefined ? " (+" + Number(s.diff_pct).toFixed(1) + "%)" : "";
            right.textContent = ssFmtPrice(s.price) + diffTxt;
            row.appendChild(left);
            row.appendChild(right);
            sellList.appendChild(row);
          });
        }
      }

      function ssRenderTfSignal() {
        var detEl = document.getElementById("ssTfDetail");
        var badgeEl = document.getElementById("ssTfSignalBadge");
        if (!detEl) return;
        var tfMap = (ssSwingData && (ssSwingData.intraday_timeframes || ssSwingData.intraday_tf)) ? (ssSwingData.intraday_timeframes || ssSwingData.intraday_tf) : {};
        var info = tfMap[ssSelectedTf + "m"] || tfMap[String(ssSelectedTf)] || tfMap[ssSelectedTf] || null;
        if (!info) {
          detEl.textContent = ssSelectedTf + "분봉 추격 데이터 대기 중입니다.";
          if (badgeEl) badgeEl.textContent = ssSelectedTf + "분봉 대기";
          return;
        }
        var summaryTxt = info.summary || "";
        if (!summaryTxt) {
          var boxTxt = (info.box_low && info.box_high)
            ? ("박스 " + ssFmtPrice(info.box_low) + "~" + ssFmtPrice(info.box_high))
            : "추세 구간";
          summaryTxt = ssSelectedTf + "분봉 · " + boxTxt + " | " + (info.signal_label || "특이 신호 없음");
        }
        detEl.textContent = summaryTxt;
        if (badgeEl) {
          var hasSig = Boolean(info.has_signal || info.has_real_up_signal || (Number(info.up_breakout_count || 0) > 0));
          badgeEl.textContent = hasSig ? (ssSelectedTf + "분 포착!") : (ssSelectedTf + "분 안정");
          badgeEl.className = "ss-pill " + (hasSig ? "sell" : "");
        }
      }

      function ssDrawDailyChart() {
        var canvas = document.getElementById("ssDailyCanvas");
        if (!canvas) return;
        var ctx = canvas.getContext("2d");
        var rect = canvas.getBoundingClientRect();
        var dpr = window.devicePixelRatio || 1;
        canvas.width = Math.max(200, Math.floor(rect.width * dpr));
        canvas.height = Math.max(150, Math.floor(220 * dpr));
        ctx.scale(dpr, dpr);

        var w = rect.width;
        var h = 220;
        ctx.clearRect(0, 0, w, h);

        var sliceMap = { "1Y": 260, "6M": 130, "3M": 65, "1M": 22 };
        var labelMap = { "1Y": "1년", "6M": "6개월", "3M": "3개월", "1M": "1개월" };
        var takeCnt = sliceMap[ssChartPeriod] || 260;
        var periodLabel = labelMap[ssChartPeriod] || "1년";

        var allBars = Array.isArray(ssDailyBars) ? ssDailyBars : [];
        var bars = allBars.slice(-takeCnt);

        var titleEl = document.getElementById("ssChartTitle");
        if (titleEl) titleEl.textContent = "삼성전자 " + periodLabel + " 일봉 차트";

        var cntBadge = document.getElementById("ssDailyCountBadge");
        if (cntBadge) cntBadge.textContent = bars.length + "거래일";

        var hiLbl = document.getElementById("ssHighPeriodLbl");
        var loLbl = document.getElementById("ssLowPeriodLbl");
        if (hiLbl) hiLbl.textContent = periodLabel + " 최고가";
        if (loLbl) loLbl.textContent = periodLabel + " 최저가";

        if (!bars.length) {
          ctx.fillStyle = "#94a3b8";
          ctx.font = "bold 13px 'Malgun Gothic'";
          ctx.fillText("일봉 차트 데이터 로딩 중...", 16, 110);
          return;
        }

        var latestBar = bars[bars.length - 1];
        var refDateEl = document.getElementById("ssChartRefDate");
        var curPxEl = document.getElementById("ssChartCurPrice");
        var livePx = Number((ssSwingData && (ssSwingData.price || ssSwingData.current_price)) || latestBar.close || 0);
        var liveChg = Number((ssSwingData && ssSwingData.change_pct) || 0);
        if (!liveChg && bars.length >= 2) {
          var prevC = Number(bars[bars.length - 2].close || 0);
          if (prevC > 0) liveChg = ((livePx - prevC) / prevC) * 100;
        }
        if (refDateEl) {
          refDateEl.textContent = (ssSwingData && ssSwingData.trade_date) ? ssSwingData.trade_date : (latestBar.date || "-");
        }
        if (curPxEl) {
          var cSign = liveChg > 0 ? "+" : "";
          curPxEl.textContent = ssFmtPrice(livePx) + " (" + cSign + liveChg.toFixed(2) + "%)";
          curPxEl.className = "ss-kv-val " + (liveChg > 0 ? "up" : (0 > liveChg ? "dn" : ""));
        }

        var highs = bars.map(function(b) { return Number(b.high || b.close || 0); });
        var lows = bars.map(function(b) { return Number(b.low || b.close || 0); });
        var maxP = Math.max.apply(null, highs);
        var minP = Math.min.apply(null, lows);
        if (minP >= maxP) maxP = minP + 1;

        var hiEl = document.getElementById("ssHigh1y");
        var loEl = document.getElementById("ssLow1y");
        if (hiEl) hiEl.textContent = ssFmtPrice(maxP);
        if (loEl) loEl.textContent = ssFmtPrice(minP);

        var padL = 8, padR = 62, padT = 14, padB = 18;
        var plotW = Math.max(20, w - padL - padR);
        var plotH = Math.max(20, h - padT - padB);

        function yOf(px) {
          return padT + ((maxP - px) / (maxP - minP)) * plotH;
        }
        function xOf(i) {
          return padL + (i / Math.max(1, bars.length - 1)) * plotW;
        }

        ctx.strokeStyle = "#1e293b";
        ctx.lineWidth = 1;
        for (var g = 0; 3 >= g; g++) {
          var gy = padT + (plotH * g) / 3;
          var gp = maxP - ((maxP - minP) * g) / 3;
          ctx.beginPath();
          ctx.moveTo(padL, gy);
          ctx.lineTo(w - padR, gy);
          ctx.stroke();

          ctx.fillStyle = "#94a3b8";
          ctx.font = "bold 10px 'Malgun Gothic'";
          ctx.fillText(Math.round(gp).toLocaleString(), w - padR + 4, gy + 3);
        }

        ctx.beginPath();
        bars.forEach(function(b, idx) {
          var cx = xOf(idx);
          var cy = yOf(Number(b.close || 0));
          if (idx === 0) ctx.moveTo(cx, cy);
          else ctx.lineTo(cx, cy);
        });
        ctx.strokeStyle = "#38bdf8";
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.fillStyle = "#64748b";
        ctx.font = "10px 'Malgun Gothic'";
        ctx.fillText(bars[0].date || "", padL, h - 4);
        ctx.fillText(bars[bars.length - 1].date || "", Math.max(padL + 70, w - padR - 64), h - 4);
      }

      function ssRenderIndices() {
        var grid = document.getElementById("ssIndicesGrid");
        if (!grid) return;
        grid.innerHTML = "";
        var items = Array.isArray(ssIndicesList) ? ssIndicesList : [];
        items.slice(0, 8).forEach(function(it) {
          var div = document.createElement("div");
          div.className = "ss-kv-item";
          var rNum = Number(it.rate_num || 0);
          var cls = rNum > 0 ? "up" : (0 > rNum ? "dn" : "");
          div.innerHTML = "<div class='ss-kv-lbl'>" + (it.name || "") + "</div>" +
            "<div class='ss-kv-val " + cls + "'>" + (it.price || "-") + " (" + (it.rate || "0.00%") + ")</div>";
          grid.appendChild(div);
        });
      }

      function ssRenderNews() {
        var wrap = document.getElementById("ssNewsList");
        var badge = document.getElementById("ssNewsCountBadge");
        if (!wrap) return;
        var list = Array.isArray(ssNewsList) ? ssNewsList : [];
        if (badge) badge.textContent = list.length + "건";
        wrap.innerHTML = "";
        if (!list.length) {
          wrap.innerHTML = "<div class='ss-action-desc'>수집된 삼성전자·시황 속보가 없습니다.</div>";
          return;
        }
        list.slice(0, 20).forEach(function(n) {
          var item = document.createElement("div");
          item.className = "ss-news-item";
          item.innerHTML = "<div class='ss-news-meta'>" + (n.source || "뉴스") + " · " + (n.time || "") + "</div>" +
            "<div class='ss-news-title'>" + (n.title || "") + "</div>" +
            "<div class='ss-news-sum'>" + (n.summary || "") + "</div>";
          if (n.url) {
            item.onclick = function() { window.open(n.url, "_blank", "noopener"); };
          }
          wrap.appendChild(item);
        });
      }

      function ssRenderReviewAndAiPrompt() {
        var statsEl = document.getElementById("ssReviewStats");
        var noteEl = document.getElementById("ssReviewNote");
        var promptEl = document.getElementById("ssAiPromptBox");

        var r = ssReviewData || {};
        var sm = r.summary || {};
        if (statsEl) {
          statsEl.innerHTML = "";
          var tot = sm.total !== undefined ? sm.total : (r.total_count || 0);
          var win = sm.win !== undefined ? sm.win : (r.win_count || 0);
          var loss = sm.loss !== undefined ? sm.loss : (r.loss_count || 0);
          var rate = sm.winRate !== undefined ? sm.winRate : (r.win_rate || 0);
          var cards = [
            { l: "누적 점검", v: tot + "건" },
            { l: "적중 건수", v: win + "건" },
            { l: "예측 실패", v: loss + "건" },
            { l: "적중률", v: rate + "%" }
          ];
          cards.forEach(function(c) {
            var d = document.createElement("div");
            d.className = "ss-kv-item";
            d.innerHTML = "<div class='ss-kv-lbl'>" + c.l + "</div><div class='ss-kv-val'>" + c.v + "</div>";
            statsEl.appendChild(d);
          });
        }
        if (noteEl) {
          noteEl.textContent = r.briefing || "며칠~수개월 장기 스윙 기준으로 분할 매수/매도 적중 및 실패 원인을 누적 기록합니다.";
        }

        if (promptEl) {
          if (r.ai_share_prompt) {
            promptEl.value = r.ai_share_prompt;
          } else if (ssSwingData) {
            var d = ssSwingData;
            var sup = d.supply || {};
            var fVal = sup.frgn_net !== undefined ? sup.frgn_net : (sup.foreign_net || 0);
            var iVal = sup.orgn_net !== undefined ? sup.orgn_net : (sup.inst_net || 0);
            var lines = [
              "[삼성전자 005930 장기스윙 예측/대응 복기 요청]",
              "- 기준일: " + (d.trade_date || "-") + " / 현재가: " + ssFmtPrice(d.price || d.current_price) + " (" + Number(d.change_pct || 0).toFixed(2) + "%)",
              "- 수급: 외국인 " + ssFmtSignedQty(fVal) + ", 기관 " + ssFmtSignedQty(iVal),
              "- 당시 스윙 판정: " + (d.action_badge || "관망") + " — " + (d.action_desc || ""),
              "- 복기 상황 설명: (예상과 다르게 흘러간 점이나 실제 매수/매도 체결 내역을 적어주세요.)",
              "- 요청사항: 분할 매수·매도 기준선과 수급/분봉 필터를 어떻게 조정할지 제안해 주세요."
            ];
            promptEl.value = lines.join("\n");
          }
        }
      }

      function ssCopyAiPrompt() {
        var box = document.getElementById("ssAiPromptBox");
        if (!box || !box.value.trim()) return;
        var txt = box.value;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(txt).then(function() {
            ssShowToast("AI 복기 멘트가 복사되었습니다.");
          }).catch(function() {
            box.select();
            document.execCommand("copy");
            ssShowToast("AI 복기 멘트가 복사되었습니다.");
          });
        } else {
          box.select();
          document.execCommand("copy");
          ssShowToast("AI 복기 멘트가 복사되었습니다.");
        }
      }

      function ssSyncAll() {
        ssFetchJson(SS_DATA_URLS.swing)
          .then(function(data) {
            ssSwingData = data;
            ssRenderSwing();
            ssRenderReviewAndAiPrompt();
          })
          .catch(function() {});

        ssFetchJson(SS_DATA_URLS.daily1y)
          .then(function(data) {
            var bars = Array.isArray(data) ? data : (Array.isArray(data && data.items) ? data.items : (Array.isArray(data && data.bars) ? data.bars : []));
            ssDailyBars = bars;
            ssDrawDailyChart();
            ssRenderLedger();
          })
          .catch(function() {});

        ssFetchJson(SS_DATA_URLS.indices)
          .then(function(data) {
            var list = Array.isArray(data) ? data : (Array.isArray(data && data.items) ? data.items : (Array.isArray(data && data.indices) ? data.indices : []));
            ssIndicesList = list;
            ssRenderIndices();
          })
          .catch(function() {});

        ssFetchJson(SS_DATA_URLS.news)
          .then(function(data) {
            var list = Array.isArray(data) ? data : (Array.isArray(data && data.items) ? data.items : []);
            ssNewsList = list;
            ssRenderNews();
          })
          .catch(function() {});

        ssFetchJson(SS_DATA_URLS.review)
          .then(function(data) {
            ssReviewData = data;
            ssRenderReviewAndAiPrompt();
          })
          .catch(function() {});
      }

      window.addEventListener("resize", function() {
        ssDrawDailyChart();
      });

      var dtInitEl = document.getElementById("ssTradeDate");
      if (dtInitEl) dtInitEl.value = new Date().toISOString().slice(0, 10);

      ssInitLock();
      ssRenderLedger();
      ssSyncAll();
      setInterval(ssSyncAll, 15000);
    //]]>
    </script>
  </body>
</html>
