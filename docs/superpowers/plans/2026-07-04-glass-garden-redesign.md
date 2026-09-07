# Glass Garden Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Redesign the campus plant encyclopedia site with glassmorphism + dark theme + neon green accents, preserving all existing data and functionality.

**Architecture:** CSS-driven visual overhaul. `style.css` gets a full rewrite with a single dark theme and glassmorphism throughout. `index.html` gets minor structural tweaks (remove theme toggle, add Inter font). `app.js` drops theme-switching code, switches to dark map tiles, and gains a Canvas firefly particle animation in the hero section.

**Tech Stack:** Vanilla HTML/CSS/JS, Leaflet 1.9.4, Google Fonts (Inter), CartoDB dark map tiles

## Global Constraints

- All existing plant data (PLANTS array) preserved verbatim
- All existing functionality (upload, recognition, encyclopedia, map, collection, modal, toast) preserved
- No new dependencies beyond Inter font
- Single dark theme — no day/night toggle
- Mobile: glass effects degrade to solid backgrounds for performance

---

### Task 1: Update index.html

**Files:**
- Modify: `data/index.html`

**Interfaces:**
- Produces: `<link>` to Inter font, removed theme-toggle button, updated header markup for Glass Garden style

- [ ] **Step 1: Add Inter font and update header markup**

Replace the entire contents of `data/index.html` with:

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>琉璃花园 · 植物识别与百科</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<link rel="stylesheet" href="style.css" />
</head>
<body>

<!-- ============ Header ============ -->
<header class="header">
  <div class="header-inner">
    <div class="logo" onclick="scrollToSection('hero')">
      <span class="logo-dot"></span>琉璃花园
    </div>
    <nav class="nav">
      <a onclick="scrollToSection('encyclopedia')" class="active">植物百科</a>
      <a onclick="scrollToSection('map-section')">绿植地图</a>
      <a onclick="scrollToSection('collection')">我的打卡</a>
    </nav>
  </div>
</header>

<!-- ============ Hero / Upload ============ -->
<section class="hero" id="hero">
  <canvas class="firefly-canvas" id="fireflyCanvas"></canvas>
  <div class="hero-content">
    <h1>发现身边的<br>绿色伙伴</h1>
    <p class="subtitle">拍照识别 · 了解植物 · 打卡收藏 · 守护校园自然</p>

    <!-- Upload Zone -->
    <div class="upload-zone" id="uploadZone" onclick="document.getElementById('fileInput').click()">
      <div class="upload-icon">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">
          <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/>
          <circle cx="12" cy="13" r="4"/>
        </svg>
      </div>
      <div class="upload-text">点击上传或拖拽植物照片到此处</div>
      <div class="upload-hint">支持 JPG / PNG，模拟识别校园常见植物</div>
      <input type="file" id="fileInput" accept="image/*" onchange="handleFileSelect(event)">
    </div>

    <!-- Preview -->
    <div class="preview-area" id="previewArea">
      <img class="preview-img" id="previewImg" alt="预览" />
    </div>

    <!-- Scanning -->
    <div class="scanning" id="scanning">
      <div class="scan-bar"></div>
      <div class="scan-text">🔍 AI 正在识别植物特征...</div>
    </div>

    <!-- Recognition Result -->
    <div class="result-card" id="resultCard">
      <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px;">
        <span class="plant-name" id="resultName"></span>
        <span class="confidence" id="resultConfidence"></span>
      </div>
      <p class="plant-desc" id="resultDesc"></p>
      <div class="plant-meta" id="resultMeta"></div>
      <div style="margin-top:14px;">
        <button class="btn btn-primary" onclick="checkInFromResult()">⭐ 打卡收藏</button>
        <button class="btn btn-outline" style="margin-left:8px;" onclick="scrollToSection('encyclopedia')">查看百科</button>
      </div>
    </div>
  </div>
</section>

<!-- ============ Plant Encyclopedia ============ -->
<section class="section" id="encyclopedia">
  <div class="container">
    <h2 class="section-title">植物百科</h2>
    <p class="section-subtitle">了解校园里每一株植物的故事</p>
    <div class="cards-grid" id="cardsGrid"></div>
  </div>
</section>

<!-- ============ Campus Map ============ -->
<section class="section" id="map-section">
  <div class="container">
    <h2 class="section-title">绿植分布地图</h2>
    <p class="section-subtitle">点击标记查看植物分布详情</p>
    <div class="map-wrapper">
      <div id="campusMap"></div>
      <div class="map-legend" id="mapLegend"></div>
    </div>
  </div>
</section>

<!-- ============ My Collection ============ -->
<section class="section" id="collection">
  <div class="container">
    <h2 class="section-title">我的植物打卡</h2>
    <p class="section-subtitle">记录你在校园里发现的每一株绿色生命</p>
    <div class="collection-stats" id="collectionStats"></div>
    <div class="collection-grid" id="collectionGrid"></div>
  </div>
</section>

<!-- ============ Detail Modal ============ -->
<div class="modal-overlay" id="modalOverlay" onclick="closeModal(event)">
  <div class="modal" id="modalBox" onclick="event.stopPropagation()">
    <button class="modal-close" onclick="closeModalDirect()">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
        <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
      </svg>
    </button>
    <div id="modalContent"></div>
  </div>
</div>

<!-- ============ Toast ============ -->
<div class="toast" id="toast"></div>

<!-- ============ Footer ============ -->
<footer class="footer">
  琉璃花园 · 校园自然科普平台 &copy; 2026
</footer>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="app.js"></script>
</body>
</html>
```

Key changes from original:
- Page title: `🌿 绿色校园 · 植物识别与百科` → `琉璃花园 · 植物识别与百科`
- Added Inter font `<link>` tags with preconnect
- Removed `<button class="theme-toggle">` entirely
- Logo: replaced emoji span with `<span class="logo-dot"></span>` (CSS-styled dot)
- Hero: added `<canvas class="firefly-canvas" id="fireflyCanvas">`, wrapped content in `<div class="hero-content">`
- Section titles: removed emoji prefixes (e.g. `📖 植物百科` → `植物百科`)
- Upload icon: replaced emoji `📷` with inline SVG camera icon
- Nav links: removed emoji prefixes
- Map section: wrapped in `<div class="map-wrapper">` for glass styling
- Modal close: replaced text `✕` with SVG X icon
- Footer: simplified text, removed emoji

- [ ] **Step 2: Commit**

```bash
git add data/index.html
git commit -m "feat: update index.html for Glass Garden theme"
```

---

### Task 2: Rewrite style.css

**Files:**
- Modify: `data/style.css`

**Interfaces:**
- Consumes: Updated `index.html` with new class names (`.firefly-canvas`, `.hero-content`, `.logo-dot`, `.map-wrapper`)
- Produces: All visual styling for the Glass Garden theme

- [ ] **Step 1: Write new style.css**

Replace the entire contents of `data/style.css` with:

```css
/* ============================================================
   style.css — 琉璃花园 Glass Garden
   Glassmorphism + Dark Theme + Neon Green Accent
   ============================================================ */

/* ============ CSS Variables ============ */
:root {
  --bg-deep: #060f08;
  --bg-card: #0c1a10;
  --glass-bg: rgba(15, 30, 18, 0.55);
  --glass-border: rgba(74, 222, 128, 0.10);
  --glass-border-hover: rgba(74, 222, 128, 0.30);
  --accent: #4ade80;
  --accent-glow: rgba(74, 222, 128, 0.25);
  --accent-strong: rgba(74, 222, 128, 0.50);
  --warm: #fbbf24;
  --warm-bg: rgba(251, 191, 36, 0.15);
  --text: #e0ece3;
  --text-secondary: #8a9e8f;
  --text-muted: #4a5c4e;
  --shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  --shadow-lg: 0 12px 48px rgba(0, 0, 0, 0.55);
  --shadow-glow: 0 0 20px rgba(74, 222, 128, 0.15);
  --radius: 16px;
  --radius-sm: 10px;
  --font-stack: 'Inter', 'SF Pro Display', 'PingFang SC', 'Noto Sans SC', sans-serif;
}

/* ============ Global ============ */
* { margin: 0; padding: 0; box-sizing: border-box; }

html {
  scroll-behavior: smooth;
  background: var(--bg-deep);
}

body {
  font-family: var(--font-stack);
  background: var(--bg-deep);
  color: var(--text);
  line-height: 1.65;
  min-height: 100vh;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.container { max-width: 1240px; margin: 0 auto; padding: 0 24px; }

/* ============ Header ============ */
.header {
  position: sticky; top: 0; z-index: 1000;
  background: rgba(6, 15, 8, 0.75);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(74, 222, 128, 0.08);
  padding: 14px 0;
}

.header-inner {
  display: flex; align-items: center; justify-content: space-between;
  max-width: 1240px; margin: 0 auto; padding: 0 24px;
}

.logo {
  display: flex; align-items: center; gap: 10px;
  font-size: 1.25rem; font-weight: 700; color: var(--text);
  cursor: pointer; user-select: none; letter-spacing: -0.01em;
  transition: color 0.25s;
}

.logo:hover { color: var(--accent); }

.logo-dot {
  width: 10px; height: 10px; border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 10px var(--accent), 0 0 24px var(--accent-glow);
  flex-shrink: 0;
}

.nav { display: flex; gap: 4px; flex-wrap: wrap; }

.nav a {
  text-decoration: none; color: var(--text-secondary);
  padding: 8px 18px; border-radius: 20px; font-size: 0.9rem;
  transition: all 0.25s; cursor: pointer; font-weight: 500;
  position: relative;
}

.nav a::after {
  content: ''; position: absolute; bottom: 2px; left: 50%; transform: translateX(-50%);
  width: 0; height: 2px; background: var(--accent); border-radius: 1px;
  transition: width 0.25s;
  box-shadow: 0 0 8px var(--accent-glow);
}

.nav a:hover, .nav a.active {
  color: #fff;
}

.nav a:hover::after, .nav a.active::after {
  width: 60%;
}

/* ============ Hero ============ */
.hero {
  position: relative;
  overflow: hidden;
  background: var(--bg-deep);
  min-height: 100vh;
  display: flex; align-items: center; justify-content: center;
}

.firefly-canvas {
  position: absolute; top: 0; left: 0; width: 100%; height: 100%;
  pointer-events: none; z-index: 0;
}

.hero-content {
  position: relative; z-index: 1;
  text-align: center; padding: 60px 24px;
  max-width: 700px; width: 100%;
}

.hero h1 {
  font-size: clamp(2rem, 5vw, 3.5rem);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.15;
  color: #fff;
  margin-bottom: 12px;
}

.hero .subtitle {
  font-size: 1.1rem; color: var(--text-secondary);
  margin-bottom: 44px; font-weight: 400;
}

/* Upload Zone */
.upload-zone {
  max-width: 560px; margin: 0 auto;
  background: var(--glass-bg);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 2px dashed var(--glass-border);
  border-radius: var(--radius);
  padding: 48px 28px; cursor: pointer;
  transition: all 0.35s; position: relative; overflow: hidden;
  box-shadow: 0 0 0 1px rgba(74, 222, 128, 0.04) inset;
}

.upload-zone:hover, .upload-zone.drag-over {
  border-color: var(--glass-border-hover);
  background: rgba(15, 30, 18, 0.7);
  transform: translateY(-3px);
  box-shadow: var(--shadow-glow), 0 0 0 1px rgba(74, 222, 128, 0.08) inset;
}

.upload-zone .upload-icon {
  color: var(--accent); margin-bottom: 14px; opacity: 0.8;
  transition: opacity 0.25s;
}

.upload-zone:hover .upload-icon { opacity: 1; }

.upload-zone .upload-text {
  font-size: 1.1rem; color: var(--text); font-weight: 500;
}

.upload-zone .upload-hint {
  font-size: 0.82rem; color: var(--text-muted); margin-top: 8px;
}

.upload-zone input[type="file"] { display: none; }

/* Image Preview */
.preview-area { display: none; margin-top: 28px; text-align: center; }
.preview-area.show { display: block; }

.preview-img {
  max-width: 280px; max-height: 220px; border-radius: var(--radius);
  box-shadow: var(--shadow-lg); object-fit: cover;
  border: 1px solid var(--glass-border);
}

/* Scanning Animation */
.scanning { display: none; margin: 24px auto; max-width: 400px; }
.scanning.active { display: block; }

.scan-bar {
  height: 2px; background: rgba(74, 222, 128, 0.12); border-radius: 1px;
  overflow: hidden; margin: 12px 0; position: relative;
}

.scan-bar::after {
  content: ''; display: block; width: 35%; height: 100%;
  background: var(--accent); border-radius: 1px;
  box-shadow: 0 0 12px var(--accent), 0 0 30px var(--accent-glow);
  animation: scanSlide 0.7s ease-in-out infinite;
}

@keyframes scanSlide {
  0%   { transform: translateX(-100%); }
  100% { transform: translateX(385%);  }
}

.scan-text { font-size: 0.88rem; color: var(--text-secondary); }

/* Recognition Result Card */
.result-card {
  display: none; max-width: 520px; margin: 24px auto 0;
  background: var(--glass-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-radius: var(--radius); padding: 24px;
  box-shadow: var(--shadow-lg);
  text-align: left;
  border: 1px solid var(--glass-border);
  animation: fadeInUp 0.4s ease;
}

.result-card.show { display: block; }

.result-card .plant-name {
  font-size: 1.35rem; font-weight: 700; color: #fff;
}

.result-card .confidence {
  display: inline-block;
  background: rgba(74, 222, 128, 0.12);
  color: var(--accent);
  padding: 4px 12px; border-radius: 14px; font-size: 0.82rem;
  font-weight: 500;
}

.result-card .plant-desc {
  color: var(--text-secondary); margin: 10px 0; font-size: 0.93rem; line-height: 1.6;
}

.result-card .plant-meta { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 10px; }

.result-card .plant-meta span {
  background: rgba(74, 222, 128, 0.08);
  color: var(--accent);
  padding: 6px 14px; border-radius: var(--radius-sm); font-size: 0.82rem;
  border: 1px solid rgba(74, 222, 128, 0.10);
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(24px); }
  to   { opacity: 1; transform: translateY(0);    }
}

/* ============ Section Titles ============ */
.section { padding: 80px 0; }

.section-title {
  font-size: 1.75rem; font-weight: 700; text-align: center;
  margin-bottom: 8px; color: #fff; letter-spacing: -0.02em;
}

.section-subtitle {
  text-align: center; color: var(--text-secondary); margin-bottom: 44px;
  font-size: 1rem;
}

/* ============ Plant Cards Grid ============ */
.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 28px;
}

.plant-card {
  background: var(--glass-bg);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: var(--radius); overflow: hidden;
  border: 1px solid var(--glass-border);
  transition: all 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  cursor: pointer;
  opacity: 0; transform: translateY(30px);
}

.plant-card.revealed {
  opacity: 1; transform: translateY(0);
}

.plant-card:hover {
  transform: translateY(-6px);
  border-color: var(--glass-border-hover);
  box-shadow: var(--shadow-glow), var(--shadow-lg);
}

.plant-card .card-img {
  height: 170px;
  background: linear-gradient(135deg, rgba(74, 222, 128, 0.06) 0%, rgba(74, 222, 128, 0.02) 100%);
  display: flex; align-items: center; justify-content: center;
  font-size: 3.5rem; position: relative; overflow: hidden;
}

.plant-card .card-img .plant-emoji {
  transition: transform 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  filter: drop-shadow(0 0 12px rgba(74, 222, 128, 0.2));
}

.plant-card:hover .card-img .plant-emoji {
  transform: scale(1.12);
}

.plant-card .card-badge {
  position: absolute; bottom: 10px; left: 14px;
  background: rgba(74, 222, 128, 0.15);
  color: var(--accent);
  padding: 3px 10px; border-radius: 6px; font-size: 0.75rem;
  font-weight: 600; letter-spacing: 0.02em;
  border: 1px solid rgba(74, 222, 128, 0.15);
}

.plant-card .card-body { padding: 18px 20px 20px; }

.plant-card .card-body h3 {
  font-size: 1.1rem; margin-bottom: 4px; color: #fff;
  font-weight: 600;
}

.plant-card .card-body .sci-name {
  font-style: italic; color: var(--text-muted); font-size: 0.8rem;
  margin-bottom: 12px; font-weight: 400;
}

.plant-card .info-row {
  display: flex; align-items: center; gap: 8px;
  font-size: 0.84rem; color: var(--text-secondary); margin: 3px 0;
}

.plant-card .info-row .info-icon { font-size: 0.9rem; flex-shrink: 0; opacity: 0.7; }
.plant-card .card-actions { display: flex; gap: 8px; margin-top: 16px; }

/* ============ Buttons ============ */
.btn {
  padding: 10px 22px; border-radius: 22px; border: none;
  cursor: pointer; font-size: 0.88rem; font-weight: 600;
  transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  font-family: inherit; letter-spacing: 0.01em;
  position: relative; overflow: hidden;
}

.btn-primary {
  background: var(--accent); color: #060f08;
  box-shadow: 0 0 0 0 rgba(74, 222, 128, 0.4);
}

.btn-primary:hover {
  transform: scale(1.03);
  box-shadow: 0 0 24px rgba(74, 222, 128, 0.35), 0 4px 16px rgba(0,0,0,0.3);
}

.btn-outline {
  background: transparent; color: var(--accent);
  border: 1.5px solid rgba(74, 222, 128, 0.3);
}

.btn-outline:hover {
  background: rgba(74, 222, 128, 0.08);
  border-color: var(--accent);
  box-shadow: 0 0 16px rgba(74, 222, 128, 0.15);
}

.btn-sm { padding: 6px 14px; font-size: 0.8rem; }

.btn-collected {
  background: var(--warm-bg); color: var(--warm);
  border: 1px solid rgba(251, 191, 36, 0.25); cursor: default;
}

.btn-collected:hover { transform: none; box-shadow: none; }

/* ============ Map Section ============ */
.map-wrapper {
  background: var(--glass-bg);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: var(--radius); overflow: hidden;
  border: 1px solid var(--glass-border);
}

#campusMap { height: 460px; z-index: 1; }

.map-legend {
  display: flex; gap: 16px; flex-wrap: wrap; padding: 16px 22px;
  border-top: 1px solid rgba(74, 222, 128, 0.08);
  background: rgba(6, 15, 8, 0.3);
}

.map-legend-item {
  display: flex; align-items: center; gap: 6px;
  font-size: 0.82rem; color: var(--text-secondary);
}

.map-legend-dot {
  width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0;
  box-shadow: 0 0 8px currentColor;
}

/* ============ Collection Section ============ */
.collection-stats {
  display: flex; gap: 16px; justify-content: center; flex-wrap: wrap;
  margin-bottom: 32px;
}

.stat-card {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-radius: var(--radius); padding: 20px 32px; text-align: center;
  border: 1px solid var(--glass-border);
  min-width: 110px;
}

.stat-card .stat-num {
  font-size: 2.2rem; font-weight: 800; color: var(--accent);
  letter-spacing: -0.02em;
  text-shadow: 0 0 20px rgba(74, 222, 128, 0.3);
}

.stat-card .stat-label { font-size: 0.82rem; color: var(--text-muted); margin-top: 2px; }

.collection-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 18px;
}

.collection-item {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-radius: var(--radius); padding: 20px; text-align: center;
  border: 1px solid var(--glass-border);
  transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  cursor: pointer;
}

.collection-item:hover {
  transform: translateY(-4px);
  border-color: var(--glass-border-hover);
  box-shadow: var(--shadow-glow);
}

.collection-item .coll-emoji {
  font-size: 2.8rem;
  filter: drop-shadow(0 0 8px rgba(74, 222, 128, 0.2));
}

.collection-item .coll-name  { font-weight: 600; margin: 8px 0; color: var(--text); }
.collection-item .coll-date  { font-size: 0.78rem; color: var(--text-muted); }

.collection-item .coll-badge {
  display: inline-block;
  background: var(--warm-bg); color: var(--warm);
  padding: 3px 10px; border-radius: 8px; font-size: 0.75rem;
  margin-top: 6px; font-weight: 500;
}

.empty-collection {
  text-align: center; padding: 48px 20px; color: var(--text-muted);
  grid-column: 1 / -1;
}

.empty-collection .empty-icon {
  font-size: 3rem; margin-bottom: 12px; opacity: 0.5;
}

/* ============ Toast ============ */
.toast {
  position: fixed; bottom: 36px; left: 50%; transform: translateX(-50%) translateY(20px);
  background: rgba(12, 26, 16, 0.95);
  color: var(--text); padding: 12px 28px;
  border-radius: var(--radius-sm); font-weight: 500; z-index: 9999;
  opacity: 0; transition: all 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  pointer-events: none;
  border-left: 3px solid var(--accent);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
  font-size: 0.9rem;
}

.toast.show {
  opacity: 1; transform: translateX(-50%) translateY(0);
}

/* ============ Modal ============ */
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(3, 8, 4, 0.8);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  z-index: 2000; display: flex; align-items: center; justify-content: center;
  opacity: 0; pointer-events: none; transition: opacity 0.3s;
}

.modal-overlay.show { opacity: 1; pointer-events: all; }

.modal {
  background: var(--glass-bg);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border-radius: var(--radius); padding: 36px;
  max-width: 560px; width: 90%; max-height: 85vh; overflow-y: auto;
  box-shadow: var(--shadow-lg); position: relative;
  border: 1px solid var(--glass-border);
  animation: modalIn 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

@keyframes modalIn {
  from { opacity: 0; transform: scale(0.95) translateY(10px); }
  to   { opacity: 1; transform: scale(1) translateY(0); }
}

.modal-close {
  position: absolute; top: 16px; right: 18px;
  background: none; border: none; cursor: pointer;
  color: var(--text-muted); transition: color 0.2s;
  padding: 4px; border-radius: 8px;
}

.modal-close:hover {
  color: var(--accent);
  background: rgba(74, 222, 128, 0.08);
}

.modal h2 { font-size: 1.4rem; margin-bottom: 18px; color: #fff; }
.modal .detail-row { margin: 10px 0; font-size: 0.93rem; color: var(--text-secondary); }
.modal .detail-label { font-weight: 600; color: var(--accent); }

/* ============ Footer ============ */
.footer {
  text-align: center; padding: 32px; color: var(--text-muted);
  font-size: 0.82rem;
  border-top: 1px solid rgba(74, 222, 128, 0.06);
}

/* ============ Responsive ============ */
@media (max-width: 768px) {
  .hero h1 { font-size: 1.8rem; }
  .header-inner { flex-wrap: wrap; gap: 8px; }
  .nav a { padding: 6px 12px; font-size: 0.8rem; }
  .cards-grid { grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); }
  #campusMap { height: 320px; }

  /* Degrade glass to solid on mobile for performance */
  .plant-card, .result-card, .upload-zone, .collection-item,
  .stat-card, .map-wrapper, .modal, .header {
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
  }
  .plant-card { background: rgba(12, 26, 16, 0.9); }
  .upload-zone { background: rgba(12, 26, 16, 0.9); }
  .result-card { background: rgba(12, 26, 16, 0.9); }
  .header { background: rgba(6, 15, 8, 0.95); }
}
```

- [ ] **Step 2: Commit**

```bash
git add data/style.css
git commit -m "feat: rewrite style.css for Glass Garden theme"
```

---

### Task 3: Update app.js

**Files:**
- Modify: `data/app.js`

**Interfaces:**
- Consumes: `index.html` with `<canvas id="fireflyCanvas">` hero element
- Produces: Firefly particle animation, dark map tiles, no theme-switching logic

- [ ] **Step 1: Remove theme-related code and update DOMContentLoaded**

In `data/app.js`, make these changes:

**A. Delete the theme state and functions (lines 115-143).** Remove:
```js
let currentTheme = localStorage.getItem('campusPlantTheme') || 'day';
```
and
```js
function applyTheme() {
  document.documentElement.setAttribute('data-theme', currentTheme);
  localStorage.setItem('campusPlantTheme', currentTheme);
}

function toggleTheme() {
  currentTheme = currentTheme === 'day' ? 'night' : 'day';
  applyTheme();
  if (mapInstance) {
    mapInstance.invalidateSize();
  }
  showToast(currentTheme === 'night' ? '🌙 已切换到夜间模式' : '☀️ 已切换到日间模式');
}
```

**B. In `DOMContentLoaded` callback, replace:**
```js
document.addEventListener('DOMContentLoaded', () => {
  applyTheme();
  renderEncyclopedia();
  renderCollection();
  setupDragDrop();
  initMap();
});
```

With:
```js
document.addEventListener('DOMContentLoaded', () => {
  renderEncyclopedia();
  renderCollection();
  setupDragDrop();
  initMap();
  initFireflies();
});
```

**C. Delete the MutationObserver for dark tiles (lines 448-454).** Remove:
```js
const observer = new MutationObserver(() => {
  const isNight = document.documentElement.getAttribute('data-theme') === 'night';
  document.querySelectorAll('.leaflet-tile').forEach(t => {
    t.style.filter = isNight ? 'brightness(0.5) invert(1) hue-rotate(180deg) saturate(0.3)' : '';
  });
});
observer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
```

**D. In `initMap()`, change the tile layer URL.** Replace:
```js
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap contributors | 绿色校园',
  maxZoom: 19
}).addTo(mapInstance);
```

With:
```js
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a> &copy; <a href="https://carto.com/">CARTO</a>',
  maxZoom: 19
}).addTo(mapInstance);
```

**E. Also in `initMap()`, update marker icons to have glow effect.** Replace the marker icon HTML:
```js
const icon = L.divIcon({
  html: `<div style="background:${markerColors[p.id] || '#66bb6a'};width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 0 12px ${markerColors[p.id] || '#66bb6a'},0 0 24px ${markerColors[p.id] || '#66bb6a'}66;border:2px solid rgba(255,255,255,0.25);"><span style="font-size:14px;">${p.emoji}</span></div>`,
  iconSize: [28, 28],
  iconAnchor: [14, 14],
  popupAnchor: [0, -16]
});
```

**F. Add firefly particle animation function.** Append this at the end of `app.js` (before the keyboard event listener at the bottom):

```js
// ==================== FIREFLY PARTICLES ====================
function initFireflies() {
  const canvas = document.getElementById('fireflyCanvas');
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  let particles = [];
  const PARTICLE_COUNT = 50;
  let animId;

  function resize() {
    const hero = document.querySelector('.hero');
    canvas.width = hero.offsetWidth;
    canvas.height = hero.offsetHeight;
  }

  function createParticle() {
    return {
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      r: 1.2 + Math.random() * 2.2,
      vx: (Math.random() - 0.5) * 0.3,
      vy: (Math.random() - 0.5) * 0.3,
      phase: Math.random() * Math.PI * 2,
      speed: 0.005 + Math.random() * 0.015,
      baseAlpha: 0.15 + Math.random() * 0.4
    };
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    particles.forEach(p => {
      // Drift
      p.x += p.vx;
      p.y += p.vy;
      p.phase += p.speed;

      // Wrap around edges with padding
      const pad = 40;
      if (p.x < -pad) p.x = canvas.width + pad;
      if (p.x > canvas.width + pad) p.x = -pad;
      if (p.y < -pad) p.y = canvas.height + pad;
      if (p.y > canvas.height + pad) p.y = -pad;

      // Breathe
      const breathe = Math.sin(p.phase);
      const alpha = p.baseAlpha + breathe * 0.25;
      const radius = p.r + breathe * 0.6;

      // Draw glow layers
      const glow = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, radius * 4);
      glow.addColorStop(0, `rgba(74, 222, 128, ${alpha})`);
      glow.addColorStop(0.4, `rgba(74, 222, 128, ${alpha * 0.4})`);
      glow.addColorStop(1, 'rgba(74, 222, 128, 0)');

      ctx.beginPath();
      ctx.arc(p.x, p.y, radius * 4, 0, Math.PI * 2);
      ctx.fillStyle = glow;
      ctx.fill();

      // Core dot
      ctx.beginPath();
      ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(180, 255, 200, ${alpha + 0.2})`;
      ctx.fill();
    });

    animId = requestAnimationFrame(draw);
  }

  // Init
  resize();
  for (let i = 0; i < PARTICLE_COUNT; i++) {
    particles.push(createParticle());
  }
  draw();

  // Handle resize
  window.addEventListener('resize', () => {
    resize();
    // Redistribute particles after resize
    particles = particles.map(() => createParticle());
  });

  // Handle hero visibility (stop when not visible)
  const heroObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        if (!animId) draw();
      } else {
        if (animId) {
          cancelAnimationFrame(animId);
          animId = null;
        }
      }
    });
  }, { threshold: 0.1 });
  heroObserver.observe(document.querySelector('.hero'));
}
```

**G. Add card stagger reveal animation.** In the `renderEncyclopedia` function, after setting `grid.innerHTML`, add a stagger reveal. Replace the end of `renderEncyclopedia` (after `.join('')`) to add:

```js
function renderEncyclopedia() {
  const grid = document.getElementById('cardsGrid');
  grid.innerHTML = PLANTS.map(p => {
    const collected = isCollected(p.id);
    return `
    <div class="plant-card" id="card-${p.id}">
      <div class="card-img" style="background:linear-gradient(135deg, ${p.color}33, ${p.color}66);">
        <span class="plant-emoji">${p.emoji}</span>
        <span class="card-badge">${p.name}</span>
      </div>
      <div class="card-body">
        <h3>${p.name}</h3>
        <div class="sci-name">${p.sciName}</div>
        <div class="info-row"><span class="info-icon">🌸</span> 花期：${p.bloom}</div>
        <div class="info-row"><span class="info-icon">📍</span> ${p.location}</div>
        <div class="info-row"><span class="info-icon">📝</span> ${p.desc.slice(0, 40)}...</div>
        <div class="card-actions">
          <button class="btn btn-primary btn-sm" onclick="openDetail('${p.id}')">详情</button>
          <button class="btn btn-sm ${collected ? 'btn-collected' : 'btn-outline'}"
                  id="checkin-btn-${p.id}"
                  onclick="toggleCheckIn('${p.id}')">
            ${collected ? '✅ 已打卡' : '⭐ 打卡'}
          </button>
        </div>
      </div>
    </div>`;
  }).join('');

  // Stagger reveal animation
  const cards = grid.querySelectorAll('.plant-card');
  cards.forEach((card, i) => {
    setTimeout(() => {
      card.classList.add('revealed');
    }, i * 50);
  });
  cards.forEach((card, i) => {
    card.style.transition = 'all 0.5s cubic-bezier(0.25, 0.46, 0.45, 0.94)';
    card.style.transitionDelay = `${i * 0.05}s`;
  });
}
```

- [ ] **Step 2: Verify the file is consistent**

Read `data/app.js` to confirm:
- No remaining references to `currentTheme`, `applyTheme`, `toggleTheme`, `data-theme`
- `initFireflies()` is called in DOMContentLoaded
- `initMap()` uses CartoDB dark tiles
- MutationObserver for tile filter is gone

- [ ] **Step 3: Commit**

```bash
git add data/app.js
git commit -m "feat: update app.js for Glass Garden - dark map, fireflies, remove theme toggle"
```

---

### Task 4: Final Verification

**Files:**
- No file changes — verification only

- [ ] **Step 1: Verify all three files are consistent**

Run a quick grep to confirm no stale references to old theme system:

```bash
cd e:/VSPython && grep -n "toggleTheme\|applyTheme\|currentTheme\|data-theme\|theme-toggle" data/app.js data/style.css data/index.html
```

Expected: no matches (or only in comments).

- [ ] **Step 2: Verify app.py still serves correctly**

```bash
cd e:/VSPython && grep -n "index.html\|style.css\|app.js" data/app.py
```

Expected: these files are still referenced by the Python server.

- [ ] **Step 3: Open in browser and visually inspect**

Start the server and open `http://localhost:<port>/data/index.html`. Check:
- Hero section shows firefly particles on dark background
- Header is glass-blurred with green dot logo
- Upload zone is glass-style with camera SVG
- Plant cards are glass-style with border glow on hover
- Map uses dark tiles with glowing markers
- Modal opens with glass style
- Toast has green left border and slides up
- Mobile viewport: glass effects degrade to solid colors
- All interactions work: upload, scan, result, check-in, encyclopedia, map, modal, collection

- [ ] **Step 4: Final commit if any fixes were needed**

If any visual tweaks were made during verification:

```bash
git add data/style.css data/app.js data/index.html
git commit -m "fix: visual polish after Glass Garden verification"
```
