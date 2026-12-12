<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE html>
<html b:css='false' b:defaultwidgetversion='2' b:layoutsVersion='3' b:responsive='true' b:templateUrl='indie.xml' b:templateVersion='1.3.3' expr:dir='data:blog.languageDirection' expr:lang='data:blog.locale' xmlns='http://www.w3.org/1999/xhtml' xmlns:b='http://www.google.com/2005/gml/b' xmlns:data='http://www.google.com/2005/gml/data' xmlns:expr='http://www.google.com/2005/gml/expr'>
  <head>
    <meta content='width=device-width, initial-scale=1' name='viewport'/>
    <title><data:view.title.escaped/></title>
    <b:include data='blog' name='all-head-content'/>

    <b:skin version='1.3.3'><![CDATA[
html, body {
  margin: 0 !important;
  padding: 0 !important;
  background: #f8fafc !important;
  color: #111827 !important;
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
  max-width: 1540px !important;
  padding: 6px 12px 24px !important;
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

.gsi-portal, .gsi-portal * {
  box-sizing: border-box;
  font-family: 'Malgun Gothic', -apple-system, BlinkMacSystemFont, sans-serif;
}
.gsi-outer-shell {
  max-width: 1520px;
  margin: 0 auto !important;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  gap: 16px;
  padding: 0 6px 24px !important;
}
.gsi-portal {
  flex: 1;
  min-width: 0;
  max-width: 1260px;
  margin: 0 !important;
  padding: 8px 12px 20px;
  color: #111827;
  background: #ffffff;
  border-radius: 12px;
  box-shadow: 0 8px 30px rgba(15, 23, 42, 0.08);
}

.gsi-top-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 6px 12px 10px !important;
  border-bottom: 1px solid #e5e7eb;
  margin-bottom: 10px !important;
}
.gsi-hero-logo-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  text-decoration: none;
  cursor: pointer;
  transition: transform 0.15s ease;
}
.gsi-hero-logo-link:hover {
  transform: scale(1.015);
}
.gsi-hero-logo-img {
  height: 60px !important;
  width: auto;
  max-width: 100%;
  object-fit: contain;
  border-radius: 8px;
  display: block;
}

.gsi-nav-wrap {
  display: flex;
  justify-content: center;
  margin-bottom: 12px;
}
.gsi-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 999px;
  padding: 5px 12px;
  width: 100%;
  max-width: 1120px;
}
.gsi-nav-btn {
  flex: 1;
  min-width: 110px;
  padding: 8px 12px;
  border-radius: 999px;
  border: none;
  background: transparent;
  color: #1e293b;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s ease;
  white-space: nowrap;
}
.gsi-nav-btn:hover {
  background: linear-gradient(90deg, #db2777 0%, #9333ea 100%);
  color: #ffffff;
  box-shadow: 0 3px 10px rgba(219, 39, 119, 0.25);
}
.gsi-nav-btn.active {
  background: transparent;
  color: #db2777;
  font-weight: 800;
}
.gsi-nav-btn.active:hover {
  background: linear-gradient(90deg, #db2777 0%, #9333ea 100%);
  color: #ffffff;
  box-shadow: 0 3px 10px rgba(219, 39, 119, 0.25);
}

.gsi-section { display: none; }
.gsi-section.active { display: block; }

.gsi-header {
  text-align: center;
  margin-bottom: 14px;
  padding: 14px 16px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
}
.gsi-header h2 {
  font-size: 24px;
  font-weight: 800;
  display: inline-block;
  padding-bottom: 6px;
  border-bottom: 3px solid #db2777;
  color: #111827;
  margin: 0;
}
.gsi-sub {
  margin-top: 6px;
  font-size: 13px;
  color: #4b5563;
  font-weight: 500;
}

.gsi-main-split {
  display: grid;
  grid-template-columns: 0.96fr 1.32fr;
  gap: 14px;
  align-items: stretch;
}
.gsi-main-theme-col,
.gsi-main-news-col {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.gsi-theme-box {
  background: #f8fafc;
  color: #111827;
  border-radius: 12px;
  padding: 12px 14px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
  display: flex;
  flex-direction: column;
  height: 740px;
  min-height: 740px;
  max-height: 740px;
  overflow: hidden;
}
.gsi-theme-top {
  flex-shrink: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-left: 4px solid #db2777;
  border-radius: 8px;
  padding: 9px 14px;
  margin-bottom: 9px;
}
.gsi-theme-top h2 {
  font-size: 16px;
  font-weight: 800;
  color: #be185d;
  margin: 0;
}
.gsi-theme-hint {
  font-size: 11.5px;
  color: #6b7280;
  font-weight: 600;
}

.gsi-treemap {
  flex: 1 1 auto;
  min-height: 0;
  overflow: hidden;
  background: #ffffff;
  padding: 6px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  grid-template-rows: repeat(10, minmax(0, 1fr));
  grid-auto-flow: dense;
  gap: 5px;
}

.gsi-tile {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  cursor: pointer;
  padding: 5px 6px;
  border-radius: 5px;
  transition: filter 0.15s ease, transform 0.1s ease;
  user-select: none;
  overflow: hidden;
  word-break: keep-all;
  min-height: 0;
}
.gsi-tile:hover { filter: brightness(0.94); transform: scale(0.99); }
.gsi-tile .gsi-t-name { font-weight: 700; line-height: 1.25; color: #111827; }
.gsi-tile .gsi-t-pct { font-weight: 800; line-height: 1.2; color: #111827; }

.gsi-tile.tier-xl { grid-column: span 3; grid-row: span 3; padding: 8px; }
.gsi-tile.tier-xl .gsi-t-name { font-size: 16px; }
.gsi-tile.tier-xl .gsi-t-pct { font-size: 23px; margin-top: 5px; }

.gsi-tile.tier-lg { grid-column: span 3; grid-row: span 2; padding: 7px; }
.gsi-tile.tier-lg .gsi-t-name { font-size: 14px; }
.gsi-tile.tier-lg .gsi-t-pct { font-size: 18px; margin-top: 4px; }

.gsi-tile.tier-md { grid-column: span 2; grid-row: span 2; padding: 6px; }
.gsi-tile.tier-md .gsi-t-name { font-size: 13px; }
.gsi-tile.tier-md .gsi-t-pct { font-size: 15px; margin-top: 3px; }

.gsi-tile.tier-sm { grid-column: span 2; grid-row: span 1; padding: 4px 5px; }
.gsi-tile.tier-sm .gsi-t-name { font-size: 11.5px; }
.gsi-tile.tier-sm .gsi-t-pct { font-size: 12.5px; margin-top: 1px; }

.gsi-tile.tier-neg { grid-column: span 1; grid-row: span 1; padding: 2px 3px; }
.gsi-tile.tier-neg .gsi-t-name { font-size: 10.5px; font-weight: 600; }
.gsi-tile.tier-neg .gsi-t-pct { font-size: 11px; margin-top: 1px; }

.gsi-news-box {
  margin-top: 0;
  background: #f8fafc;
  color: #111827;
  border-radius: 12px;
  padding: 12px 14px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
  display: flex;
  flex-direction: column;
  height: 740px;
  min-height: 740px;
  max-height: 740px;
  overflow: hidden;
}
.gsi-news-top {
  flex-shrink: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-left: 4px solid #db2777;
  border-radius: 8px;
  padding: 9px 14px;
  margin-bottom: 9px;
}
.gsi-news-top h2 {
  font-size: 16px;
  font-weight: 800;
  color: #be185d;
  margin: 0;
}
.gsi-controls {
  flex-shrink: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px 10px;
  margin-bottom: 9px;
}
.gsi-search {
  flex: 1;
  min-width: 140px;
  background: #f9fafb;
  border: 1px solid #d1d5db;
  color: #111827;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 12.5px;
  outline: none;
}
.gsi-search:focus { border-color: #db2777; background: #ffffff; }
.gsi-fbtn {
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  color: #374151;
  padding: 5px 11px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s ease;
}
.gsi-fbtn:hover { background: #fce7f3; border-color: #f472b6; color: #be185d; }
.gsi-fbtn.active { background: linear-gradient(90deg, #db2777 0%, #9333ea 100%); border-color: transparent; color: #ffffff; }
.gsi-rbtn {
  background: #1e293b;
  border: none;
  color: #ffffff;
  padding: 5px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}
.gsi-rbtn:hover { background: #0f172a; }
.gsi-news-list {
  flex: 1 1 auto;
  min-height: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.gsi-news-empty {
  flex: 1 1 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
  padding: 24px 16px;
  text-align: center;
  color: #6b7280;
  font-size: 13px;
  font-weight: 600;
  line-height: 1.6;
}
.gsi-news-card {
  flex-shrink: 0;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 10px 14px;
  cursor: pointer;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
.gsi-news-card:hover { border-color: #db2777; box-shadow: 0 4px 12px rgba(219, 39, 119, 0.08); }
.gsi-card-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 4px; font-size: 12px; }
.gsi-tag {
  background: #fdf2f8;
  color: #be185d;
  border: 1px solid #fbcfe8;
  padding: 2px 7px;
  border-radius: 4px;
  font-weight: 700;
}
.gsi-tag.theme { background: #eff6ff; color: #1d4ed8; border-color: #bfdbfe; }
.gsi-card-title {
  font-size: 14px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 3px;
  line-height: 1.35;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.gsi-card-sum {
  font-size: 12px;
  color: #4b5563;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.gsi-pagination {
  flex-shrink: 0;
  min-height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  margin-top: auto;
  padding-top: 8px;
  flex-wrap: wrap;
}
.gsi-page-btn {
  min-width: 30px;
  height: 26px;
  padding: 0 8px;
  border-radius: 6px;
  border: 1px solid #d1d5db;
  background: #ffffff;
  color: #374151;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}
.gsi-page-btn:hover:not(:disabled) { border-color: #db2777; color: #be185d; background: #fdf2f8; }
.gsi-page-btn.active { background: linear-gradient(90deg, #db2777 0%, #9333ea 100%); border-color: transparent; color: #ffffff; }
.gsi-page-btn:disabled { opacity: 0.4; cursor: default; }
.gsi-page-info { font-size: 11.5px; color: #6b7280; margin-left: 5px; font-weight: 600; }

/* 오늘의 추천종목 전용 스타일 */
.gsi-picks-shell {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 14px 16px;
}
.gsi-picks-top-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-left: 4px solid #db2777;
  border-radius: 8px;
  padding: 11px 15px;
  margin-bottom: 10px;
}
.gsi-picks-top-bar h2 {
  font-size: 18px;
  font-weight: 800;
  color: #be185d;
  margin: 0;
}
.gsi-market-temp-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  background: linear-gradient(90deg, #fdf2f8 0%, #f5f3ff 100%);
  border: 1px solid #fbcfe8;
  border-radius: 8px;
  padding: 10px 14px;
  margin-bottom: 10px;
  font-size: 12.5px;
}
.gsi-temp-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 10px;
  border-radius: 999px;
  font-weight: 800;
  font-size: 12px;
  background: #be185d;
  color: #ffffff;
}
.gsi-picks-filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px 12px;
  margin-bottom: 12px;
}
.gsi-picks-filter-group {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.gsi-pfilter-btn {
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  color: #374151;
  padding: 5px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s ease;
}
.gsi-pfilter-btn:hover { background: #fce7f3; border-color: #f472b6; color: #be185d; }
.gsi-pfilter-btn.active { background: linear-gradient(90deg, #db2777 0%, #9333ea 100%); border-color: transparent; color: #ffffff; }

.gsi-picks-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
@media (max-width: 960px) {
  .gsi-picks-grid { grid-template-columns: 1fr; }
}
.gsi-pick-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 14px 16px;
  box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: border-color 0.15s ease, transform 0.12s ease;
}
.gsi-pick-card:hover {
  border-color: #db2777;
  transform: translateY(-1px);
}
.gsi-pick-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f1f5f9;
}
.gsi-pick-title-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.gsi-pick-name {
  font-size: 16px;
  font-weight: 800;
  color: #111827;
}
.gsi-grade-pill {
  font-size: 11.5px;
  font-weight: 800;
  padding: 3px 9px;
  border-radius: 999px;
}
.gsi-grade-pill.grade-a { background: #ecfdf5; color: #047857; border: 1px solid #6ee7b7; }
.gsi-grade-pill.grade-b { background: #eff6ff; color: #1d4ed8; border: 1px solid #93c5fd; }
.gsi-grade-pill.grade-c { background: #fefce8; color: #a16207; border: 1px solid #fde047; }
.gsi-grade-pill.grade-d { background: #fef2f2; color: #b91c1c; border: 1px solid #fca5a5; }

.gsi-pick-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  border-radius: 7px;
  padding: 8px 10px;
}
.gsi-metric-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.gsi-metric-lbl {
  font-size: 11px;
  color: #6b7280;
  font-weight: 600;
}
.gsi-metric-val {
  font-size: 12.5px;
  font-weight: 800;
  color: #111827;
}
.gsi-pick-point {
  font-size: 12.5px;
  line-height: 1.5;
  padding: 6px 9px;
  border-radius: 6px;
}
.gsi-pick-point.pro {
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  color: #166534;
  font-weight: 600;
}
.gsi-pick-point.con {
  background: #fffbeb;
  border: 1px solid #fde68a;
  color: #92400e;
  font-weight: 600;
}
.gsi-scenario-box {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
  padding-top: 4px;
}
.gsi-scen-item {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 6px 8px;
  text-align: center;
}
.gsi-scen-lbl {
  font-size: 10.5px;
  font-weight: 700;
  color: #6b7280;
  margin-bottom: 2px;
}
.gsi-scen-val {
  font-size: 12px;
  font-weight: 800;
  color: #111827;
}
.gsi-scen-val.buy { color: #047857; }
.gsi-scen-val.target { color: #dc2626; }
.gsi-scen-val.stop { color: #2563eb; }

.gsi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 16px; }
.gsi-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
}
.gsi-badge {
  display: inline-block;
  background: #fdf2f8;
  color: #be185d;
  font-weight: 700;
  font-size: 12px;
  padding: 3px 10px;
  border-radius: 999px;
  margin-bottom: 10px;
}
.gsi-card h3 { font-size: 18px; font-weight: 800; margin-bottom: 8px; color: #111827; }
.gsi-card p { font-size: 14px; color: #4b5563; line-height: 1.6; margin-bottom: 10px; }

.gsi-modal-bg {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.58);
  align-items: center;
  justify-content: center;
  z-index: 99999;
  padding: 16px;
}
.gsi-modal-bg.open { display: flex; }
.gsi-modal-box {
  background: #ffffff;
  width: 100%;
  max-width: 1080px;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid #cbd5e1;
  box-shadow: 0 20px 45px rgba(0, 0, 0, 0.28);
}
.gsi-modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 18px;
  border-bottom: 1px solid #e2e8f0;
  background: #f8fafc;
}
.gsi-modal-head h3 { font-size: 19px; font-weight: 800; color: #111827; margin: 0; }
.gsi-close-btn {
  padding: 6px 14px;
  font-size: 13px;
  font-weight: 700;
  border: 1px solid #9ca3af;
  background: #ffffff;
  color: #111827;
  border-radius: 6px;
  cursor: pointer;
}
.gsi-table-wrap { overflow-x: auto; overflow-y: auto; max-height: 58vh; border-top: 1px solid #e2e8f0; }
.gsi-table-wrap thead th { position: sticky; top: 0; z-index: 2; }
.gsi-modal-box table { width: 100%; border-collapse: collapse; font-size: 13px; }
.gsi-modal-box th {
  background: #f1f5f9;
  color: #1e293b;
  font-weight: 700;
  padding: 10px 12px;
  border-bottom: 2px solid #cbd5e1;
  white-space: nowrap;
}
.gsi-modal-box th:first-child, .gsi-modal-box td:first-child { text-align: left; }
.gsi-modal-box th:not(:first-child), .gsi-modal-box td:not(:first-child) { text-align: right; }
.gsi-modal-box td { padding: 9px 12px; border-bottom: 1px solid #e2e8f0; white-space: nowrap; color: #111827; }
.gsi-up { color: #dc2626 !important; font-weight: 700; }
.gsi-dn { color: #2563eb !important; font-weight: 700; }
.gsi-detail-body { padding: 20px; font-size: 14px; line-height: 1.7; color: #1f2937; white-space: pre-line; }

.gsi-portal, .gsi-portal *:not(input):not(textarea) {
  -webkit-user-select: none;
  -moz-user-select: none;
  -ms-user-select: none;
  user-select: none;
  -webkit-touch-callout: none;
}

@media (max-width: 1024px) {
  .gsi-main-split { grid-template-columns: 1fr; }
  .gsi-news-box { height: auto !important; min-height: 460px !important; max-height: none !important; }
  .gsi-theme-box { height: auto !important; min-height: 520px !important; max-height: none !important; }
  .gsi-treemap { grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: auto; overflow-y: auto; }
}

.gsi-side-rail {
  width: 224px;
  flex-shrink: 0;
  position: sticky;
  top: 6px;
  margin-top: 0 !important;
  background: #ffffff;
  color: #111827;
  border-radius: 12px;
  padding: 12px 13px;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
  border: 1px solid #e2e8f0;
  -webkit-user-select: none;
  user-select: none;
}
.gsi-rail-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 8px;
  margin-bottom: 8px;
  border-bottom: 2px solid #db2777;
}
.gsi-rail-head span { font-size: 13px; font-weight: 800; color: #111827; letter-spacing: -0.2px; }
#gsiIndexList { display: flex; flex-direction: column; gap: 6px; }
.gsi-idx-item {
  padding: 7px 9px;
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}
.gsi-idx-name {
  font-size: 11px;
  font-weight: 700;
  color: #4b5563;
  margin-bottom: 2px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.gsi-idx-val { font-size: 15px; font-weight: 800; color: #111827; line-height: 1.2; letter-spacing: -0.3px; }
.gsi-idx-chg { font-size: 11px; font-weight: 700; margin-top: 2px; }
.gsi-idx-chg.up { color: #dc2626; }
.gsi-idx-chg.dn { color: #2563eb; }
.gsi-idx-chg.flat { color: #6b7280; }
.gsi-rail-sub-box {
  margin-top: 10px;
  padding: 9px 10px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
}
.gsi-rail-sub-title {
  font-size: 11.5px;
  font-weight: 800;
  color: #be185d;
  margin-bottom: 6px;
  padding-bottom: 4px;
  border-bottom: 1px solid #e5e7eb;
}
.gsi-flow-row {
  display: flex;
  justify-content: space-between;
  font-size: 11.5px;
  font-weight: 600;
  padding: 3px 0;
  color: #374151;
}
.gsi-flow-row b.up { color: #dc2626; font-weight: 800; }
.gsi-flow-row b.dn { color: #2563eb; font-weight: 800; }
@media (max-width: 1180px) {
  .gsi-outer-shell { flex-direction: column; }
  .gsi-side-rail { width: 100%; position: static; }
  #gsiIndexList { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; }
}

.gsi-stock-cell { display: inline-flex; align-items: center; gap: 8px; }
.gsi-stock-title { font-weight: 700; color: #111827; }
.gsi-code-copy-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 8px;
  border-radius: 5px;
  border: 1px solid #f472b6;
  background: #fdf2f8;
  color: #be185d;
  font-size: 11.5px;
  font-weight: 800;
  font-family: 'Consolas', 'Malgun Gothic', monospace;
  cursor: pointer;
  transition: all 0.12s ease;
}
.gsi-code-copy-btn:hover {
  background: linear-gradient(90deg, #db2777 0%, #9333ea 100%);
  border-color: transparent;
  color: #ffffff;
}
.gsi-code-copy-btn.sm { padding: 1px 7px; font-size: 11px; }
.gsi-copy-toast {
  position: fixed;
  bottom: 26px;
  left: 50%;
  transform: translateX(-50%) translateY(16px);
  background: #1e293b;
  color: #ffffff;
  border: 1px solid #f472b6;
  padding: 10px 18px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.28);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.18s ease, transform 0.18s ease;
  z-index: 999999;
}
.gsi-copy-toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

.gsi-status-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  font-weight: 800;
  padding: 2px 9px;
  border-radius: 999px;
  letter-spacing: -0.2px;
  transition: all 0.2s ease;
}
.gsi-status-pill::before {
  content: "";
  width: 7px;
  height: 7px;
  border-radius: 50%;
  display: inline-block;
}
.gsi-status-pill.live { background: #ecfdf5; color: #047857; border: 1px solid #6ee7b7; }
.gsi-status-pill.live::before { background: #10b981; box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.25); }
.gsi-status-pill.offline { background: #fef2f2; color: #dc2626; border: 1px solid #fca5a5; }
.gsi-status-pill.offline::before { background: #ef4444; }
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
    <div class='page'>
      <div class='page_body'>
        <div class='centered'>
          <main class='centered-bottom' id='main' role='main' tabindex='-1'>
            <b:section class='main' id='page_body' name='Page Body' showaddelement='true'/>

            <div class='gsi-outer-shell' id='gsiOuterShell'>
              <div class='gsi-portal' id='gsiPortal'>
                <div class='gsi-top-bar'>
                  <a class='gsi-hero-logo-link' href='https://goldstockinfo.blogspot.com/' onclick='if(typeof gsiSwitchTabById===&quot;function&quot;){gsiSwitchTabById(&quot;gsi-sec-main&quot;);return false;}' title='골드주식정보 홈으로'>
                    <img alt='골드주식정보' class='gsi-hero-logo-img' src='https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiDIhGGfKP0Z4QgcnCa2pt8PBPdb7_S12H0QWxYglAFpODm9-fj5VfCGTjHMV-RzVzxL80ZKtwl65LAdaUa-ANtCH_Wbw6Z-81kYbr-9S9JJDAIhSW4Oi9CeTndsmuEPp9-G_lUPVy_CwMFrNnWqYADBeS4MHPtoFKVDp77RhUYT5dpvv2gyZ17xwmH_Go/s708/%EA%B3%A8%EB%93%9C%EC%A3%BC%EC%8B%9D%EC%A0%95%EB%B3%B4%20%EB%A1%9C%EA%B3%A0.png'/>
                  </a>
                </div>

                <div class='gsi-nav-wrap'>
                  <nav class='gsi-nav'>
                    <button class='gsi-nav-btn active' onclick='gsiSwitchTab(&quot;gsi-sec-main&quot;, this)' type='button'>홈</button>
                    <button class='gsi-nav-btn' onclick='gsiSwitchTab(&quot;gsi-sec-program&quot;, this)' type='button'>프로그램</button>
                    <button class='gsi-nav-btn' onclick='gsiSwitchTab(&quot;gsi-sec-picks&quot;, this)' type='button'>추천종목</button>
                    <button class='gsi-nav-btn' onclick='gsiSwitchTab(&quot;gsi-sec-guide&quot;, this)' type='button'>이용방법</button>
                    <button class='gsi-nav-btn' onclick='gsiSwitchTab(&quot;gsi-sec-support&quot;, this)' type='button'>고객센터</button>
                  </nav>
                </div>

                <section class='gsi-section active' id='gsi-sec-main'>
                  <div class='gsi-main-split'>
                    <div class='gsi-main-news-col'>
                      <div class='gsi-news-box' id='gsiNewsBox'>
                        <div class='gsi-news-top'>
                          <h2>실시간 뉴스 검색 &#183; 속보</h2>
                          <span class='gsi-status-pill offline' id='gsiNewsSyncBadge' title='외부 JSON 데이터 연동 상태'>미연동</span>
                        </div>
                        <div class='gsi-controls'>
                          <input class='gsi-search' id='gsiSearchInput' placeholder='종목명, 테마, 키워드 검색 (예: 항공, 로봇, AI)...' type='text'/>
                          <button class='gsi-fbtn active' onclick='gsiSetCat(&quot;테마&quot;)' type='button'>테마</button>
                          <button class='gsi-fbtn' onclick='gsiSetCat(&quot;속보&quot;)' type='button'>속보</button>
                          <button class='gsi-rbtn' onclick='gsiRefreshNews()' type='button'>새로고침</button>
                        </div>
                        <div class='gsi-news-list' id='gsiNewsList'/>
                        <div class='gsi-pagination' id='gsiNewsPagination'/>
                      </div>
                    </div>

                    <div class='gsi-main-theme-col'>
                      <div class='gsi-theme-box' id='gsiThemeBox'>
                        <div class='gsi-theme-top'>
                          <div style='display:flex;align-items:center;gap:8px;flex-wrap:wrap;'>
                            <h2>실시간 강세 테마</h2>
                            <span class='gsi-status-pill offline' id='gsiThemeSyncBadge' title='외부 JSON 데이터 연동 상태'>미연동</span>
                          </div>
                          <span class='gsi-theme-hint'>타일 클릭 시 구성종목 시세</span>
                        </div>
                        <div class='gsi-treemap' id='gsiTreemap'/>
                      </div>
                    </div>
                  </div>
                </section>

                <section class='gsi-section' id='gsi-sec-program'>
                  <div class='gsi-header'>
                    <h2>자동매매 &#183; 스캐너 프로그램</h2>
                    <div class='gsi-sub'>골드주식정보에서 다루는 시장 포착 및 전략 도구 안내</div>
                  </div>
                  <div class='gsi-grid'>
                    <div class='gsi-card'>
                      <span class='gsi-badge'>국내주식 테마&#183;속보</span>
                      <h3>강세 테마 &amp; 속보 모니터링</h3>
                      <p>당일 자금이 쏠리는 섹터와 관련 뉴스를 한눈에 확인해 주도주와 후발주를 구분합니다.</p>
                    </div>
                    <div class='gsi-card'>
                      <span class='gsi-badge'>단타&#183;스윙 전략</span>
                      <h3>종목&#183;키워드 빠른 검색</h3>
                      <p>장중 이슈가 뜨는 종목과 테마를 즉시 검색해 단발성 재료인지 연속 수급인지 점검합니다.</p>
                    </div>
                  </div>
                </section>

                <section class='gsi-section' id='gsi-sec-picks'>
                  <div class='gsi-picks-shell'>
                    <div class='gsi-picks-top-bar'>
                      <div style='display:flex;align-items:center;gap:10px;flex-wrap:wrap;'>
                        <h2>오늘의 추천종목 (대장주 눌림목 &#183; 호재 재료)</h2>
                        <span class='gsi-status-pill offline' id='gsiPicksSyncBadge' title='추천종목 JSON 연동 상태'>연동 대기</span>
                      </div>
                      <span class='gsi-theme-hint' id='gsiPicksUpdatedAt'>기준: 장대양봉+거래대금 · 섹터 대장주 · 5/20일선 눌림목</span>
                    </div>

                    <div class='gsi-market-temp-bar'>
                      <div style='display:flex;align-items:center;gap:8px;flex-wrap:wrap;'>
                        <span class='gsi-temp-badge' id='gsiMarketTempBadge'>시장온도 분석중</span>
                        <span id='gsiMarketTempDesc' style='color:#374151;font-weight:700;'>KOSPI·KOSDAQ 추세 및 VIX 변동성을 기준으로 분할 매수 전략을 산출합니다.</span>
                      </div>
                      <span style='font-size:11.5px;color:#be185d;font-weight:800;'>※ 매수 전 손절선과 분할 대응 시나리오를 반드시 확인하세요</span>
                    </div>

                    <div class='gsi-picks-filter-bar'>
                      <div class='gsi-picks-filter-group'>
                        <button class='gsi-pfilter-btn active' onclick='gsiSetPickFilter(&quot;전체&quot;, this)' type='button'>전체</button>
                        <button class='gsi-pfilter-btn' onclick='gsiSetPickFilter(&quot;A등급&quot;, this)' type='button'>A등급 · 우선매수</button>
                        <button class='gsi-pfilter-btn' onclick='gsiSetPickFilter(&quot;눌림목&quot;, this)' type='button'>건전한 눌림목</button>
                        <button class='gsi-pfilter-btn' onclick='gsiSetPickFilter(&quot;재료보유&quot;, this)' type='button'>직접 호재 보유</button>
                      </div>
                      <button class='gsi-rbtn' onclick='gsiSyncLiveData()' type='button'>추천종목 새로고침</button>
                    </div>

                    <div class='gsi-picks-grid' id='gsiPicksGrid'/>
                  </div>
                </section>

                <section class='gsi-section' id='gsi-sec-guide'>
                  <div class='gsi-header'>
                    <h2>이용방법</h2>
                    <div class='gsi-sub'>골드주식정보 대시보드 활용 순서</div>
                  </div>
                  <div class='gsi-grid'>
                    <div class='gsi-card'>
                      <span class='gsi-badge'>1단계</span>
                      <h3>강세 테마 타일 확인</h3>
                      <p>강세 테마 타일을 클릭해 해당 섹터의 대장주와 거래대금, 매수/매도호가를 확인합니다.</p>
                    </div>
                    <div class='gsi-card'>
                      <span class='gsi-badge'>2단계</span>
                      <h3>뉴스 검색창으로 재료 확인</h3>
                      <p>검색창에 종목명이나 키워드를 입력해 상승 이유와 관련 수급 뉴스를 바로 조회합니다.</p>
                    </div>
                    <div class='gsi-card'>
                      <span class='gsi-badge'>3단계</span>
                      <h3>오늘의 추천종목 시나리오 점검</h3>
                      <p>추천종목 탭에서 대장주 눌림목 구간과 분할 매수·목표가·손절선을 확인하고 코드를 복사합니다.</p>
                    </div>
                  </div>
                </section>

                <section class='gsi-section' id='gsi-sec-support'>
                  <div class='gsi-header'>
                    <h2>고객센터</h2>
                    <div class='gsi-sub'>골드주식정보 공지 및 문의 안내</div>
                  </div>
                  <div class='gsi-grid'>
                    <div class='gsi-card'>
                      <span class='gsi-badge'>공지</span>
                      <h3>골드주식정보 통합 대시보드 운영</h3>
                      <p>테마 HTML 단일 구조로 실시간 강세 테마&#183;뉴스 검색&#183;추천종목&#183;지수 패널이 통합되었습니다.</p>
                    </div>
                  </div>
                </section>

                <div class='gsi-modal-bg' id='gsiThemeModal' onclick='if(event.target===this) gsiCloseModal(&quot;gsiThemeModal&quot;)'>
                  <div class='gsi-modal-box'>
                    <div class='gsi-modal-head'>
                      <h3 id='gsiThemeModalTitle'>테마명</h3>
                      <button class='gsi-close-btn' onclick='gsiCloseModal(&quot;gsiThemeModal&quot;)' type='button'>닫기</button>
                    </div>
                    <div class='gsi-table-wrap'>
                      <table>
                        <thead>
                          <tr>
                            <th>종목명</th>
                            <th>현재가</th>
                            <th>전일비</th>
                            <th>등락률</th>
                            <th>매수호가</th>
                            <th>매도호가</th>
                            <th>거래량</th>
                            <th>거래대금</th>
                            <th>전일거래량</th>
                          </tr>
                        </thead>
                        <tbody id='gsiThemeModalBody'/>
                      </table>
                    </div>
                  </div>
                </div>

                <div class='gsi-modal-bg' id='gsiNewsModal' onclick='if(event.target===this) gsiCloseModal(&quot;gsiNewsModal&quot;)'>
                  <div class='gsi-modal-box' style='max-width: 720px;'>
                    <div class='gsi-modal-head'>
                      <h3 id='gsiNewsModalTitle'>뉴스 제목</h3>
                      <button class='gsi-close-btn' onclick='gsiCloseModal(&quot;gsiNewsModal&quot;)' type='button'>닫기</button>
                    </div>
                    <div class='gsi-detail-body' id='gsiNewsModalBody'/>
                  </div>
                </div>
              </div>

              <aside aria-label='주요 시장 지수' class='gsi-side-rail' id='gsiSideRail'>
                <div class='gsi-rail-head'>
                  <span>주요 시장 지수</span>
                  <span class='gsi-status-pill offline' id='gsiRailSyncBadge' title='외부 JSON 데이터 연동 상태'>미연동</span>
                </div>
                <div id='gsiIndexList'/>
                <div class='gsi-rail-sub-box'>
                  <div class='gsi-rail-sub-title'>코스피 투자자 수급 (억)</div>
                  <div class='gsi-flow-row'><span>외국인</span><b class='dn' id='gsiFlowForeign'>-4,820</b></div>
                  <div class='gsi-flow-row'><span>기관</span><b class='dn' id='gsiFlowInst'>-2,150</b></div>
                  <div class='gsi-flow-row'><span>개인</span><b class='up' id='gsiFlowRetail'>+6,740</b></div>
                </div>
              </aside>
            </div>

            <script type='text/javascript'>
            //<![CDATA[
              var GSI_THEMES = {};
              var GSI_NEWS = [];
              var GSI_INDICES = [];
              var GSI_PICKS = [];
              var gsiActiveCat = "테마";
              var gsiActivePickFilter = "전체";
              var gsiSearchQuery = "";
              var gsiNewsPage = 1;
              var GSI_NEWS_PER_PAGE = 5;
              var GSI_LOCKED_PANEL_HEIGHT = 740;

              var GSI_NON_CATALYST_PATTERNS = [
                "한밤의 증시포차", "증시포차", "FOMC 대기", "숨죽인", "순환매", "대응전략",
                "마감체크", "개장체크", "장중체크", "명명식", "인도 마무리", "인도를 마무리",
                "특별감사", "이해상충", "내부통제", "주주서한", "고점론"
              ];
              var GSI_CATALYST_KEYWORDS = [
                "수주", "공급계약", "계약", "체결", "단독", "특징주", "임상", "승인", "허가",
                "흑자전환", "사상최대", "최대실적", "호실적", "어닝서프라이즈", "잠정실적",
                "인수", "합병", "지분투자", "개발성공", "상용화", "MOU", "국책과제",
                "상한가", "급등", "신고가", "자사주", "장내매수", "무상증자",
                "유상증자", "감자", "상장폐지", "관리종목", "거래정지", "횡령", "배임",
                "적자전환", "영업손실", "파산", "회생", "불성실공시", "전환사채", "급락", "하한가",
                "테마", "관련주", "수혜주", "대장주", "강세", "상승세", "부각"
              ];
              var GSI_ORG_SUFFIXES = [
                "연구원", "회계법인", "법무법인", "특허법인", "세무법인", "공사", "공단",
                "협회", "위원회", "진흥원", "재단", "학회", "신문", "방송", "뉴스",
                "미디어", "경제", "일보", "증권", "자산운용", "인베스트먼트", "은행", "저축은행"
              ];

              function gsiAllTrue(arr) {
                for (var i = 0; arr.length > i; i++) {
                  if (!arr[i]) return false;
                }
                return true;
              }

              function gsiCleanDisplayText(rawStr) {
                var ta = document.createElement("textarea");
                ta.innerHTML = String(rawStr || "");
                return ta.value
                  .replace(/\s+/g, " ")
                  .trim();
              }

              function gsiHasValidStockName(item) {
                if (!item) return false;
                if (typeof item !== "object") return false;
                if (Array.isArray(item.picks)) {
                  var validPicks = item.picks.filter(function(p) {
                    if (!p) return false;
                    var nm = gsiCleanDisplayText(p.name);
                    if (2 > nm.length) return false;
                    return !GSI_ORG_SUFFIXES.some(function(suf) { return nm.endsWith(suf); });
                  });
                  if (validPicks.length > 0) return true;
                }
                var st = gsiCleanDisplayText(item.stock);
                if (2 > st.length) return false;
                if (st === "-") return false;
                if (st === "없음") return false;
                return !GSI_ORG_SUFFIXES.some(function(suf) {
                  if (st.startsWith(suf)) return true;
                  return st.endsWith(suf);
                });
              }

              function gsiIsValidThemeNews(item) {
                if (!item) return false;
                if (String(item.category || "").trim() === "테마") return true;
                if (!gsiHasValidStockName(item)) return false;
                var fullTxt = gsiCleanDisplayText((item.title || "") + " " + (item.summary || ""));
                if (!fullTxt) return false;
                if (GSI_NON_CATALYST_PATTERNS.some(function(pat) { return fullTxt.indexOf(pat) !== -1; })) return false;
                return GSI_CATALYST_KEYWORDS.some(function(kw) { return fullTxt.indexOf(kw) !== -1; });
              }

              function gsiSyncThemeBoxBottom() {
                var newsBox = document.getElementById("gsiNewsBox");
                var themeBox = document.getElementById("gsiThemeBox");
                if (!newsBox) return;
                if (!themeBox) return;
                if (1024 >= window.innerWidth) {
                  newsBox.style.height = "";
                  newsBox.style.minHeight = "";
                  newsBox.style.maxHeight = "";
                  themeBox.style.height = "";
                  themeBox.style.maxHeight = "";
                  themeBox.style.minHeight = "";
                  return;
                }
                var fixedH = GSI_LOCKED_PANEL_HEIGHT + "px";
                newsBox.style.height = fixedH;
                newsBox.style.minHeight = fixedH;
                newsBox.style.maxHeight = fixedH;
                themeBox.style.height = fixedH;
                themeBox.style.minHeight = fixedH;
                themeBox.style.maxHeight = fixedH;
              }

              function gsiSwitchTabById(secId) {
                var idxMap = {
                  "gsi-sec-main": 0,
                  "gsi-sec-program": 1,
                  "gsi-sec-picks": 2,
                  "gsi-sec-guide": 3,
                  "gsi-sec-support": 4
                };
                var btns = document.querySelectorAll(".gsi-nav-btn");
                gsiSwitchTab(secId, btns[idxMap[secId] || 0]);
              }

              function gsiSwitchTab(secId, btnEl) {
                document.querySelectorAll(".gsi-section").forEach(function(s) { s.classList.remove("active"); });
                document.querySelectorAll(".gsi-nav-btn").forEach(function(b) { b.classList.remove("active"); });
                var sec = document.getElementById(secId);
                if (sec) sec.classList.add("active");
                if (btnEl) btnEl.classList.add("active");
                if (secId === "gsi-sec-main") {
                  requestAnimationFrame(gsiSyncThemeBoxBottom);
                } else if (secId === "gsi-sec-picks") {
                  gsiRenderPicks();
                }
              }

              function gsiTileColor(chg) {
                var val = Number(chg || 0);
                if (val >= 2.5) return "#eb8c62";
                if (val >= 1.2) return "#f19e74";
                if (val >= 0.6) return "#f5b086";
                if (val >= 0.2) return "#f8c79b";
                if (val > 0.0) return "#f9dcb4";
                if (val === 0.0) return "#e2e8f0";
                if (val >= -0.35) return "#c7d8d2";
                return "#b4cbc4";
              }

              var GSI_TREEMAP_TIERS = [
                "tier-xl",
                "tier-lg", "tier-lg",
                "tier-md", "tier-md", "tier-md", "tier-md", "tier-md", "tier-md",
                "tier-sm", "tier-sm", "tier-sm", "tier-sm",
                "tier-neg", "tier-neg", "tier-neg", "tier-neg", "tier-neg", "tier-neg", "tier-neg"
              ];

              function gsiMakeTile(name, tierClass) {
                var item = GSI_THEMES[name];
                var div = document.createElement("div");
                var chg = Number((item ? item.chg : 0) || 0);
                var cls = tierClass || "tier-neg";
                var cleanName = gsiCleanDisplayText(name);
                div.className = "gsi-tile " + cls;
                div.style.backgroundColor = gsiTileColor(chg);
                var sign = chg > 0 ? "+" : "";

                var nameEl = document.createElement("div");
                nameEl.className = "gsi-t-name";
                nameEl.textContent = cleanName;

                var pctEl = document.createElement("div");
                pctEl.className = "gsi-t-pct";
                pctEl.textContent = sign + chg.toFixed(2) + "%";

                div.appendChild(nameEl);
                div.appendChild(pctEl);
                div.onclick = function() { gsiOpenThemeModal(name); };
                return div;
              }

              function gsiBuildTreemap() {
                var root = document.getElementById("gsiTreemap");
                if (!root) return;
                root.innerHTML = "";
                var entries = Object.entries(GSI_THEMES || {}).sort(function(a, b) {
                  var bVal = Number((b[1] ? b[1].chg : 0) || 0);
                  var aVal = Number((a[1] ? a[1].chg : 0) || 0);
                  return bVal - aVal;
                });
                var maxCount = GSI_TREEMAP_TIERS.length;
                entries.slice(0, maxCount).forEach(function(pair, idx) {
                  var tName = pair[0];
                  var tierCls = GSI_TREEMAP_TIERS[idx] || "tier-neg";
                  root.appendChild(gsiMakeTile(tName, tierCls));
                });
                requestAnimationFrame(gsiSyncThemeBoxBottom);
              }

              function gsiNormalizeStockRow(s) {
                if (Array.isArray(s)) {
                  return [
                    s[0] || "",
                    Number(s[1] || 0),
                    Number(s[2] || 0),
                    Number(s[3] || 0),
                    Number(s[4] || 0),
                    Number(s[5] || 0),
                    Number(s[6] || 0),
                    Number(s[7] || 0),
                    Number(s[8] || 0),
                    String(s[9] || "")
                  ];
                }
                if (s && typeof s === "object") {
                  return [
                    s.name || s.stk_nm || s.stockName || "",
                    Number(s.cur || s.cur_prc || s.price || 0),
                    Number(s.diff || s.pred_pre || s.change || 0),
                    Number(s.chg || s.flu_rt || s.changeRate || 0),
                    Number(s.bid || s.buy_bid || 0),
                    Number(s.ask || s.sel_bid || 0),
                    Number(s.vol || s.acc_trde_qty || s.volume || 0),
                    Number(s.amt || s.acc_trde_prica || s.amount || 0),
                    Number(s.prevVol || s.prev_vol || 0),
                    String(s.code || s.stk_cd || s.itemCode || "")
                  ];
                }
                return null;
              }

              function gsiOpenThemeModal(themeName) {
                var data = GSI_THEMES[themeName];
                if (!data) return;
                var cleanTitle = gsiCleanDisplayText(themeName);
                var rawList = Array.isArray(data.stocks) ? data.stocks : (Array.isArray(data.items) ? data.items : []);
                var stkList = rawList.map(gsiNormalizeStockRow).filter(function(r) { return r && r[0]; });
                document.getElementById("gsiThemeModalTitle").textContent = cleanTitle + " (" + stkList.length + "종목 · 등락률순)";
                var tbody = document.getElementById("gsiThemeModalBody");
                tbody.innerHTML = "";
                if (stkList.length === 0) {
                  var emptyTr = document.createElement("tr");
                  var emptyTd = document.createElement("td");
                  emptyTd.colSpan = 9;
                  emptyTd.style.cssText = "text-align:center;padding:24px;color:#6b7280;font-weight:700;";
                  emptyTd.textContent = "구성종목 시세 데이터를 불러오는 중이거나 등록된 종목이 없습니다.";
                  emptyTr.appendChild(emptyTd);
                  tbody.appendChild(emptyTr);
                  document.getElementById("gsiThemeModal").classList.add("open");
                  return;
                }
                var sortedStocks = stkList.slice().sort(function(a, b) { return Number(b[3]) - Number(a[3]); });
                sortedStocks.forEach(function(s) {
                  var rawName = s[0], cur = s[1], diff = s[2], chg = Number(s[3] || 0), bid = s[4], ask = s[5], vol = s[6], amt = s[7], prevVol = s[8], code = s[9] || "";
                  var name = gsiCleanDisplayText(rawName);
                  var cls = chg > 0 ? "gsi-up" : (0 > chg ? "gsi-dn" : "");
                  var tr = document.createElement("tr");

                  var tdName = document.createElement("td");
                  var cellBox = document.createElement("div");
                  cellBox.className = "gsi-stock-cell";
                  var titleSpan = document.createElement("span");
                  titleSpan.className = "gsi-stock-title";
                  titleSpan.textContent = name;
                  cellBox.appendChild(titleSpan);

                  if (code) {
                    var cBtn = document.createElement("button");
                    cBtn.type = "button";
                    cBtn.className = "gsi-code-copy-btn";
                    cBtn.title = "클릭 시 6자리 코드 복사";
                    cBtn.textContent = code + " 복사";
                    cBtn.onclick = function(ev) { gsiCopyCode(code, name, ev); };
                    cellBox.appendChild(cBtn);
                  }
                  tdName.appendChild(cellBox);
                  tr.appendChild(tdName);

                  var vals = [
                    { txt: Number(cur || 0).toLocaleString(), c: cls },
                    { txt: Math.abs(Number(diff || 0)).toLocaleString(), c: cls },
                    { txt: chg.toFixed(2) + "%", c: cls },
                    { txt: Number(bid || 0).toLocaleString(), c: "" },
                    { txt: Number(ask || 0).toLocaleString(), c: "" },
                    { txt: Number(vol || 0).toLocaleString(), c: "" },
                    { txt: Number(amt || 0).toLocaleString(), c: "" },
                    { txt: Number(prevVol || 0).toLocaleString(), c: "" }
                  ];
                  vals.forEach(function(v) {
                    var td = document.createElement("td");
                    if (v.c) td.className = v.c;
                    td.textContent = v.txt;
                    tr.appendChild(td);
                  });

                  tbody.appendChild(tr);
                });
                document.getElementById("gsiThemeModal").classList.add("open");
              }

              function gsiShowToast(msg) {
                var toast = document.getElementById("gsiCopyToast");
                if (!toast) {
                  toast = document.createElement("div");
                  toast.id = "gsiCopyToast";
                  toast.className = "gsi-copy-toast";
                  document.body.appendChild(toast);
                }
                toast.textContent = msg;
                toast.classList.add("show");
                clearTimeout(window.__gsiToastTimer);
                window.__gsiToastTimer = setTimeout(function() {
                  toast.classList.remove("show");
                }, 1800);
              }

              function gsiCopyCode(code, name, ev) {
                if (ev) {
                  ev.stopPropagation();
                  ev.preventDefault();
                }
                var cleanCode = String(code || "").trim();
                if (!cleanCode) return;
                if (gsiAllTrue([navigator.clipboard, navigator.clipboard ? navigator.clipboard.writeText : null])) {
                  navigator.clipboard.writeText(cleanCode).then(function() {
                    gsiShowToast("복사 완료: " + name + " [" + cleanCode + "] - 프로그램에 Ctrl+V 붙여넣기");
                  }).catch(function() {
                    gsiFallbackCopy(cleanCode, name);
                  });
                } else {
                  gsiFallbackCopy(cleanCode, name);
                }
              }

              function gsiFallbackCopy(code, name) {
                var ta = document.createElement("textarea");
                ta.value = code;
                ta.style.position = "fixed";
                ta.style.opacity = "0";
                document.body.appendChild(ta);
                ta.select();
                try {
                  document.execCommand("copy");
                  gsiShowToast("복사 완료: " + name + " [" + code + "] - 프로그램에 Ctrl+V 붙여넣기");
                } catch (e) {}
                document.body.removeChild(ta);
              }

              function gsiCloseModal(id) {
                var el = document.getElementById(id);
                if (el) el.classList.remove("open");
              }

              function gsiSetCat(cat) {
                gsiActiveCat = cat;
                gsiNewsPage = 1;
                document.querySelectorAll(".gsi-fbtn").forEach(function(b) {
                  b.classList.toggle("active", b.textContent.trim() === cat);
                });
                gsiRenderNews();
              }

              function gsiGoPage(p) {
                gsiNewsPage = p;
                gsiRenderNews();
              }

              function gsiRenderNews() {
                var q = (gsiSearchQuery || "").trim().toLowerCase();
                var filtered = (GSI_NEWS || []).filter(function(item) {
                  var cat = String(item.category || "").trim();
                  var catOk = (gsiActiveCat === "테마")
                    ? gsiIsValidThemeNews(item)
                    : (cat === gsiActiveCat);
                  var text = ((item.title || "") + " " + (item.summary || "") + " " + (item.theme || "") + " " + (item.stock || "") + " " + cat).toLowerCase();
                  var qOk = (!q) ? true : (text.indexOf(q) !== -1);
                  return gsiAllTrue([catOk, qOk]);
                });

                var totalPages = Math.max(1, Math.ceil(filtered.length / GSI_NEWS_PER_PAGE));
                if (gsiNewsPage > totalPages) gsiNewsPage = totalPages;
                if (1 > gsiNewsPage) gsiNewsPage = 1;

                var startIdx = (gsiNewsPage - 1) * GSI_NEWS_PER_PAGE;
                var pageItems = filtered.slice(startIdx, startIdx + GSI_NEWS_PER_PAGE);

                var listEl = document.getElementById("gsiNewsList");
                if (listEl) {
                  listEl.innerHTML = "";
                  if (pageItems.length === 0) {
                    var emptyDiv = document.createElement("div");
                    emptyDiv.className = "gsi-news-empty";
                    emptyDiv.textContent = gsiActiveCat === "테마"
                      ? "현재 수집된 테마 · 특징주 뉴스가 없습니다. (우측 '속보' 탭에서 전체 시황 속보를 확인할 수 있습니다.)"
                      : "표시할 속보 뉴스가 없습니다.";
                    listEl.appendChild(emptyDiv);
                  } else {
                    pageItems.forEach(function(item) {
                      var card = document.createElement("div");
                      card.className = "gsi-news-card";
                      card.onclick = function() { gsiOpenNewsModal(item.id); };

                      var meta = document.createElement("div");
                      meta.className = "gsi-card-meta";

                      var catSpan = document.createElement("span");
                      catSpan.className = "gsi-tag";
                      catSpan.textContent = gsiCleanDisplayText(item.category || "속보");
                      meta.appendChild(catSpan);

                      if (item.theme) {
                        var thSpan = document.createElement("span");
                        thSpan.className = "gsi-tag theme";
                        thSpan.textContent = gsiCleanDisplayText(item.theme);
                        meta.appendChild(thSpan);
                      }

                      var picks = Array.isArray(item.picks) ? item.picks : [];
                      if (picks.length > 0) {
                        picks.forEach(function(p) {
                          var cname = gsiCleanDisplayText(p.name);
                          var chip = document.createElement("button");
                          chip.type = "button";
                          chip.className = "gsi-code-copy-btn sm";
                          chip.title = "클릭 시 " + cname + "(" + p.code + ") 복사";
                          chip.textContent = cname + " " + p.code;
                          chip.onclick = function(ev) { gsiCopyCode(p.code, cname, ev); };
                          meta.appendChild(chip);
                        });
                      } else if (item.stock) {
                        var stSpan = document.createElement("span");
                        stSpan.style.cssText = "color:#374151; font-weight:700;";
                        stSpan.textContent = gsiCleanDisplayText(item.stock);
                        meta.appendChild(stSpan);
                      }

                      var timeSpan = document.createElement("span");
                      timeSpan.style.color = "#6b7280";
                      timeSpan.textContent = "· " + gsiCleanDisplayText(item.time || "");
                      meta.appendChild(timeSpan);

                      var cleanTitle = gsiCleanDisplayText(item.title || "");
                      var titleDiv = document.createElement("div");
                      titleDiv.className = "gsi-card-title";
                      titleDiv.title = cleanTitle;
                      titleDiv.textContent = cleanTitle;

                      var sumDiv = document.createElement("div");
                      sumDiv.className = "gsi-card-sum";
                      sumDiv.textContent = gsiCleanDisplayText(item.summary || "");

                      card.appendChild(meta);
                      card.appendChild(titleDiv);
                      card.appendChild(sumDiv);
                      listEl.appendChild(card);
                    });
                  }
                }

                var pgEl = document.getElementById("gsiNewsPagination");
                if (pgEl) {
                  pgEl.innerHTML = "";
                  if (filtered.length > 0) {
                    var prevBtn = document.createElement("button");
                    prevBtn.type = "button";
                    prevBtn.className = "gsi-page-btn";
                    prevBtn.textContent = "이전";
                    if (1 >= gsiNewsPage) prevBtn.disabled = true;
                    prevBtn.onclick = function() { gsiGoPage(gsiNewsPage - 1); };
                    pgEl.appendChild(prevBtn);

                    for (var i = 1; totalPages >= i; i++) {
                      (function(pageNum) {
                        var pBtn = document.createElement("button");
                        pBtn.type = "button";
                        pBtn.className = "gsi-page-btn" + (pageNum === gsiNewsPage ? " active" : "");
                        pBtn.textContent = String(pageNum);
                        pBtn.onclick = function() { gsiGoPage(pageNum); };
                        pgEl.appendChild(pBtn);
                      })(i);
                    }

                    var nextBtn = document.createElement("button");
                    nextBtn.type = "button";
                    nextBtn.className = "gsi-page-btn";
                    nextBtn.textContent = "다음";
                    if (gsiNewsPage >= totalPages) nextBtn.disabled = true;
                    nextBtn.onclick = function() { gsiGoPage(gsiNewsPage + 1); };
                    pgEl.appendChild(nextBtn);

                    var infoSpan = document.createElement("span");
                    infoSpan.className = "gsi-page-info";
                    infoSpan.textContent = "총 " + filtered.length + "건 · " + gsiNewsPage + "/" + totalPages + "페이지";
                    pgEl.appendChild(infoSpan);
                  }
                }

                requestAnimationFrame(gsiSyncThemeBoxBottom);
              }

              function gsiOpenNewsModal(id) {
                var item = (GSI_NEWS || []).find(function(x) { return x.id === id; });
                if (!item) return;
                document.getElementById("gsiNewsModalTitle").textContent = gsiCleanDisplayText(item.title || "");
                var bodyEl = document.getElementById("gsiNewsModalBody");
                bodyEl.innerHTML = "";

                var metaDiv = document.createElement("div");
                metaDiv.style.cssText = "font-size:13px;font-weight:700;color:#be185d;background:#fdf2f8;border:1px solid #fbcfe8;padding:8px 12px;border-radius:6px;margin-bottom:14px;";
                metaDiv.textContent = gsiCleanDisplayText(item.category || "") + " | " + gsiCleanDisplayText(item.theme || "") + " | " + gsiCleanDisplayText(item.stock || "") + " (" + gsiCleanDisplayText(item.time || "") + ")";

                var textDiv = document.createElement("div");
                textDiv.style.cssText = "white-space:pre-line;line-height:1.75;color:#1f2937;font-size:14px;";
                textDiv.textContent = gsiCleanDisplayText(item.detail || item.summary || "");

                bodyEl.appendChild(metaDiv);

                if (gsiAllTrue([Array.isArray(item.picks), item.picks ? item.picks.length > 0 : false])) {
                  var pickBar = document.createElement("div");
                  pickBar.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:14px;padding:10px 12px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;";
                  var lbl = document.createElement("span");
                  lbl.style.cssText = "font-size:12px;font-weight:800;color:#374151;";
                  lbl.textContent = "관심종목 코드 복사:";
                  pickBar.appendChild(lbl);
                  item.picks.forEach(function(p) {
                    var cleanPName = gsiCleanDisplayText(p.name);
                    var btn = document.createElement("button");
                    btn.type = "button";
                    btn.className = "gsi-code-copy-btn";
                    btn.textContent = cleanPName + " (" + p.code + ") 복사";
                    btn.onclick = function(e) { gsiCopyCode(p.code, cleanPName, e); };
                    pickBar.appendChild(btn);
                  });
                  bodyEl.appendChild(pickBar);
                }

                bodyEl.appendChild(textDiv);

                if (item.url) {
                  var linkWrap = document.createElement("div");
                  linkWrap.style.cssText = "margin-top:18px;padding-top:14px;border-top:1px solid #e5e7eb;display:flex;flex-direction:column;gap:6px;";
                  var linkAnchor = document.createElement("a");
                  linkAnchor.href = item.url;
                  linkAnchor.target = "_blank";
                  linkAnchor.rel = "noopener noreferrer";
                  linkAnchor.style.cssText = "display:inline-flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 14px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;color:#1d4ed8;font-size:13px;font-weight:700;text-decoration:none;word-break:break-all;";
                  linkAnchor.textContent = item.url + "  ↗";
                  linkWrap.appendChild(linkAnchor);
                  bodyEl.appendChild(linkWrap);
                }

                document.getElementById("gsiNewsModal").classList.add("open");
              }

              function gsiRefreshNews() {
                gsiRenderNews();
                gsiSyncLiveData();
              }

              function gsiUpdateMarketTempBanner() {
                var badgeEl = document.getElementById("gsiMarketTempBadge");
                var descEl = document.getElementById("gsiMarketTempDesc");
                if (!badgeEl || !descEl) return;

                var kospi = (GSI_INDICES || []).find(function(x) { return x.name === "KOSPI"; });
                var kosdaq = (GSI_INDICES || []).find(function(x) { return x.name === "KOSDAQ"; });
                var vix = (GSI_INDICES || []).find(function(x) { return x.name && x.name.indexOf("VIX") !== -1; });
                var isIdxDn = (kospi && kospi.dir === "dn") || (kosdaq && kosdaq.dir === "dn");
                var vixVal = vix ? parseFloat(String(vix.val || "0").replace(/,/g, "")) : 0;

                if (vixVal >= 22.0 || isIdxDn) {
                  badgeEl.textContent = "시장온도: 역풍 · 보수 분할대응";
                  badgeEl.style.background = "#b91c1c";
                  descEl.textContent = "지수 하락 또는 VIX 경계 구간입니다. 후보 종목을 압축하고 비중 50% 축소 · 대장주 5일/20일선 눌림목에서만 보수적으로 접근하세요.";
                } else {
                  badgeEl.textContent = "시장온도: 양호 · 주도주 순환";
                  badgeEl.style.background = "#047857";
                  descEl.textContent = "시장 수급이 안정적입니다. 거래대금이 실린 강세 테마 대장주의 눌림목 지지 구간을 우선 공략하세요.";
                }
              }

              function gsiSetPickFilter(filterName, btnEl) {
                gsiActivePickFilter = filterName;
                document.querySelectorAll(".gsi-pfilter-btn").forEach(function(b) {
                  b.classList.remove("active");
                });
                if (btnEl) btnEl.classList.add("active");
                gsiRenderPicks();
              }

              function gsiBuildFallbackPicksFromThemes() {
                var entries = Object.entries(GSI_THEMES || {}).sort(function(a, b) {
                  return Number((b[1] ? b[1].chg : 0) || 0) - Number((a[1] ? a[1].chg : 0) || 0);
                });
                var list = [];
                entries.slice(0, 6).forEach(function(pair) {
                  var tName = pair[0];
                  var info = pair[1] || {};
                  var stocks = Array.isArray(info.stocks) ? info.stocks : [];
                  if (!stocks.length) return;
                  var sorted = stocks.slice().sort(function(a, b) { return Number(b[3] || 0) - Number(a[3] || 0); });
                  var leader = sorted[0];
                  if (!leader || !leader[0]) return;
                  var cur = Number(leader[1] || 0);
                  var chg = Number(leader[3] || 0);
                  var amt = Number(leader[7] || 0);
                  var code = String(leader[9] || "");
                  var buy1 = cur > 0 ? Math.round(cur * 0.98) : 0;
                  var buy2 = cur > 0 ? Math.round(cur * 0.95) : 0;
                  var target = cur > 0 ? Math.round(cur * 1.10) : 0;
                  var stop = cur > 0 ? Math.round(cur * 0.93) : 0;

                  list.push({
                    name: leader[0],
                    code: code,
                    theme: tName,
                    grade: chg >= 15.0 ? "D등급 · 단기 과열 추격주의" : "B등급 · 눌림목 관찰",
                    gradeCode: chg >= 15.0 ? "D" : "B",
                    isPullback: chg >= -2.5 && 4.5 >= chg,
                    hasNews: false,
                    price: cur,
                    chg: chg,
                    tradeAmtText: amt > 0 ? (Math.round(amt / 100) + "억") : "상위 수급",
                    maStatus: "일봉 정밀분석 대기",
                    highPullback: "-",
                    strength: gsiCleanDisplayText(tName) + " 섹터 주도주 · 직접 호재 공시 없음(수급·차트 중심)",
                    caution: "지수·VIX 역풍 구간(비중 50% 축소·보수 분할 대응)",
                    buyZone: buy1 > 0 ? (buy1.toLocaleString() + "~" + buy2.toLocaleString() + "원") : "눌림목 분할",
                    targetPrice: target > 0 ? (target.toLocaleString() + "원 (+10%)") : "+10%",
                    stopLoss: stop > 0 ? (stop.toLocaleString() + "원 이탈시") : "기준봉 시가 이탈"
                  });
                });
                return list;
              }

              function gsiRenderPicks() {
                gsiUpdateMarketTempBanner();
                var grid = document.getElementById("gsiPicksGrid");
                if (!grid) return;
                grid.innerHTML = "";

                var sourceList = (Array.isArray(GSI_PICKS) && GSI_PICKS.length > 0)
                  ? GSI_PICKS
                  : gsiBuildFallbackPicksFromThemes();

                var filtered = sourceList.filter(function(item) {
                  if (gsiActivePickFilter === "전체") return true;
                  if (gsiActivePickFilter === "A등급") return String(item.gradeCode || "").toUpperCase() === "A";
                  if (gsiActivePickFilter === "눌림목") return Boolean(item.isPullback);
                  if (gsiActivePickFilter === "재료보유") return Boolean(item.hasNews);
                  return true;
                });

                if (filtered.length === 0) {
                  var emptyBox = document.createElement("div");
                  emptyBox.style.cssText = "grid-column:1/-1;padding:36px 20px;text-align:center;background:#ffffff;border:1px dashed #cbd5e1;border-radius:10px;color:#6b7280;font-weight:700;";
                  emptyBox.textContent = "선택한 조건을 통과한 종목이 현재 없습니다. (역풍·과열 필터 적용 중 — 상단 '전체' 탭에서 전체 후보를 확인해 주세요.)";
                  grid.appendChild(emptyBox);
                  return;
                }

                filtered.forEach(function(item) {
                  var card = document.createElement("div");
                  card.className = "gsi-pick-card";

                  var head = document.createElement("div");
                  head.className = "gsi-pick-head";

                  var titleWrap = document.createElement("div");
                  titleWrap.className = "gsi-pick-title-wrap";

                  var nameSpan = document.createElement("span");
                  nameSpan.className = "gsi-pick-name";
                  nameSpan.textContent = gsiCleanDisplayText(item.name);
                  titleWrap.appendChild(nameSpan);

                  if (item.code) {
                    var copyBtn = document.createElement("button");
                    copyBtn.type = "button";
                    copyBtn.className = "gsi-code-copy-btn";
                    copyBtn.textContent = item.code + " 복사";
                    copyBtn.onclick = function(ev) { gsiCopyCode(item.code, gsiCleanDisplayText(item.name), ev); };
                    titleWrap.appendChild(copyBtn);
                  }

                  if (item.theme) {
                    var thTag = document.createElement("span");
                    thTag.className = "gsi-tag theme";
                    thTag.textContent = gsiCleanDisplayText(item.theme);
                    titleWrap.appendChild(thTag);
                  }

                  var gCode = String(item.gradeCode || "B").toUpperCase();
                  var gradePill = document.createElement("span");
                  gradePill.className = "gsi-grade-pill grade-" + gCode.toLowerCase();
                  gradePill.textContent = gsiCleanDisplayText(item.grade || "B등급 · 눌림목 관찰");

                  head.appendChild(titleWrap);
                  head.appendChild(gradePill);
                  card.appendChild(head);

                  var metrics = document.createElement("div");
                  metrics.className = "gsi-pick-metrics";

                  var chgNum = Number(item.chg || 0);
                  var chgSign = chgNum > 0 ? "+" : "";
                  var priceStr = Number(item.price || 0).toLocaleString() + "원 (" + chgSign + chgNum.toFixed(2) + "%)";

                  var mItems = [
                    { lbl: "기준 종가 · 등락률", val: priceStr, cls: chgNum > 0 ? "gsi-up" : (0 > chgNum ? "gsi-dn" : "") },
                    { lbl: "거래대금 · 고점대비", val: gsiCleanDisplayText((item.tradeAmtText || "-") + " / " + (item.highPullback || "-")), cls: "" },
                    { lbl: "이평선 · 추세위치", val: gsiCleanDisplayText(item.maStatus || "5일·20일선 지지"), cls: "" }
                  ];
                  mItems.forEach(function(m) {
                    var cell = document.createElement("div");
                    cell.className = "gsi-metric-cell";
                    var l = document.createElement("div");
                    l.className = "gsi-metric-lbl";
                    l.textContent = m.lbl;
                    var v = document.createElement("div");
                    v.className = "gsi-metric-val" + (m.cls ? " " + m.cls : "");
                    v.textContent = m.val;
                    cell.appendChild(l);
                    cell.appendChild(v);
                    metrics.appendChild(cell);
                  });
                  card.appendChild(metrics);

                  if (item.strength) {
                    var proDiv = document.createElement("div");
                    proDiv.className = "gsi-pick-point pro";
                    proDiv.textContent = "✅ 강점 · 재료: " + gsiCleanDisplayText(item.strength);
                    card.appendChild(proDiv);
                  }

                  if (item.caution) {
                    var conDiv = document.createElement("div");
                    conDiv.className = "gsi-pick-point con";
                    conDiv.textContent = "⚠️ 주의 · 리스크: " + gsiCleanDisplayText(item.caution);
                    card.appendChild(conDiv);
                  }

                  var scenBox = document.createElement("div");
                  scenBox.className = "gsi-scenario-box";
                  var scenItems = [
                    { lbl: "분할 매수 구간", val: gsiCleanDisplayText(item.buyZone || "-"), cls: "buy" },
                    { lbl: "1차 목표 익절가", val: gsiCleanDisplayText(item.targetPrice || "-"), cls: "target" },
                    { lbl: "손절 기준선", val: gsiCleanDisplayText(item.stopLoss || "-"), cls: "stop" }
                  ];
                  scenItems.forEach(function(sc) {
                    var sCell = document.createElement("div");
                    sCell.className = "gsi-scen-item";
                    var sLbl = document.createElement("div");
                    sLbl.className = "gsi-scen-lbl";
                    sLbl.textContent = sc.lbl;
                    var sVal = document.createElement("div");
                    sVal.className = "gsi-scen-val " + sc.cls;
                    sVal.textContent = sc.val;
                    sCell.appendChild(sLbl);
                    sCell.appendChild(sVal);
                    scenBox.appendChild(sCell);
                  });
                  card.appendChild(scenBox);

                  grid.appendChild(card);
                });
              }

              function gsiRenderIndices() {
                var box = document.getElementById("gsiIndexList");
                if (!box) return;
                box.innerHTML = "";
                (GSI_INDICES || []).forEach(function(idx) {
                  var itemDiv = document.createElement("div");
                  itemDiv.className = "gsi-idx-item";

                  var nameDiv = document.createElement("div");
                  nameDiv.className = "gsi-idx-name";
                  var nameSpan = document.createElement("span");
                  nameSpan.textContent = gsiCleanDisplayText(idx.name);
                  nameDiv.appendChild(nameSpan);

                  var valDiv = document.createElement("div");
                  valDiv.className = "gsi-idx-val";
                  valDiv.textContent = gsiCleanDisplayText(idx.val);

                  var chgDiv = document.createElement("div");
                  chgDiv.className = "gsi-idx-chg " + (idx.dir || "flat");
                  chgDiv.textContent = gsiCleanDisplayText(idx.diff);

                  itemDiv.appendChild(nameDiv);
                  itemDiv.appendChild(valDiv);
                  itemDiv.appendChild(chgDiv);
                  box.appendChild(itemDiv);
                });
              }

              var GSI_LIVE_CONFIG = {
                NEWS_JSON_URL: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/news.json",
                THEMES_JSON_URL: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/themes.json",
                INDICES_JSON_URL: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/indices.json",
                PICKS_JSON_URL: "https://raw.githubusercontent.com/lwy1303-netizen/goldstock-data/main/data/picks.json",
                POLL_INTERVAL_MS: 30000
              };

              function gsiSetSyncBadge(badgeId, isLive, labelText) {
                var el = document.getElementById(badgeId);
                if (!el) return;
                el.classList.remove("live", "offline");
                if (isLive) {
                  el.classList.add("live");
                  el.textContent = labelText || "실시간 연동";
                } else {
                  el.classList.add("offline");
                  el.textContent = labelText || "연동 대기";
                }
              }

              function gsiFetchWithTimeout(url, timeoutMs) {
                var qChar = String.fromCharCode(63);
                var ampChar = String.fromCharCode(38);
                var sep = url.indexOf(qChar) !== -1 ? ampChar : qChar;
                var bustUrl = url + sep + "_t=" + Date.now();
                var ctrl = new AbortController();
                var timer = setTimeout(function() { ctrl.abort(); }, timeoutMs || 8000);
                return fetch(bustUrl, { signal: ctrl.signal, cache: "no-store" })
                  .then(function(res) {
                    if (!res.ok) throw new Error("HTTP " + res.status);
                    return res.json();
                  })
                  .finally(function() {
                    clearTimeout(timer);
                  });
              }

              function gsiSyncLiveData() {
                if (GSI_LIVE_CONFIG.NEWS_JSON_URL) {
                  gsiFetchWithTimeout(GSI_LIVE_CONFIG.NEWS_JSON_URL, 8000)
                    .then(function(data) {
                      var items = Array.isArray(data) ? data : (Array.isArray(data.items) ? data.items : null);
                      if (gsiAllTrue([items, items ? items.length > 0 : false])) {
                        GSI_NEWS = items;
                        gsiRenderNews();
                        gsiSetSyncBadge("gsiNewsSyncBadge", true, "실시간 연동");
                      } else {
                        gsiSetSyncBadge("gsiNewsSyncBadge", false, "데이터 없음");
                      }
                    })
                    .catch(function() {
                      gsiSetSyncBadge("gsiNewsSyncBadge", false, "연동 끊김");
                    });
                }

                if (GSI_LIVE_CONFIG.THEMES_JSON_URL) {
                  gsiFetchWithTimeout(GSI_LIVE_CONFIG.THEMES_JSON_URL, 8000)
                    .then(function(data) {
                      var isObj = gsiAllTrue([data, typeof data === "object", !Array.isArray(data)]);
                      var themesObj = isObj
                        ? (gsiAllTrue([data.themes, typeof data.themes === "object"]) ? data.themes : data)
                        : null;
                      if (gsiAllTrue([themesObj, themesObj ? Object.keys(themesObj).length > 0 : false])) {
                        GSI_THEMES = themesObj;
                        gsiBuildTreemap();
                        gsiRenderPicks();
                        gsiSetSyncBadge("gsiThemeSyncBadge", true, "실시간 연동");
                      } else {
                        gsiSetSyncBadge("gsiThemeSyncBadge", false, "데이터 없음");
                      }
                    })
                    .catch(function() {
                      gsiSetSyncBadge("gsiThemeSyncBadge", false, "연동 끊김");
                    });
                }

                if (GSI_LIVE_CONFIG.PICKS_JSON_URL) {
                  gsiFetchWithTimeout(GSI_LIVE_CONFIG.PICKS_JSON_URL, 8000)
                    .then(function(data) {
                      var pList = Array.isArray(data) ? data : (Array.isArray(data.picks) ? data.picks : (Array.isArray(data.items) ? data.items : null));
                      if (gsiAllTrue([pList, pList ? pList.length > 0 : false])) {
                        GSI_PICKS = pList;
                        var updEl = document.getElementById("gsiPicksUpdatedAt");
                        if (updEl && data && data.updated_at) {
                          updEl.textContent = "기준 갱신: " + gsiCleanDisplayText(data.updated_at) + " · 대장주 눌림목 · 검증 호재";
                        }
                        gsiRenderPicks();
                        gsiSetSyncBadge("gsiPicksSyncBadge", true, "실시간 연동");
                      } else {
                        gsiRenderPicks();
                        gsiSetSyncBadge("gsiPicksSyncBadge", true, "테마 자동선별");
                      }
                    })
                    .catch(function() {
                      gsiRenderPicks();
                      gsiSetSyncBadge("gsiPicksSyncBadge", true, "테마 자동선별");
                    });
                }

                if (GSI_LIVE_CONFIG.INDICES_JSON_URL) {
                  gsiFetchWithTimeout(GSI_LIVE_CONFIG.INDICES_JSON_URL, 8000)
                    .then(function(data) {
                      var idxList = Array.isArray(data) ? data : (Array.isArray(data.indices) ? data.indices : null);
                      if (gsiAllTrue([idxList, idxList ? idxList.length > 0 : false])) {
                        GSI_INDICES = idxList;
                        gsiRenderIndices();
                        gsiUpdateMarketTempBanner();
                        if (gsiAllTrue([data, data ? data.flow : null])) {
                          var fEl = document.getElementById("gsiFlowForeign");
                          var iEl = document.getElementById("gsiFlowInst");
                          var rEl = document.getElementById("gsiFlowRetail");
                          if (gsiAllTrue([fEl, data.flow.foreign !== undefined])) {
                            fEl.textContent = data.flow.foreign;
                            fEl.className = String(data.flow.foreign).startsWith("-") ? "dn" : "up";
                          }
                          if (gsiAllTrue([iEl, data.flow.inst !== undefined])) {
                            iEl.textContent = data.flow.inst;
                            iEl.className = String(data.flow.inst).startsWith("-") ? "dn" : "up";
                          }
                          if (gsiAllTrue([rEl, data.flow.retail !== undefined])) {
                            rEl.textContent = data.flow.retail;
                            rEl.className = String(data.flow.retail).startsWith("-") ? "dn" : "up";
                          }
                        }
                        gsiSetSyncBadge("gsiRailSyncBadge", true, "실시간 연동");
                      } else {
                        gsiSetSyncBadge("gsiRailSyncBadge", false, "데이터 없음");
                      }
                    })
                    .catch(function() {
                      gsiSetSyncBadge("gsiRailSyncBadge", false, "연동 끊김");
                    });
                }
                requestAnimationFrame(gsiSyncThemeBoxBottom);
              }

              function gsiInitAll() {
                var searchInput = document.getElementById("gsiSearchInput");
                if (gsiAllTrue([searchInput, searchInput ? !searchInput.__gsiBound : false])) {
                  searchInput.__gsiBound = true;
                  searchInput.addEventListener("input", function(e) {
                    gsiSearchQuery = e.target.value;
                    gsiNewsPage = 1;
                    gsiRenderNews();
                  });
                }
                gsiSyncThemeBoxBottom();
                gsiRenderIndices();
                gsiBuildTreemap();
                gsiRenderNews();
                gsiRenderPicks();
                gsiSyncLiveData();
                if (!window.__gsiPollStarted) {
                  window.__gsiPollStarted = true;
                  setInterval(gsiSyncLiveData, GSI_LIVE_CONFIG.POLL_INTERVAL_MS);
                  window.addEventListener("resize", gsiSyncThemeBoxBottom);
                }
              }

              if (document.readyState === "loading") {
                document.addEventListener("DOMContentLoaded", gsiInitAll);
              } else {
                gsiInitAll();
              }
            //]]>
            </script>
          </main>
        </div>
      </div>
    </div>
  </body>
</html>
