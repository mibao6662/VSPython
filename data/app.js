/* ============================================================
   app.js — 绿色校园 · 植物识别与百科
   图片上传 · 模拟识别 · 百科卡片 · 地图标记 · 打卡收藏
   ============================================================ */

// ==================== DATA ====================
const PLANTS = [
  {
    id: 'cherry',
    name: '樱花',
    sciName: 'Cerasus serrulata',
    emoji: '🌸',
    color: '#f8bbd0',
    desc: '蔷薇科樱属植物，校园春季最具代表性的观赏树种。花开时如云似霞，是师生们最爱的春日打卡地。',
    bloom: '3月 – 4月',
    location: '图书馆南侧、樱花大道',
    lat: 30.2635, lng: 120.1235,
    detail: '樱花为落叶乔木，高可达15米。树皮暗褐色，光滑。叶片椭圆状倒卵形，边缘有锯齿。花每支三五朵，成伞状花序，花色多为白色、粉红色，先叶开放或与叶同放。校园内主要分布在图书馆南侧的樱花林和樱花大道沿线，每年3月下旬至4月上旬为最佳观赏期。',
    features: ['春季开花', '先花后叶', '花期约2周', '喜阳光']
  },
  {
    id: 'ginkgo',
    name: '银杏',
    sciName: 'Ginkgo biloba',
    emoji: '🍂',
    color: '#ffe082',
    desc: '银杏科银杏属的"活化石"，树形优美，秋季叶片金黄灿烂，是校园最具标志性的树种之一。',
    bloom: '4月 – 5月',
    location: '主教学楼前、银杏广场',
    lat: 30.2642, lng: 120.1218,
    detail: '银杏为落叶大乔木，胸径可达4米。幼树树皮近平滑，浅灰色，大树之皮灰褐色，不规则纵裂。叶扇形，有长柄，淡绿色，秋季转为金黄色。校园内的银杏主要分布在主教学楼前的银杏广场，共有30余株，树龄超过50年，是学校的标志性景观。',
    features: ['活化石', '秋季金黄', '寿命极长', '抗污染']
  },
  {
    id: 'camphor',
    name: '香樟',
    sciName: 'Cinnamomum camphora',
    emoji: '🌳',
    color: '#a5d6a7',
    desc: '樟科樟属常绿大乔木，全株散发特有清香，是校园最常见的行道树和庭荫树。',
    bloom: '4月 – 6月',
    location: '教学区主干道、行政楼周边',
    lat: 30.2648, lng: 120.1225,
    detail: '香樟为常绿大乔木，高可达30米。树冠广卵形，枝、叶及木材均有樟脑气味。叶片互生，卵状椭圆形，薄革质。圆锥花序腋生，花绿白色或黄绿色。校园内的香樟遍布教学区主干道两侧，形成天然的绿色长廊，是同学们往返教室途中最熟悉的风景。',
    features: ['常绿乔木', '全株有香气', '可提取樟脑', '耐修剪']
  },
  {
    id: 'osmanthus',
    name: '桂花',
    sciName: 'Osmanthus fragrans',
    emoji: '🌼',
    color: '#fff9c4',
    desc: '木犀科木犀属常绿灌木或小乔木，花开时香气四溢，是校园秋季最具辨识度的植物。',
    bloom: '9月 – 10月',
    location: '学生宿舍区、桂花园',
    lat: 30.2630, lng: 120.1242,
    detail: '桂花为常绿灌木或小乔木，高3-5米。树皮灰褐色。叶片革质，椭圆形或椭圆状披针形。聚伞花序簇生于叶腋，花小，黄白色或橙黄色，极芳香。校园内的桂花集中分布在学生宿舍区周边和专门的桂花园，每到秋季花开时节，整个校园都弥漫着桂花的甜香。',
    features: ['秋季开花', '香气浓郁', '可食用', '常绿']
  },
  {
    id: 'wisteria',
    name: '紫藤',
    sciName: 'Wisteria sinensis',
    emoji: '💜',
    color: '#ce93d8',
    desc: '豆科紫藤属落叶攀援藤本，紫色花序如瀑布般垂挂，是校园花园走廊的标志性景观。',
    bloom: '4月 – 5月',
    location: '花园长廊、湖边凉亭',
    lat: 30.2625, lng: 120.1230,
    detail: '紫藤为落叶攀援缠绕性大藤本植物。茎左旋，枝较粗壮。奇数羽状复叶，小叶纸质。总状花序生于去年生枝顶，下垂，长15-30厘米，花密集，紫色或深紫色，有芳香。校园内的紫藤主要攀附在花园长廊和湖边凉亭的廊架上，春季花开时形成浪漫的紫色花廊。',
    features: ['攀援藤本', '紫色花序', '芳香', '寿命长']
  },
  {
    id: 'lotus',
    name: '荷花',
    sciName: 'Nelumbo nucifera',
    emoji: '🪷',
    color: '#f48fb1',
    desc: '睡莲科莲属多年生水生植物，出淤泥而不染，是校园荷塘的灵魂所在。',
    bloom: '6月 – 9月',
    location: '校园荷塘、镜月湖',
    lat: 30.2638, lng: 120.1248,
    detail: '荷花为多年生水生草本花卉。根状茎横生，肥厚，节间膨大。叶圆形，盾状，直径25-90厘米。花单生于花梗顶端，直径10-20厘米，有单瓣、复瓣、重瓣等类型，花色有白、粉、深红等。校园荷塘位于镜月湖东南角，夏季荷花盛开，"接天莲叶无穷碧"的景象令人心旷神怡。',
    features: ['水生植物', '夏季开花', '晨开暮闭', '全身是宝']
  },
  {
    id: 'plum',
    name: '梅花',
    sciName: 'Prunus mume',
    emoji: '🏵️',
    color: '#ef9a9a',
    desc: '蔷薇科杏属小乔木，凌寒独自开，是校园早春的第一抹亮色。',
    bloom: '1月 – 3月',
    location: '梅园小山坡、北门入口',
    lat: 30.2650, lng: 120.1220,
    detail: '梅花为小乔木，稀灌木，高4-10米。树皮浅灰色或带绿色，平滑。叶片卵形或椭圆形，叶缘有细锯齿。花单生或有时2朵同生于一芽内，先于叶开放，直径2-2.5厘米，香味浓。校园梅园位于北门入口附近的小山坡上，共有20多个品种，是冬日校园里最美的风景线。',
    features: ['冬季开花', '傲雪凌霜', '香气清幽', '品种丰富']
  },
  {
    id: 'azalea',
    name: '杜鹃花',
    sciName: 'Rhododendron simsii',
    emoji: '🌺',
    color: '#e57373',
    desc: '杜鹃花科杜鹃属灌木，花开时节漫山红遍，是校园春季最热烈的色彩。',
    bloom: '4月 – 6月',
    location: '图书馆东侧花坛、各绿化带',
    lat: 30.2640, lng: 120.1240,
    detail: '杜鹃花为落叶或半常绿灌木，高2-5米。分枝多而纤细，密被棕褐色糙伏毛。叶革质，卵形或椭圆状卵形。花2-6朵簇生枝顶，花冠漏斗形，鲜红色、玫瑰色或暗红色。校园内的杜鹃花广泛分布在各个绿化带和花坛中，尤以图书馆东侧花坛的杜鹃最为壮观。',
    features: ['春季开花', '花色艳丽', '品种多样', '耐阴']
  }
];

// ==================== STATE ====================
let collection = JSON.parse(localStorage.getItem('campusPlantCollection') || '[]');
let currentRecognizedPlant = null;
let mapInstance = null;
let mapMarkers = [];

// ==================== INIT ====================
document.addEventListener('DOMContentLoaded', () => {
  renderEncyclopedia();
  renderCollection();
  setupDragDrop();
  initMap();
  initFireflies();
});

// ==================== SCROLL ====================
function scrollToSection(id) {
  const el = document.getElementById(id);
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  document.querySelectorAll('.nav a').forEach(a => a.classList.remove('active'));
  const link = document.querySelector(`.nav a[onclick*="${id}"]`);
  if (link) link.classList.add('active');
}

// ==================== DRAG & DROP ====================
function setupDragDrop() {
  const zone = document.getElementById('uploadZone');

  ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(evt => {
    zone.addEventListener(evt, e => { e.preventDefault(); e.stopPropagation(); });
  });

  ['dragenter', 'dragover'].forEach(evt => {
    zone.addEventListener(evt, () => zone.classList.add('drag-over'));
  });

  ['dragleave', 'drop'].forEach(evt => {
    zone.addEventListener(evt, () => zone.classList.remove('drag-over'));
  });

  zone.addEventListener('drop', e => {
    const files = e.dataTransfer.files;
    if (files.length) processFile(files[0]);
  });
}

function handleFileSelect(event) {
  const file = event.target.files[0];
  if (file) processFile(file);
}

function processFile(file) {
  if (!file.type.startsWith('image/')) {
    showToast('⚠️ 请上传图片文件');
    return;
  }

  const reader = new FileReader();
  reader.onload = e => {
    document.getElementById('previewImg').src = e.target.result;
    document.getElementById('previewArea').classList.add('show');
    document.getElementById('resultCard').classList.remove('show');
    startScanning();
  };
  reader.readAsDataURL(file);
}

// ==================== SCANNING & RECOGNITION ====================
function startScanning() {
  const scanning = document.getElementById('scanning');
  scanning.classList.add('active');

  // Simulated analysis steps for realism
  const steps = ['🔍 分析叶片形态特征...', '🎨 提取花色分布数据...', '📐 比对花序结构...', '🔬 计算特征向量...'];
  const textEl = scanning.querySelector('.scan-text');
  let stepIdx = 0;
  const stepInterval = setInterval(() => {
    stepIdx++;
    if (stepIdx < steps.length) {
      textEl.textContent = steps[stepIdx];
    }
  }, 500);

  setTimeout(() => {
    clearInterval(stepInterval);
    textEl.textContent = '🔍 AI 正在识别植物特征...';
    scanning.classList.remove('active');
    simulateRecognition();
  }, 2000 + Math.random() * 600);
}

/**
 * Parse a hex color like '#f8bbd0' → { r, g, b }
 */
function hexToRgb(hex) {
  const v = parseInt(hex.replace('#', ''), 16);
  return { r: (v >> 16) & 255, g: (v >> 8) & 255, b: v & 255 };
}

/**
 * Euclidean distance between two RGB colors (weighted for human perception)
 */
function colorDistance(a, b) {
  const dr = (a.r - b.r) * 0.30;  // red channel weight
  const dg = (a.g - b.g) * 0.59;  // green — human eye is most sensitive
  const db = (a.b - b.b) * 0.11;  // blue
  return Math.sqrt(dr * dr + dg * dg + db * db);
}

/**
 * Sample dominant color from an image using canvas.
 * Uses a grid-sampling approach (every Nth pixel) for performance.
 */
function sampleDominantColor(imageEl, callback) {
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  const maxDim = 100; // scale down for perf
  const scale = Math.min(maxDim / imageEl.naturalWidth, maxDim / imageEl.naturalHeight);
  canvas.width  = Math.floor(imageEl.naturalWidth  * scale);
  canvas.height = Math.floor(imageEl.naturalHeight * scale);
  ctx.drawImage(imageEl, 0, 0, canvas.width, canvas.height);

  const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
  let totalR = 0, totalG = 0, totalB = 0, count = 0;

  // Sample every 4th pixel for speed
  for (let i = 0; i < data.length; i += 16) {
    totalR += data[i];
    totalG += data[i + 1];
    totalB += data[i + 2];
    count++;
  }

  callback({ r: Math.round(totalR / count), g: Math.round(totalG / count), b: Math.round(totalB / count) });
}

function simulateRecognition() {
  const previewImg = document.getElementById('previewImg');

  // If image is loaded, sample its colors; otherwise fall back to random
  if (previewImg.complete && previewImg.naturalWidth > 0) {
    sampleDominantColor(previewImg, (dominantColor) => {
      // Find best-matching plant by color distance
      let bestPlant = null;
      let bestDist = Infinity;
      const scores = [];

      PLANTS.forEach(p => {
        const plantColor = hexToRgb(p.color);
        const dist = colorDistance(dominantColor, plantColor);
        scores.push({ plant: p, dist });
        if (dist < bestDist) {
          bestDist = dist;
          bestPlant = p;
        }
      });

      // Map color distance to confidence (max distance ~250 in weighted space)
      // Closer match = higher confidence
      const maxPossibleDist = 150;
      const confidence = Math.round(100 - (bestDist / maxPossibleDist) * 40);
      const clampedConf = Math.min(98, Math.max(65, confidence));

      // Sometimes give runner-up to simulate uncertainty when close
      const sorted = scores.sort((a, b) => a.dist - b.dist);
      let finalPlant = bestPlant;
      // If top 2 are within 20 distance units, randomly pick between them
      if (sorted.length >= 2 && (sorted[1].dist - sorted[0].dist) < 20) {
        finalPlant = Math.random() < 0.35 ? sorted[1].plant : sorted[0].plant;
      }

      showRecognitionResult(finalPlant, clampedConf);
    });
  } else {
    // Fallback: randomly pick
    const plant = PLANTS[Math.floor(Math.random() * PLANTS.length)];
    showRecognitionResult(plant, Math.round(75 + Math.random() * 15));
  }
}

function showRecognitionResult(plant, confidence) {
  currentRecognizedPlant = plant;

  document.getElementById('resultName').textContent = plant.emoji + ' ' + plant.name;
  document.getElementById('resultConfidence').textContent = '置信度 ' + confidence + '%';
  document.getElementById('resultDesc').textContent = plant.desc;
  document.getElementById('resultMeta').innerHTML = `
    <span>🌸 花期：${plant.bloom}</span>
    <span>📍 ${plant.location}</span>
  `;
  document.getElementById('resultCard').classList.add('show');
  document.getElementById('resultCard').scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function checkInFromResult() {
  if (!currentRecognizedPlant) return;
  toggleCheckIn(currentRecognizedPlant.id);
}

// ==================== ENCYCLOPEDIA ====================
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
          <button class="btn btn-primary btn-sm" onclick="openDetail('${p.id}')">📖 详情</button>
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
}

// ==================== MODAL ====================
function openDetail(plantId) {
  const p = PLANTS.find(x => x.id === plantId);
  if (!p) return;

  document.getElementById('modalContent').innerHTML = `
    <div style="text-align:center;font-size:4rem;margin-bottom:12px;">${p.emoji}</div>
    <h2>${p.name} <small style="font-style:italic;font-weight:400;color:var(--text-muted);">${p.sciName}</small></h2>
    <div class="detail-row"><span class="detail-label">🌸 花期：</span>${p.bloom}</div>
    <div class="detail-row"><span class="detail-label">📍 校园分布：</span>${p.location}</div>
    <div class="detail-row"><span class="detail-label">📝 简介：</span>${p.desc}</div>
    <div class="detail-row"><span class="detail-label">📋 详细介绍：</span>${p.detail}</div>
    <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;">
      ${p.features.map(f => `<span style="background:var(--tag-bg);color:var(--tag-text);padding:4px 12px;border-radius:12px;font-size:0.82rem;">🏷️ ${f}</span>`).join('')}
    </div>
    <div style="margin-top:20px;">
      <button class="btn btn-primary" onclick="toggleCheckIn('${p.id}');closeModalDirect();">
        ${isCollected(p.id) ? '✅ 已收藏' : '⭐ 打卡收藏'}
      </button>
    </div>
  `;
  document.getElementById('modalOverlay').classList.add('show');
}

function closeModal(e) {
  if (e.target === document.getElementById('modalOverlay')) {
    document.getElementById('modalOverlay').classList.remove('show');
  }
}

function closeModalDirect() {
  document.getElementById('modalOverlay').classList.remove('show');
}

// ==================== MAP ====================
function initMap() {
  mapInstance = L.map('campusMap').setView([30.2638, 120.1232], 16);

  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a> &copy; <a href="https://carto.com/">CARTO</a>',
    maxZoom: 19
  }).addTo(mapInstance);

  const markerColors = {
    cherry: '#f48fb1', ginkgo: '#ffb300', camphor: '#66bb6a',
    osmanthus: '#ffa726', wisteria: '#ab47bc', lotus: '#ec407a',
    plum: '#ef5350', azalea: '#e53935'
  };

  PLANTS.forEach(p => {
    const icon = L.divIcon({
      html: `<div style="background:${markerColors[p.id] || '#66bb6a'};width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 0 12px ${markerColors[p.id] || '#66bb6a'},0 0 24px ${markerColors[p.id] || '#66bb6a'}66;border:2px solid rgba(255,255,255,0.25);"><span style="font-size:14px;">${p.emoji}</span></div>`,
      iconSize: [28, 28],
      iconAnchor: [14, 14],
      popupAnchor: [0, -16]
    });

    const marker = L.marker([p.lat, p.lng], { icon }).addTo(mapInstance);
    marker.bindPopup(`
      <div style="font-family:'PingFang SC','Microsoft YaHei',sans-serif;min-width:160px;">
        <strong style="font-size:1.1rem;">${p.emoji} ${p.name}</strong><br>
        <small style="color:#888;"><em>${p.sciName}</em></small><br>
        <span>🌸 ${p.bloom}</span><br>
        <span>📍 ${p.location}</span><br>
        <button onclick="window._openMapDetail('${p.id}')"
                style="margin-top:8px;background:#388e3c;color:#fff;border:none;padding:6px 14px;border-radius:14px;cursor:pointer;font-size:0.85rem;">
          📖 查看详情
        </button>
      </div>
    `);
    mapMarkers.push(marker);
  });

  window._openMapDetail = (id) => {
    mapInstance.closePopup();
    openDetail(id);
  };

  document.getElementById('mapLegend').innerHTML = PLANTS.map(p => `
    <div class="map-legend-item">
      <div class="map-legend-dot" style="background:${markerColors[p.id] || '#66bb6a'};color:${markerColors[p.id] || '#66bb6a'};"></div>
      ${p.emoji} ${p.name}
    </div>
  `).join('');

  setTimeout(() => mapInstance.invalidateSize(), 300);
}

// ==================== COLLECTION ====================
function isCollected(plantId) {
  return collection.some(c => c.plantId === plantId);
}

function toggleCheckIn(plantId) {
  const plant = PLANTS.find(p => p.id === plantId);
  if (!plant) return;

  if (isCollected(plantId)) {
    collection = collection.filter(c => c.plantId !== plantId);
    showToast(`已取消 ${plant.emoji} ${plant.name} 的打卡`);
  } else {
    collection.push({ plantId, timestamp: new Date().toISOString() });
    showToast(`🎉 成功打卡 ${plant.emoji} ${plant.name}！`);
  }

  saveCollection();
  // Update only the affected card's button instead of full re-render
  const btn = document.getElementById(`checkin-btn-${plantId}`);
  if (btn) {
    const collected = isCollected(plantId);
    btn.className = `btn btn-sm ${collected ? 'btn-collected' : 'btn-outline'}`;
    btn.textContent = collected ? '✅ 已打卡' : '⭐ 打卡';
  }
  renderCollection();
}

function saveCollection() {
  localStorage.setItem('campusPlantCollection', JSON.stringify(collection));
}

function renderCollection() {
  const grid = document.getElementById('collectionGrid');
  const stats = document.getElementById('collectionStats');
  const totalPlants = PLANTS.length;
  const collectedCount = collection.length;

  stats.innerHTML = `
    <div class="stat-card">
      <div class="stat-num">${collectedCount}</div>
      <div class="stat-label">已打卡</div>
    </div>
    <div class="stat-card">
      <div class="stat-num">${totalPlants}</div>
      <div class="stat-label">校园植物总数</div>
    </div>
    <div class="stat-card">
      <div class="stat-num">${totalPlants - collectedCount}</div>
      <div class="stat-label">待发现</div>
    </div>
    <div class="stat-card">
      <div class="stat-num">${totalPlants > 0 ? Math.round(collectedCount / totalPlants * 100) : 0}%</div>
      <div class="stat-label">探索进度</div>
    </div>
  `;

  if (collection.length === 0) {
    grid.innerHTML = `
      <div class="empty-collection">
        <div class="empty-icon">📸</div>
        <p>还没有打卡记录</p>
        <p style="font-size:0.85rem;">上传植物照片或点击百科卡片中的"⭐ 打卡"开始你的校园植物探索之旅吧！</p>
      </div>
    `;
    return;
  }

  grid.innerHTML = collection
    .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
    .map(c => {
      const plant = PLANTS.find(p => p.id === c.plantId);
      if (!plant) return '';
      const date = new Date(c.timestamp);
      const dateStr = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
      return `
        <div class="collection-item" onclick="openDetail('${plant.id}')">
          <div class="coll-emoji">${plant.emoji}</div>
          <div class="coll-name">${plant.name}</div>
          <div class="coll-date">📅 ${dateStr}</div>
          <div class="coll-badge">✅ 已打卡</div>
        </div>
      `;
    }).join('');
}

// ==================== TOAST ====================
function showToast(msg) {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.classList.add('show');
  clearTimeout(toast._timeout);
  toast._timeout = setTimeout(() => toast.classList.remove('show'), 2200);
}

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

// ==================== KEYBOARD ====================
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeModalDirect();
});
