/* ==========================================================================
   2026東京暨湯澤滑雪之旅 - Interactive App Controller
   ========================================================================== */

(function () {
  "use strict";

  const DATA = window.TRIP_DATA;
  if (!DATA) {
    console.error("TRIP_DATA not found!");
    return;
  }

  // State
  let activeDay = "day1"; // "all" or "day1".."day7"
  let activeTeam = "all"; // "all" | "A" | "B"
  let activeDay4Plan = "C"; // "A" | "B" | "C" (C = full comparison / split-team view)
  let activeSkiPlan = "planA";
  let activeMapLayer = "all"; // "all" | "day1".."day7" | "backup"
  let activeFoodFilter = "全部";
  let activeBudgetTier = "mid"; // "high" | "mid" | "low"
  let activeChecklistTab = 0;
  let activeCouponFilter = "all"; // "all" | "trip" | "saved" | category
  let couponSearchQuery = "";
  let activeSouvenirRecipient = "all"; // "all" | "male" | "female" | "dept" | "elder" | "cart"
  let activeSouvenirLocation = "all";

  let mapInstance = null;
  let mapMarkersLayer = null;
  let mapRoutesLayer = null;

  const CHECKLIST_STORAGE_KEY = "trip_202612_tokyo_checklist_v1";
  const THEME_STORAGE_KEY = "trip_202612_tokyo_theme_v1";
  const COUPON_STORAGE_KEY = "trip_202612_tokyo_saved_coupons_v1";
  const SOUVENIR_CART_KEY = "trip_202612_tokyo_souvenir_cart_v1";

  const LIFF_ID = "2013202637-aH2Ued7B";
  const LIFF_URL = "https://liff.line.me/2013202637-aH2Ued7B";
  let liffReady = false;
  let isLineClient = false;
  let initialDeepLinkTarget = "";

  // Extract section ID from #hash, ?go=section, or LINE ?liff.state=...
  function extractTargetSectionId() {
    const validIds = new Set([
      "festivals",
      "map-section",
      "ski-jr",
      "itinerary",
      "food-guide",
      "budget",
      "tax-free",
      "coupons",
      "souvenirs",
      "checklist",
    ]);

    const rawHash = (window.location.hash || "").replace(/^#\/?/, "").trim();
    if (validIds.has(rawHash)) return rawHash;

    const params = new URLSearchParams(window.location.search || "");
    const goParam = (params.get("go") || "").trim();
    if (validIds.has(goParam)) return goParam;

    let stateRaw = params.get("liff.state") || "";
    if (stateRaw) {
      try {
        stateRaw = decodeURIComponent(stateRaw);
      } catch {
        // keep as-is
      }
      const hashMatch = stateRaw.match(/#\/?([a-z0-9\-]+)/i);
      if (hashMatch && validIds.has(hashMatch[1])) return hashMatch[1];

      const goMatch = stateRaw.match(/[?&]go=([a-z0-9\-]+)/i);
      if (goMatch && validIds.has(goMatch[1])) return goMatch[1];

      const pathClean = stateRaw.replace(/^\/+/, "").split(/[?#]/)[0];
      if (validIds.has(pathClean)) return pathClean;
    }

    return "";
  }

  function scrollToTargetSection(targetId) {
    const id = targetId || extractTargetSectionId() || initialDeepLinkTarget;
    if (!id) return;
    const el = document.getElementById(id);
    if (!el) return;

    const doScroll = (behavior) => {
      const top = Math.max(0, el.getBoundingClientRect().top + window.scrollY - 72);
      window.scrollTo({ top, behavior });
    };

    requestAnimationFrame(() => doScroll("auto"));
    setTimeout(() => {
      doScroll("auto");
      if (id === "map-section" && mapInstance) {
        mapInstance.invalidateSize();
      }
    }, 350);
    setTimeout(() => doScroll("auto"), 900);
  }

  // Capture deep-link target immediately before liff.init() mutates URL
  initialDeepLinkTarget = extractTargetSectionId();

  // --------------------------------------------------------------------------
  // LINE LIFF Integration (Seamless in LINE + Regular Browsers)
  // --------------------------------------------------------------------------
  async function initLineLiff() {
    if (typeof window.liff === "undefined") return;
    try {
      await window.liff.init({ liffId: LIFF_ID });
      liffReady = true;
      isLineClient = Boolean(window.liff.isInClient());
      if (isLineClient) {
        setupLineClientHelpers();
      }
      // After liff.init() restores liff.state to hash/query via replaceState,
      // browsers do NOT auto-scroll — trigger explicit scroll now!
      const restoredTarget = extractTargetSectionId() || initialDeepLinkTarget;
      if (restoredTarget) {
        scrollToTargetSection(restoredTarget);
      }
    } catch (err) {
      console.warn("LIFF init skipped/fallback (normal browser or offline):", err);
    }
  }

  function setupLineClientHelpers() {
    const extBtn = document.getElementById("open-external-browser-btn");
    if (extBtn) {
      extBtn.style.display = "inline-flex";
      extBtn.addEventListener("click", () => {
        window.liff.openWindow({ url: window.location.href, external: true });
      });
    }

    // Intercept downloads (.kml / Full Map .png) and external target="_blank" links
    // so LINE's WebView opens native Google Maps / Safari / Chrome instead of getting stuck
    document.addEventListener("click", (e) => {
      const link = e.target.closest("a");
      if (!link) return;
      const href = link.getAttribute("href");
      if (!href || href.startsWith("#") || href.startsWith("javascript:")) return;

      const isDownload = link.hasAttribute("download");
      const isExternal = link.getAttribute("target") === "_blank" && /^https?:\/\//i.test(href);
      if (isDownload || isExternal) {
        e.preventDefault();
        try {
          const absUrl = new URL(href, window.location.href).href;
          window.liff.openWindow({ url: absUrl, external: true });
        } catch {
          window.open(href, "_blank", "noopener");
        }
      }
    });
  }

  async function shareTextToLine(text) {
    if (
      liffReady &&
      typeof window.liff !== "undefined" &&
      window.liff.isApiAvailable("shareTargetPicker") &&
      window.liff.isLoggedIn()
    ) {
      try {
        const res = await window.liff.shareTargetPicker([{ type: "text", text }]);
        if (res) return;
      } catch (err) {
        console.warn("shareTargetPicker fallback:", err);
      }
    }
    const shareUrl = `https://line.me/R/share?text=${encodeURIComponent(text)}`;
    if (liffReady && isLineClient && typeof window.liff !== "undefined") {
      window.liff.openWindow({ url: shareUrl, external: true });
    } else {
      window.open(shareUrl, "_blank", "noopener");
    }
  }

  // --------------------------------------------------------------------------
  // Theme & Snowfall
  // --------------------------------------------------------------------------
  function initThemeAndSnow() {
    const html = document.documentElement;
    const themeBtn = document.getElementById("toggle-theme-btn");
    const snowBtn = document.getElementById("toggle-snow-btn");

    const savedTheme = localStorage.getItem(THEME_STORAGE_KEY) || "dark";
    html.setAttribute("data-theme", savedTheme);
    themeBtn.textContent = savedTheme === "dark" ? "☀️ 亮色" : "🌙 深色";

    themeBtn.addEventListener("click", () => {
      const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
      html.setAttribute("data-theme", next);
      localStorage.setItem(THEME_STORAGE_KEY, next);
      themeBtn.textContent = next === "dark" ? "☀️ 亮色" : "🌙 深色";
    });

    snowBtn.addEventListener("click", () => {
      document.body.classList.toggle("snow-off");
      const off = document.body.classList.contains("snow-off");
      snowBtn.textContent = off ? "❄️ 開雪" : "❄️ 雪花";
    });

    startSnowfall();
  }

  function startSnowfall() {
    const canvas = document.getElementById("snow-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const flakes = Array.from({ length: 48 }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      r: Math.random() * 2.6 + 1.0,
      d: Math.random() * 0.7 + 0.3,
      vx: (Math.random() - 0.5) * 0.45,
    }));

    window.addEventListener("resize", () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    });

    function draw() {
      if (!document.body.classList.contains("snow-off")) {
        ctx.clearRect(0, 0, width, height);
        ctx.fillStyle =
          document.documentElement.getAttribute("data-theme") === "light"
            ? "rgba(56, 189, 248, 0.42)"
            : "rgba(255, 255, 255, 0.72)";
        ctx.beginPath();
        for (const f of flakes) {
          ctx.moveTo(f.x, f.y);
          ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
          f.y += f.d + 0.45;
          f.x += f.vx;
          if (f.y > height) {
            f.y = -5;
            f.x = Math.random() * width;
          }
          if (f.x > width) f.x = 0;
          if (f.x < 0) f.x = width;
        }
        ctx.fill();
      }
      requestAnimationFrame(draw);
    }
    requestAnimationFrame(draw);
  }

  // --------------------------------------------------------------------------
  // Copy Address & Print & Lightbox
  // --------------------------------------------------------------------------
  function initUtilities() {
    const copyBtn = document.getElementById("copy-address-btn");
    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        const addr = "〒130-0003 東京都墨田区横川4-9-14";
        try {
          await navigator.clipboard.writeText(addr);
          copyBtn.textContent = "✅ 已複製：墨田区横川4-9-14";
          setTimeout(() => {
            copyBtn.textContent = "📋 複製民宿日文地址";
          }, 2200);
        } catch {
          window.prompt("請手動複製民宿地址：", addr);
        }
      });
    }

    const printBtn = document.getElementById("print-page-btn");
    if (printBtn) {
      printBtn.addEventListener("click", () => {
        const prev = activeDay;
        activeDay = "all";
        renderDayTabs();
        renderItinerary();
        setTimeout(() => {
          window.print();
          activeDay = prev;
          renderDayTabs();
          renderItinerary();
        }, 250);
      });
    }

    // Lightbox
    const modal = document.getElementById("lightbox-modal");
    const modalImg = document.getElementById("lightbox-img");
    const modalTitle = document.getElementById("lightbox-title");
    const modalCaption = document.getElementById("lightbox-caption");
    const modalDl = document.getElementById("lightbox-download");
    const modalClose = document.getElementById("lightbox-close");

    function openLightbox(src, title, caption) {
      modalImg.src = src;
      modalTitle.textContent = title || "圖片預覽";
      modalCaption.textContent = caption || "";
      modalDl.href = src;
      modal.classList.add("open");
    }

    document.querySelectorAll("[data-lightbox]").forEach((el) => {
      el.addEventListener("click", () => {
        openLightbox(
          el.getAttribute("data-lightbox"),
          el.getAttribute("alt"),
          el.getAttribute("data-caption")
        );
      });
    });

    document.querySelectorAll(".lightbox-trigger").forEach((btn) => {
      btn.addEventListener("click", () => {
        openLightbox(
          btn.getAttribute("data-src"),
          btn.getAttribute("data-title"),
          ""
        );
      });
    });

    modalClose.addEventListener("click", () => modal.classList.remove("open"));
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.classList.remove("open");
    });
  }

  // --------------------------------------------------------------------------
  // 2026 Winter Festivals
  // --------------------------------------------------------------------------
  function renderFestivals() {
    const grid = document.getElementById("festival-grid");
    if (!grid) return;
    grid.innerHTML = DATA.festivals
      .map(
        (f) => `
      <article class="festival-card">
        <img src="${f.image}" alt="${f.title}" class="festival-img" loading="lazy" />
        <div class="festival-body">
          <div class="festival-date">${f.dateBadge}</div>
          <h3 class="festival-title">${f.title}</h3>
          <p class="festival-meta">⏰ ${f.hours}</p>
          <p class="festival-meta">🎫 ${f.ticket}</p>
          <p class="festival-meta">${f.desc}</p>
          <div style="margin-top:auto;padding-top:0.35rem;">
            <span class="tag tag-verified">📅 安排於 ${f.dayTag}</span>
          </div>
        </div>
      </article>
    `
      )
      .join("");
  }

  // --------------------------------------------------------------------------
  // Interactive Leaflet Map
  // --------------------------------------------------------------------------
  const CAT_CONFIG = {
    hotel: { emoji: "🛏️", cls: "pin-hotel", label: "住宿點" },
    shopping: { emoji: "🛍️", cls: "pin-shopping", label: "商場購物" },
    restaurant: { emoji: "🍴", cls: "pin-restaurant", label: "餐廳美食" },
    attraction: { emoji: "🎡", cls: "pin-attraction", label: "景點樂園" },
    transport: { emoji: "🚆", cls: "pin-transport", label: "交通樞紐" },
  };

  function initMap() {
    const mapEl = document.getElementById("travel-map");
    if (!mapEl || typeof L === "undefined") return;

    mapInstance = L.map("travel-map", {
      center: [35.685, 139.77],
      zoom: 11,
      scrollWheelZoom: false,
    });

    L.tileLayer("https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png", {
      attribution: '&copy; <a href="https://maps.gsi.go.jp/development/ichiran.html">地理院タイル (GSI Japan)</a>',
      maxZoom: 18,
    }).addTo(mapInstance);

    mapMarkersLayer = L.layerGroup().addTo(mapInstance);
    mapRoutesLayer = L.layerGroup().addTo(mapInstance);

    renderMapControls();
    updateMapLayer("all");
  }

  function renderMapControls() {
    const dayBar = document.getElementById("map-day-filters");
    const regionBar = document.getElementById("map-region-jumps");

    const layers = [
      { id: "all", label: "🌐 顯示全部圖層" },
      ...DATA.days.map((d) => ({ id: d.id, label: d.shortLabel })),
      { id: "backup", label: "☔ 備案/神樂/雨天" },
    ];

    dayBar.innerHTML = layers
      .map(
        (l) =>
          `<button type="button" class="pill-btn ${
            activeMapLayer === l.id ? "active" : ""
          }" data-layer="${l.id}">${l.label}</button>`
      )
      .join("");

    dayBar.querySelectorAll("button").forEach((b) => {
      b.addEventListener("click", () => {
        activeMapLayer = b.getAttribute("data-layer");
        dayBar.querySelectorAll("button").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        updateMapLayer(activeMapLayer);
      });
    });

    const regions = [
      { label: "🏠 墨田民宿＆晴空塔", lat: 35.706, lng: 139.812, zoom: 14 },
      { label: "🏮 淺草＆麻布台六本木", lat: 35.685, lng: 139.765, zoom: 12 },
      { label: "🎆 台場＆豐洲", lat: 35.635, lng: 139.780, zoom: 14 },
      { label: "🏂 越後湯澤＆GALA/神樂", lat: 36.925, lng: 138.795, zoom: 12 },
      { label: "🌲 輕井澤", lat: 36.348, lng: 138.620, zoom: 13 },
      { label: "🎄 橫濱港未來＆中華街", lat: 35.448, lng: 139.640, zoom: 14 },
      { label: "🗻 關東＋湯澤全景", lat: 36.20, lng: 139.35, zoom: 8 },
    ];

    regionBar.innerHTML =
      `<span style="font-size:0.82rem;color:var(--text-muted);align-self:center;font-weight:700;">快速定位：</span>` +
      regions
        .map(
          (r) =>
            `<button type="button" class="pill-btn" data-lat="${r.lat}" data-lng="${r.lng}" data-zoom="${r.zoom}">${r.label}</button>`
        )
        .join("");

    regionBar.querySelectorAll("button").forEach((b) => {
      b.addEventListener("click", () => {
        mapInstance.flyTo(
          [parseFloat(b.dataset.lat), parseFloat(b.dataset.lng)],
          parseInt(b.dataset.zoom, 10),
          { duration: 0.7 }
        );
      });
    });
  }

  function updateMapLayer(layerId) {
    if (!mapInstance) return;
    mapMarkersLayer.clearLayers();
    mapRoutesLayer.clearLayers();

    const pinsToShow = DATA.mapPins.filter((p) => {
      if (layerId === "all") return true;
      return p.layers.includes(layerId);
    });

    const bounds = [];
    pinsToShow.forEach((p) => {
      const cfg = CAT_CONFIG[p.category] || CAT_CONFIG.attraction;
      const emoji = p.customEmoji || cfg.emoji;
      const icon = L.divIcon({
        className: "",
        html: `<div class="custom-emoji-pin ${cfg.cls}" title="${p.name}">${emoji}</div>`,
        iconSize: [34, 34],
        iconAnchor: [17, 17],
        popupAnchor: [0, -18],
      });

      const marker = L.marker([p.lat, p.lng], { icon });
      const imgHtml = p.image
        ? `<img src="${p.image}" alt="${p.name}" style="width:100%;height:110px;object-fit:cover;border-radius:6px;margin-bottom:6px;" />`
        : "";
      const ratingHtml = p.rating
        ? `<div style="color:#d97706;font-weight:700;font-size:12px;">⭐ ${p.rating} (${p.reviews}+ 則評論)</div>`
        : "";
      const gmapUrl = `https://www.google.com/maps/search/?api=1&query=${p.lat},${p.lng}`;

      marker.bindPopup(
        `<div style="min-width:215px;max-width:255px;font-family:'Noto Sans TC',sans-serif;line-height:1.45;">
          ${imgHtml}
          <div style="font-weight:800;font-size:14px;margin-bottom:2px;">${emoji} ${p.name}</div>
          ${ratingHtml}
          <div style="font-size:12px;color:#475569;margin:4px 0;">${p.summary}</div>
          <div style="font-size:11px;color:#0f172a;">⏰ ${p.hours || "依現場/官網公告"}</div>
          <a href="${gmapUrl}" target="_blank" rel="noopener" style="display:inline-block;margin-top:6px;padding:4px 9px;background:#0284c7;color:#fff;border-radius:4px;font-size:12px;font-weight:700;text-decoration:none;">📍 Google Maps 導航</a>
        </div>`
      );
      marker.addTo(mapMarkersLayer);
      bounds.push([p.lat, p.lng]);
    });

    // Routes
    const routesToShow = DATA.mapRoutes.filter(
      (r) => layerId === "all" || r.layer === layerId
    );
    routesToShow.forEach((r) => {
      L.polyline(r.coords, {
        color: r.color,
        weight: layerId === "all" ? 3 : 4.5,
        opacity: 0.8,
        dashArray: r.dashed ? "8, 6" : null,
      }).addTo(mapRoutesLayer);
    });

    if (bounds.length > 0 && layerId !== "all") {
      mapInstance.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
    } else if (layerId === "all") {
      mapInstance.setView([35.685, 139.77], 11);
    }
  }

  // --------------------------------------------------------------------------
  // 4-Tier Ski Decision Tree
  // --------------------------------------------------------------------------
  function renderSkiPlans() {
    const tabsEl = document.getElementById("ski-plan-tabs");
    const detailEl = document.getElementById("ski-plan-detail");
    if (!tabsEl || !detailEl) return;

    tabsEl.innerHTML = DATA.skiPlans
      .map(
        (p) => `
      <button type="button" class="ski-tab-btn ${
        activeSkiPlan === p.id ? "active" : ""
      }" data-plan="${p.id}">
        <span class="tier">${p.badge}</span>
        <span class="name">${p.title}</span>
      </button>
    `
      )
      .join("");

    tabsEl.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeSkiPlan = btn.getAttribute("data-plan");
        renderSkiPlans();
      });
    });

    const cur = DATA.skiPlans.find((p) => p.id === activeSkiPlan) || DATA.skiPlans[0];
    detailEl.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.75rem;margin-bottom:0.85rem;">
        <div>
          <span class="section-badge" style="margin-bottom:0.25rem;">${cur.badge}</span>
          <h4 style="font-size:1.18rem;">${cur.title}</h4>
        </div>
        <span class="tag tag-verified">${cur.openStatus}</span>
      </div>
      <p style="color:var(--text-secondary);margin-bottom:0.9rem;">${cur.triggerCondition}</p>
      <div class="venue-facts" style="margin-bottom:0.85rem;">
        <div class="fact-item"><strong>🚆 交通動線：</strong><span>${cur.transit}</span></div>
        <div class="fact-item"><strong>🎿 裝備＆教練：</strong><span>${cur.gearAndCoach}</span></div>
        <div class="fact-item"><strong>📅 Day 5 (12/21 一) 滑雪 D1：</strong><span>${cur.day4Plan}</span></div>
        <div class="fact-item"><strong>📅 Day 6 (12/22 二) 滑雪 D2：</strong><span>${cur.day5Plan}</span></div>
      </div>
      <div class="pitfall-box">⚠️ <strong>實戰提醒：</strong>${cur.warning}</div>
    `;
  }

  // --------------------------------------------------------------------------
  // 7-Day Itinerary & 8-Field Venue Cards
  // --------------------------------------------------------------------------
  function renderDayTabs() {
    const bar = document.getElementById("day-tabs-bar");
    if (!bar) return;

    bar.innerHTML =
      DATA.days
        .map(
          (d) => `
        <button type="button" class="day-tab ${
          activeDay === d.id ? "active" : ""
        }" data-day="${d.id}">${d.shortLabel}</button>
      `
        )
        .join("") +
      `<button type="button" class="day-tab ${
        activeDay === "all" ? "active" : ""
      }" data-day="all">📖 展開全部 7 天</button>`;

    bar.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDay = btn.getAttribute("data-day");
        activeTeam = "all";
        renderDayTabs();
        renderItinerary();
      });
    });
  }

  function renderVenueCard(v) {
    const cfg = CAT_CONFIG[v.category] || CAT_CONFIG.attraction;
    const gmapLink = `https://www.google.com/maps/search/?api=1&query=${v.lat},${v.lng}`;
    const ratingBadge = v.rating
      ? `<span class="venue-rating-badge">★ ${v.rating} (${v.reviews}+ 則)</span>`
      : "";
    const teamTag = v.team
      ? `<span class="tag tag-team">${v.team === "A" ? "🤖 A隊(家庭1鋼彈)" : "🍵 B隊(家庭2&3悠閒)"}</span>`
      : "";
    const planTag = v.planGroup
      ? `<span class="tag ${v.planGroup === "A" ? "tag-plan-a" : "tag-plan-b"}">${
          v.planGroup === "A" ? "🅰️ 方案A 澀谷・橫濱" : "🅱️ 方案B 輕井澤"
        }</span>`
      : "";
    const tagsHtml = (v.tags || [])
      .map((t) => `<span class="tag">${t}</span>`)
      .join("");

    return `
      <article class="venue-card">
        <div class="venue-media">
          <img src="${v.image}" alt="${v.name}" loading="lazy" />
          <span class="venue-time-badge">⏰ ${v.timeSlot}</span>
          <span class="venue-cat-badge">${cfg.emoji} ${cfg.label}</span>
          ${ratingBadge}
        </div>
        <div class="venue-body">
          <div class="venue-title-row">
            <h4 class="venue-title">${v.name}</h4>
          </div>
          <div class="tag-row">
            <span class="tag tag-verified">✓ 營業確認</span>
            ${teamTag}
            ${planTag}
            ${tagsHtml}
          </div>
          <p class="venue-desc">${v.description}</p>
          <div class="venue-facts">
            <div class="fact-item"><strong>📍 距離：</strong><span>${v.distance}</span></div>
            <div class="fact-item"><strong>💴 價格：</strong><span>${v.price}</span></div>
            <div class="fact-item"><strong>🕒 營業：</strong><span>${v.hours}</span></div>
            <div class="fact-item"><strong>🚆 交通：</strong><span>${v.transit}</span></div>
          </div>
          <div class="reviews-box">
            <div class="pros">👍 <strong>網友好評：</strong>${v.pros}</div>
            <div class="cons">👎 <strong>注意槽點：</strong>${v.cons}</div>
          </div>
          <div class="pitfall-box">⚠️ <strong>防雷避坑：</strong>${v.pitfall}</div>
          <div class="venue-footer">
            <a href="${gmapLink}" target="_blank" rel="noopener" class="btn btn-sm btn-primary">📍 Google Maps</a>
            ${
              v.officialUrl
                ? `<a href="${v.officialUrl}" target="_blank" rel="noopener" class="btn btn-sm btn-outline">🔗 官方資訊</a>`
                : ""
            }
          </div>
        </div>
      </article>
    `;
  }

  function renderItinerary() {
    const container = document.getElementById("itinerary-content");
    if (!container) return;

    const daysToRender =
      activeDay === "all"
        ? DATA.days
        : DATA.days.filter((d) => d.id === activeDay);

    container.innerHTML = daysToRender
      .map((day) => {
        const filteredItems = day.items.filter((item) => {
          if (day.hasDay4Plans && activeDay4Plan !== "C") {
            if (item.planGroup && item.planGroup !== activeDay4Plan) return false;
          }
          if (!day.hasSplitTeams || activeTeam === "all") return true;
          return !item.team || item.team === activeTeam;
        });

        const day4PlansHtml =
          day.hasDay4Plans && day.planOptions
            ? `
          <div class="team-switcher" role="group" aria-label="12/20 方案切換">
            <button type="button" class="team-btn day4-plan-btn ${activeDay4Plan === "C" ? "active" : ""}" data-d4plan="C">🔀 方案 C：雙城比較＆分隊全覽</button>
            <button type="button" class="team-btn day4-plan-btn ${activeDay4Plan === "A" ? "active" : ""}" data-d4plan="A">🅰️ 只看方案 A（澀谷＋橫濱）</button>
            <button type="button" class="team-btn day4-plan-btn ${activeDay4Plan === "B" ? "active" : ""}" data-d4plan="B">🅱️ 只看方案 B（輕井澤一日遊）</button>
          </div>
          <div class="plan-compare-grid">
            ${day.planOptions
              .map(
                (opt) => `
              <button type="button" class="plan-option-card ${activeDay4Plan === opt.id ? "active" : ""}" data-d4plan="${opt.id}">
                <div class="plan-option-head">
                  <span class="plan-badge">${opt.badge}</span>
                </div>
                <strong style="font-size:0.95rem;color:var(--text-primary);">${opt.title}</strong>
                <div class="plan-meta-row">
                  <span class="plan-meta-pill">🚄 ${opt.jrValue}</span>
                  <span class="plan-meta-pill">⚡ ${opt.energy}</span>
                </div>
                <p>${opt.summary}</p>
                <div class="plan-option-warn">${opt.warning}</div>
              </button>`
              )
              .join("")}
          </div>`
            : "";

        const teamSwitcherHtml = day.hasSplitTeams
          ? `
          <div class="team-switcher" role="group" aria-label="分隊檢視切換">
            <button type="button" class="team-btn ${activeTeam === "all" ? "active" : ""}" data-team="all">👥 全部(合併對照)</button>
            <button type="button" class="team-btn ${activeTeam === "A" ? "active" : ""}" data-team="A">🤖 只看 A隊 (家庭1 鋼彈組)</button>
            <button type="button" class="team-btn ${activeTeam === "B" ? "active" : ""}" data-team="B">🍵 只看 B隊 (家庭2&3 悠閒組)</button>
          </div>`
          : "";

        return `
        <div class="day-block" style="margin-bottom:2.25rem;">
          <div class="day-banner">
            <div class="day-banner-top">
              <div>
                <span class="section-badge">${day.dateFull}</span>
                <h3 style="font-size:1.35rem;margin-bottom:0.35rem;">${day.title}</h3>
                <p style="font-size:0.9rem;color:var(--text-secondary);">🚆 <strong>最佳化動線：</strong>${day.optimizedRoute}</p>
              </div>
              <div style="display:flex;flex-direction:column;align-items:flex-end;gap:0.45rem;">
                <span class="tag tag-verified">${day.transportPassBadge}</span>
                <button type="button" class="btn btn-sm btn-line share-day-line-btn" data-day-id="${day.id}">📤 傳本日行程到 LINE</button>
              </div>
            </div>
            <div class="rain-box">
              ☔ <strong>本日雨天 / 無雪備案：</strong>${day.rainPlan}
            </div>
            ${day4PlansHtml}
            ${teamSwitcherHtml}
          </div>
          <div class="timeline-grid">
            ${filteredItems.map(renderVenueCard).join("")}
          </div>
        </div>`;
      })
      .join("");

    container.querySelectorAll(".team-btn:not(.day4-plan-btn)").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTeam = btn.getAttribute("data-team");
        renderItinerary();
      });
    });

    container.querySelectorAll("[data-d4plan]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDay4Plan = btn.getAttribute("data-d4plan");
        renderItinerary();
      });
    });

    container.querySelectorAll(".share-day-line-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const did = btn.getAttribute("data-day-id");
        const dayObj = DATA.days.find((d) => d.id === did);
        if (!dayObj) return;
        const shareItems =
          dayObj.hasDay4Plans && activeDay4Plan !== "C"
            ? dayObj.items.filter((it) => !it.planGroup || it.planGroup === activeDay4Plan)
            : dayObj.items;
        const stops = shareItems
          .slice(0, 7)
          .map((it) => `• ${it.timeSlot} ${it.name}`)
          .join("\n");
        const msg =
          `❄️【${dayObj.dateFull}】\n${dayObj.title}\n\n` +
          `🚆 動線：${dayObj.optimizedRoute}\n\n` +
          `📍 重點行程：\n${stops}\n\n` +
          `☔ 雨備/無雪：${dayObj.rainPlan}\n\n` +
          `🔗 完整攻略：${LIFF_URL}`;
        shareTextToLine(msg);
      });
    });
  }

  // --------------------------------------------------------------------------
  // Food Directory (All Google 4.0+ & 300+ reviews)
  // --------------------------------------------------------------------------
  function renderFoodDirectory() {
    const filterBar = document.getElementById("food-region-filters");
    const grid = document.getElementById("food-directory-grid");
    if (!filterBar || !grid) return;

    const allRestaurants = [];
    DATA.days.forEach((d) => {
      d.items.forEach((item) => {
        if (item.category === "restaurant") {
          let areaLabel = d.areaTag;
          if (item.planGroup === "A") areaLabel = "澀谷·橫濱";
          else if (item.planGroup === "B") areaLabel = "輕井澤·星野";
          else if (d.id === "day5" || d.id === "day6") areaLabel = "越後湯澤";
          allRestaurants.push({ ...item, area: areaLabel });
        }
      });
    });

    const areas = ["全部", ...new Set(allRestaurants.map((r) => r.area))];
    filterBar.innerHTML = areas
      .map(
        (a) =>
          `<button type="button" class="pill-btn ${
            activeFoodFilter === a ? "active" : ""
          }" data-area="${a}">${a}</button>`
      )
      .join("");

    filterBar.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeFoodFilter = btn.getAttribute("data-area");
        renderFoodDirectory();
      });
    });

    const list =
      activeFoodFilter === "全部"
        ? allRestaurants
        : allRestaurants.filter((r) => r.area === activeFoodFilter);

    grid.innerHTML = list.map(renderVenueCard).join("");
  }

  // --------------------------------------------------------------------------
  // 3-Tier Budget & 3-Family Splitter
  // --------------------------------------------------------------------------
  function renderBudget() {
    const cardsEl = document.getElementById("budget-tier-cards");
    const tableEl = document.getElementById("budget-breakdown-table");
    const splitEl = document.getElementById("family-split-grid");
    const fxInput = document.getElementById("input-fx");
    const flightInput = document.getElementById("input-flight");
    const hotelInput = document.getElementById("input-hotel");
    if (!cardsEl || !tableEl || !splitEl) return;

    const fx = Math.max(0.05, parseFloat(fxInput.value) || 0.215);
    const totalFlightTwd = Math.max(0, parseFloat(flightInput.value) || 72000);
    const totalHotelTwd = Math.max(0, parseFloat(hotelInput.value) || 78000);

    cardsEl.innerHTML = DATA.budgetTiers
      .map((t) => {
        const localGroupJpy = t.localPerAdultJpy * 5 + t.localPerChildJpy * 1;
        const totalTwd = Math.round(localGroupJpy * fx + totalFlightTwd + totalHotelTwd);
        return `
        <button type="button" class="tier-card ${
          activeBudgetTier === t.id ? "active" : ""
        }" data-tier="${t.id}">
          <div style="font-size:0.82rem;font-weight:700;color:var(--accent-ice);">${t.subtitle}</div>
          <h3 style="font-size:1.18rem;margin-top:0.2rem;">${t.name}</h3>
          <div class="tier-price">約 NT$ ${totalTwd.toLocaleString()}</div>
          <div style="font-size:0.8rem;color:var(--text-muted);margin-bottom:0.5rem;">全團6人總預算（含機酒＋當地）</div>
          <p style="font-size:0.84rem;color:var(--text-secondary);">${t.summary}</p>
        </button>`;
      })
      .join("");

    cardsEl.querySelectorAll("button").forEach((b) => {
      b.addEventListener("click", () => {
        activeBudgetTier = b.getAttribute("data-tier");
        renderBudget();
      });
    });

    const tier = DATA.budgetTiers.find((t) => t.id === activeBudgetTier) || DATA.budgetTiers[1];
    const rowsHtml = tier.breakdown
      .map((row) => {
        const twd = Math.round(row.groupJpy * fx);
        return `
        <tr>
          <td><strong>${row.category}</strong></td>
          <td>${row.detail}</td>
          <td>¥${row.groupJpy.toLocaleString()}</td>
          <td>NT$ ${twd.toLocaleString()}</td>
        </tr>`;
      })
      .join("");

    const localGroupJpy = tier.localPerAdultJpy * 5 + tier.localPerChildJpy * 1;
    const localGroupTwd = Math.round(localGroupJpy * fx);
    const grandTotalTwd = localGroupTwd + totalFlightTwd + totalHotelTwd;

    tableEl.innerHTML = `
      <div class="table-scroll">
        <table class="data-table">
          <thead>
            <tr>
              <th>項目類別</th>
              <th>${tier.name} 內容說明</th>
              <th>全團日圓 (6人)</th>
              <th>約合台幣 (匯率 ${fx})</th>
            </tr>
          </thead>
          <tbody>
            ${rowsHtml}
            <tr style="background:rgba(56,189,248,0.1);font-weight:700;">
              <td>🇯🇵 日本當地花費小計</td>
              <td>交通周遊券 + 滑雪/門票 + 7天餐飲 + 購物</td>
              <td>¥${localGroupJpy.toLocaleString()}</td>
              <td>NT$ ${localGroupTwd.toLocaleString()}</td>
            </tr>
            <tr>
              <td>✈️ 來回機票 (酷航+樂桃)</td>
              <td>依上方輸入總額拆算 (可自行修改實際刷卡金額)</td>
              <td>—</td>
              <td>NT$ ${totalFlightTwd.toLocaleString()}</td>
            </tr>
            <tr>
              <td>🛏️ 墨田橫川民宿 (6晚)</td>
              <td>依上方輸入總額拆算 (6人包棟/多房)</td>
              <td>—</td>
              <td>NT$ ${totalHotelTwd.toLocaleString()}</td>
            </tr>
            <tr style="background:rgba(245,158,11,0.16);font-weight:800;font-size:0.96rem;">
              <td>💎 總預算合計 (含機酒＋當地)</td>
              <td>平均每人約 NT$ ${Math.round(grandTotalTwd / 6).toLocaleString()}</td>
              <td>—</td>
              <td>NT$ ${grandTotalTwd.toLocaleString()}</td>
            </tr>
          </tbody>
        </table>
      </div>
    `;

    // Family Splitter (Adult weight = 1.0, 8yo Child local/flight weight ~0.68 for JR Pass/kids tickets/meals, hotel split by headcount 1/6 or 0.5)
    // Clear, transparent split: Flight+Hotel split equally per person (or 5.5 shares? Standard 6 heads for flight/lodging or explicit formula)
    const flightPerHead = totalFlightTwd / 6;
    const hotelPerHead = totalHotelTwd / 6;
    const adultLocalTwd = Math.round(tier.localPerAdultJpy * fx);
    const childLocalTwd = Math.round(tier.localPerChildJpy * fx);

    const fam1Total = Math.round(2 * (flightPerHead + hotelPerHead + adultLocalTwd) + (flightPerHead + hotelPerHead + childLocalTwd));
    const fam2Total = Math.round(2 * (flightPerHead + hotelPerHead + adultLocalTwd));
    const fam3Total = Math.round(1 * (flightPerHead + hotelPerHead + adultLocalTwd));

    splitEl.innerHTML = `
      <div class="family-box">
        <div style="font-size:0.8rem;font-weight:700;color:var(--accent-gold);">👨‍👩‍👦 家庭 1（2大 1小）</div>
        <div class="amt">NT$ ${fam1Total.toLocaleString()}</div>
        <p style="font-size:0.8rem;color:var(--text-secondary);">當地花費約 NT$ ${(2 * adultLocalTwd + childLocalTwd).toLocaleString()}（兒童JR券半價、紅磚市集免費、餐飲約6折）＋ 機酒 3 人份</p>
      </div>
      <div class="family-box">
        <div style="font-size:0.8rem;font-weight:700;color:var(--accent-gold);">👫 家庭 2（2大）</div>
        <div class="amt">NT$ ${fam2Total.toLocaleString()}</div>
        <p style="font-size:0.8rem;color:var(--text-secondary);">當地花費約 NT$ ${(2 * adultLocalTwd).toLocaleString()} ＋ 機酒 2 人份（每人約 NT$ ${Math.round(fam2Total / 2).toLocaleString()}）</p>
      </div>
      <div class="family-box">
        <div style="font-size:0.8rem;font-weight:700;color:var(--accent-gold);">🧑 家庭 3（1大）</div>
        <div class="amt">NT$ ${fam3Total.toLocaleString()}</div>
        <p style="font-size:0.8rem;color:var(--text-secondary);">當地花費約 NT$ ${adultLocalTwd.toLocaleString()} ＋ 機酒 1 人份（佔總預算 1/6 機酒分攤）</p>
      </div>
    `;
  }

  function initBudgetInputs() {
    ["input-fx", "input-flight", "input-hotel"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener("input", () => {
          renderBudget();
          if (id === "input-fx") renderSouvenirs();
        });
      }
    });
  }

  // --------------------------------------------------------------------------
  // Interactive Checklist
  // --------------------------------------------------------------------------
  function loadCheckedMap() {
    try {
      return JSON.parse(localStorage.getItem(CHECKLIST_STORAGE_KEY) || "{}");
    } catch {
      return {};
    }
  }

  function renderChecklist() {
    const tabsEl = document.getElementById("checklist-tabs");
    const itemsEl = document.getElementById("checklist-items");
    const progText = document.getElementById("checklist-progress-text");
    const progFill = document.getElementById("checklist-progress-fill");
    const resetBtn = document.getElementById("reset-checklist-btn");
    if (!tabsEl || !itemsEl) return;

    const checkedMap = loadCheckedMap();
    let totalItems = 0;
    let doneItems = 0;

    DATA.checklists.forEach((cat) => {
      cat.items.forEach((it) => {
        totalItems++;
        if (checkedMap[it.id] || (it.defaultChecked && checkedMap[it.id] !== false)) {
          doneItems++;
        }
      });
    });

    const pct = totalItems ? Math.round((doneItems / totalItems) * 100) : 0;
    progText.textContent = `已完成 ${doneItems} / ${totalItems} 項 (${pct}%)`;
    progFill.style.width = `${pct}%`;

    tabsEl.innerHTML = DATA.checklists
      .map(
        (cat, idx) =>
          `<button type="button" class="pill-btn ${
            activeChecklistTab === idx ? "active" : ""
          }" data-idx="${idx}">${cat.title}</button>`
      )
      .join("");

    tabsEl.querySelectorAll("button").forEach((b) => {
      b.addEventListener("click", () => {
        activeChecklistTab = parseInt(b.getAttribute("data-idx"), 10);
        renderChecklist();
      });
    });

    const curCat = DATA.checklists[activeChecklistTab] || DATA.checklists[0];
    itemsEl.innerHTML = curCat.items
      .map((it) => {
        const isChecked =
          checkedMap[it.id] !== undefined ? Boolean(checkedMap[it.id]) : Boolean(it.defaultChecked);
        return `
        <label class="check-item ${isChecked ? "checked" : ""}">
          <input type="checkbox" data-id="${it.id}" ${isChecked ? "checked" : ""} />
          <div>
            <div class="check-title" style="font-weight:700;font-size:0.92rem;">${it.label}</div>
            <div style="font-size:0.8rem;color:var(--text-secondary);">${it.note}</div>
          </div>
        </label>`;
      })
      .join("");

    itemsEl.querySelectorAll('input[type="checkbox"]').forEach((cb) => {
      cb.addEventListener("change", () => {
        const map = loadCheckedMap();
        map[cb.getAttribute("data-id")] = cb.checked;
        localStorage.setItem(CHECKLIST_STORAGE_KEY, JSON.stringify(map));
        renderChecklist();
      });
    });

    if (resetBtn && !resetBtn.dataset.bound) {
      resetBtn.dataset.bound = "1";
      resetBtn.addEventListener("click", () => {
        localStorage.removeItem(CHECKLIST_STORAGE_KEY);
        renderChecklist();
      });
    }
  }

  // --------------------------------------------------------------------------
  // Tourist Coupons Directory
  // --------------------------------------------------------------------------
  function loadSavedCoupons() {
    try {
      const parsed = JSON.parse(localStorage.getItem(COUPON_STORAGE_KEY) || "[]");
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function renderCoupons() {
    const filterEl = document.getElementById("coupon-filters");
    const gridEl = document.getElementById("coupon-grid");
    if (!filterEl || !gridEl || !Array.isArray(DATA.coupons)) return;

    const savedIds = loadSavedCoupons();
    const tripCount = DATA.coupons.filter((c) => c.tripMatch).length;

    const filters = [
      { id: "all", label: `🌐 全部 (${DATA.coupons.length})` },
      { id: "trip", label: `📍 本次行程必用 (${tripCount})` },
      { id: "saved", label: `⭐ 已收藏 (${savedIds.length})` },
      { id: "drugstore", label: "💊 藥妝美妝" },
      { id: "electronics", label: "🔌 電器＆唐吉訶德" },
      { id: "trip_malls", label: "🏬 行程商場＆Outlet" },
      { id: "dept_sports", label: "🛍️ 百貨＆滑雪裝備" },
      { id: "airport_pay", label: "✈️ 機場免稅＆支付" },
    ];

    filterEl.innerHTML = filters
      .map(
        (f) =>
          `<button type="button" class="pill-btn ${
            activeCouponFilter === f.id ? "active" : ""
          }" data-filter="${f.id}">${f.label}</button>`
      )
      .join("");

    filterEl.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCouponFilter = btn.getAttribute("data-filter");
        renderCoupons();
      });
    });

    const q = couponSearchQuery.trim().toLowerCase();
    const filtered = DATA.coupons.filter((c) => {
      if (activeCouponFilter === "trip" && !c.tripMatch) return false;
      if (activeCouponFilter === "saved" && !savedIds.includes(c.id)) return false;
      if (
        !["all", "trip", "saved"].includes(activeCouponFilter) &&
        c.category !== activeCouponFilter
      ) {
        return false;
      }
      if (!q) return true;
      const haystack = [
        c.name,
        c.categoryLabel,
        c.discountBadge,
        c.tripDay,
        c.stores,
        c.threshold,
        c.howToUse,
      ]
        .join(" ")
        .toLowerCase();
      return haystack.includes(q);
    });

    if (filtered.length === 0) {
      gridEl.innerHTML = `
        <div class="coupon-empty">
          ${
            activeCouponFilter === "saved"
              ? "目前尚未收藏任何優惠券！可點擊「🌐 全部」或「📍 本次行程必用」，再按卡片右上角「☆ 收藏常用」加入清單。"
              : "找不到符合條件的優惠券，請嘗試清除搜尋字詞或切換分類。"
          }
        </div>`;
      return;
    }

    gridEl.innerHTML = filtered
      .map((c) => {
        const isSaved = savedIds.includes(c.id);
        const searchBtnHtml = c.searchQuery
          ? `<a href="https://www.google.com/search?q=${encodeURIComponent(
              c.searchQuery
            )}" target="_blank" rel="noopener" class="btn btn-sm btn-outline">🔎 搜尋最新即時條碼</a>`
          : "";
        const officialBtnHtml = c.officialUrl
          ? `<a href="${c.officialUrl}" target="_blank" rel="noopener" class="btn btn-sm btn-primary">${
              c.officialLabel || "🔗 官方頁面"
            }</a>`
          : "";
        const secondaryBtnHtml = c.secondaryUrl
          ? `<a href="${c.secondaryUrl}" target="_blank" rel="noopener" class="btn btn-sm btn-outline">${
              c.secondaryLabel || "🔗 相關連結"
            }</a>`
          : "";

        return `
        <article class="coupon-card ${c.tripMatch ? "is-trip-match" : ""}">
          <div class="coupon-card-top">
            <div>
              <div class="tag-row" style="margin-bottom:0.35rem;">
                <span class="tag">${c.categoryLabel}</span>
                ${
                  c.tripMatch
                    ? `<span class="tag tag-team">📍 ${c.tripDay}</span>`
                    : ""
                }
              </div>
              <h3 class="coupon-title">${c.name}</h3>
            </div>
            <button type="button" class="coupon-save-btn ${
              isSaved ? "saved" : ""
            }" data-coupon-id="${c.id}">
              ${isSaved ? "★ 已收藏" : "☆ 收藏常用"}
            </button>
          </div>
          <span class="coupon-discount-badge">${c.discountBadge}</span>
          <div class="coupon-meta-list">
            <div class="coupon-meta-item"><strong>🏪 沿線/適用店：</strong><span>${c.stores}</span></div>
            <div class="coupon-meta-item"><strong>💴 優惠門檻：</strong><span>${c.threshold}</span></div>
            <div class="coupon-meta-item"><strong>📱 使用方式：</strong><span>${c.howToUse}</span></div>
            <div class="coupon-meta-item"><strong>📅 效期提醒：</strong><span>${c.validity}</span></div>
          </div>
          <div class="pitfall-box">${c.pitfall}</div>
          <div class="venue-footer">
            ${officialBtnHtml}
            ${secondaryBtnHtml}
            ${searchBtnHtml}
          </div>
        </article>`;
      })
      .join("");

    gridEl.querySelectorAll(".coupon-save-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("data-coupon-id");
        const cur = loadSavedCoupons();
        const next = cur.includes(id)
          ? cur.filter((x) => x !== id)
          : [...cur, id];
        localStorage.setItem(COUPON_STORAGE_KEY, JSON.stringify(next));
        renderCoupons();
      });
    });
  }

  function initCouponSearch() {
    const input = document.getElementById("coupon-search");
    if (!input) return;
    input.addEventListener("input", () => {
      couponSearchQuery = input.value;
      renderCoupons();
    });
  }

  // --------------------------------------------------------------------------
  // Souvenirs & Taiwan Customs Directory
  // --------------------------------------------------------------------------
  function loadSouvenirCart() {
    try {
      const parsed = JSON.parse(localStorage.getItem(SOUVENIR_CART_KEY) || "{}");
      return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : {};
    } catch {
      return {};
    }
  }

  function saveSouvenirCart(cart) {
    localStorage.setItem(SOUVENIR_CART_KEY, JSON.stringify(cart));
  }

  function renderSouvenirs() {
    const cartBar = document.getElementById("souvenir-cart-bar");
    const recEl = document.getElementById("souvenir-recipient-filters");
    const locEl = document.getElementById("souvenir-location-filters");
    const gridEl = document.getElementById("souvenir-grid");
    if (!cartBar || !recEl || !locEl || !gridEl || !Array.isArray(DATA.souvenirs)) return;

    const cart = loadSouvenirCart();
    const fxInput = document.getElementById("input-fx");
    const fx = Math.max(0.05, parseFloat(fxInput ? fxInput.value : 0.215) || 0.215);

    let totalBoxes = 0;
    let totalJpy = 0;
    let selectedKinds = 0;
    DATA.souvenirs.forEach((s) => {
      const qty = Math.max(0, parseInt(cart[s.id] || 0, 10));
      if (qty > 0) {
        selectedKinds++;
        totalBoxes += qty;
        totalJpy += qty * s.estJpy;
      }
    });
    const totalTwd = Math.round(totalJpy * fx);

    cartBar.innerHTML = `
      <div style="font-size:0.88rem;">
        🛒 <strong>伴手禮試算購物車：</strong>
        已選 <strong>${selectedKinds}</strong> 款・共 <strong>${totalBoxes}</strong> 份/盒，預估約
        <strong style="color:var(--accent-gold);">¥${totalJpy.toLocaleString()}</strong>
        <span style="color:var(--text-secondary);">（約 NT$ ${totalTwd.toLocaleString()}）</span>
      </div>
      <div style="display:flex;gap:0.5rem;flex-wrap:wrap;">
        <button type="button" id="view-cart-btn" class="btn btn-sm ${
          activeSouvenirRecipient === "cart" ? "btn-gold" : "btn-outline"
        }">🛒 只看已選清單 (${selectedKinds})</button>
        ${
          totalBoxes > 0
            ? `<button type="button" id="share-cart-line-btn" class="btn btn-sm btn-line">📤 傳採購清單到 LINE</button>
               <button type="button" id="clear-cart-btn" class="btn btn-sm btn-outline">🗑️ 清空試算</button>`
            : ""
        }
      </div>
    `;

    const viewCartBtn = document.getElementById("view-cart-btn");
    if (viewCartBtn) {
      viewCartBtn.addEventListener("click", () => {
        activeSouvenirRecipient = activeSouvenirRecipient === "cart" ? "all" : "cart";
        renderSouvenirs();
      });
    }
    const shareCartBtn = document.getElementById("share-cart-line-btn");
    if (shareCartBtn) {
      shareCartBtn.addEventListener("click", () => {
        const lines = [];
        DATA.souvenirs.forEach((s) => {
          const q = Math.max(0, parseInt(cart[s.id] || 0, 10));
          if (q > 0) {
            lines.push(`• ${s.name} × ${q} 份（約 ¥${(q * s.estJpy).toLocaleString()}｜${s.locationLabel}）`);
          }
        });
        const msg =
          `🎁【2026東京湯澤・伴手禮採購清單】\n` +
          lines.join("\n") +
          `\n\n💰 共 ${totalBoxes} 份｜預估約 ¥${totalJpy.toLocaleString()}（約 NT$ ${totalTwd.toLocaleString()}）\n` +
          `🚨 提醒：肉類/泡麵肉塊/肉包/水果/加熱菸禁帶；白米≤1kg、成人酒≤1.5L、果醬必託運。\n` +
          `🔗 開啟清單：${LIFF_URL}`;
        shareTextToLine(msg);
      });
    }
    const clearCartBtn = document.getElementById("clear-cart-btn");
    if (clearCartBtn) {
      clearCartBtn.addEventListener("click", () => {
        localStorage.removeItem(SOUVENIR_CART_KEY);
        if (activeSouvenirRecipient === "cart") activeSouvenirRecipient = "all";
        renderSouvenirs();
      });
    }

    const recOptions = [
      { id: "all", label: `🎁 全部伴手禮 (${DATA.souvenirs.length})` },
      { id: "male", label: "👔 男同事單人 (30歲)" },
      { id: "female", label: "👩 女同事單人 (30歲)" },
      { id: "dept", label: "🏢 部門大盒分送" },
      { id: "elder", label: "👴 長輩體面首選" },
    ];

    recEl.innerHTML =
      `<span style="font-size:0.8rem;color:var(--text-muted);align-self:center;font-weight:700;">送禮對象：</span>` +
      recOptions
        .map(
          (r) =>
            `<button type="button" class="pill-btn ${
              activeSouvenirRecipient === r.id ? "active" : ""
            }" data-rec="${r.id}">${r.label}</button>`
        )
        .join("");

    recEl.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeSouvenirRecipient = btn.getAttribute("data-rec");
        renderSouvenirs();
      });
    });

    const locOptions = [
      { id: "all", label: "📍 全部購買地點" },
      { id: "airport_yes", label: "🟢 成田 T1 買得到 (7)" },
      { id: "airport_no", label: "🔴 機場買不到・必當地買 (10)" },
      { id: "yuzawa", label: "🏂 越後湯澤 CoCoLo" },
      { id: "karuizawa", label: "🌲 輕井澤" },
      { id: "asakusa_skytree", label: "🏮 淺草＆晴空塔" },
      { id: "tokyo_dept", label: "🗼 東京駅/百貨" },
      { id: "yokohama", label: "⚓ 橫濱" },
      { id: "narita", label: "✈️ 成田T1專櫃" },
    ];

    locEl.innerHTML =
      `<span style="font-size:0.8rem;color:var(--text-muted);align-self:center;font-weight:700;">購買地點：</span>` +
      locOptions
        .map(
          (l) =>
            `<button type="button" class="pill-btn ${
              activeSouvenirLocation === l.id ? "active" : ""
            }" data-loc="${l.id}">${l.label}</button>`
        )
        .join("");

    locEl.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeSouvenirLocation = btn.getAttribute("data-loc");
        renderSouvenirs();
      });
    });

    const recLabels = {
      male: "👔 男同事",
      female: "👩 女同事",
      dept: "🏢 部門分送",
      elder: "👴 長輩",
    };

    const filtered = DATA.souvenirs.filter((s) => {
      const qty = Math.max(0, parseInt(cart[s.id] || 0, 10));
      if (activeSouvenirRecipient === "cart") {
        if (qty <= 0) return false;
      } else if (
        activeSouvenirRecipient !== "all" &&
        !s.recipients.includes(activeSouvenirRecipient)
      ) {
        return false;
      }
      if (activeSouvenirLocation === "airport_yes") {
        if (s.airportStatus !== "yes") return false;
      } else if (activeSouvenirLocation === "airport_no") {
        if (s.airportStatus !== "no") return false;
      } else if (activeSouvenirLocation !== "all" && s.location !== activeSouvenirLocation) {
        return false;
      }
      return true;
    });

    if (filtered.length === 0) {
      gridEl.innerHTML = `
        <div class="coupon-empty">
          ${
            activeSouvenirRecipient === "cart"
              ? "目前試算購物車是空的！請切換到「🎁 全部伴手禮」並按卡片右下角「＋」加入預計購買盒數。"
              : "此組合篩選下暫無項目，請點選「📍 全部購買地點」或「🎁 全部伴手禮」查看。"
          }
        </div>`;
      return;
    }

    gridEl.innerHTML = filtered
      .map((s) => {
        const qty = Math.max(0, parseInt(cart[s.id] || 0, 10));
        const recPills = s.recipients
          .map((r) => `<span class="tag">${recLabels[r] || r}</span>`)
          .join("");
        const customsCls =
          s.customsLevel === "caution"
            ? "customs-pill-caution"
            : s.customsLevel === "airport"
            ? "customs-pill-airport"
            : "customs-pill-safe";

        return `
        <article class="souvenir-card ${qty > 0 ? "in-cart" : ""}">
          <div class="tag-row">
            <span class="tag tag-verified">${s.type === "喝" ? "☕ 特色好喝" : "🍪 特色好吃"}</span>
            <span class="tag tag-team">${s.locationLabel}</span>
            ${recPills}
          </div>
          <h3 class="coupon-title">${s.name}</h3>
          <div class="tag-row">
            <span class="souvenir-price-pill">💴 ${s.priceHighlight}</span>
            <span class="airport-badge airport-${s.airportStatus || "maybe"}">${s.airportNote || ""}</span>
          </div>
          <div class="coupon-meta-list">
            <div class="coupon-meta-item"><strong>📦 價格與入數：</strong><span>${s.specs}</span></div>
            <div class="coupon-meta-item"><strong>📅 購買時機：</strong><span>${s.buyDay}</span></div>
            <div class="coupon-meta-item"><strong>⏳ 保存期限：</strong><span>${s.shelfLife}</span></div>
          </div>
          <p style="font-size:0.82rem;color:var(--text-secondary);">💡 ${s.whyPick}</p>
          <div class="customs-pill ${customsCls}">${s.customsNote}</div>
          <div class="souvenir-footer">
            <span style="font-size:0.78rem;color:var(--text-muted);">試算單價約 ¥${s.estJpy.toLocaleString()}</span>
            <div class="qty-stepper">
              <button type="button" class="qty-btn" data-id="${s.id}" data-delta="-1" aria-label="減少數量">－</button>
              <span class="qty-val">${qty} 份</span>
              <button type="button" class="qty-btn" data-id="${s.id}" data-delta="1" aria-label="增加數量">＋</button>
            </div>
          </div>
        </article>`;
      })
      .join("");

    gridEl.querySelectorAll(".qty-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("data-id");
        const delta = parseInt(btn.getAttribute("data-delta"), 10);
        const curCart = loadSouvenirCart();
        const nextQty = Math.max(0, (parseInt(curCart[id] || 0, 10) || 0) + delta);
        if (nextQty === 0) {
          delete curCart[id];
        } else {
          curCart[id] = nextQty;
        }
        saveSouvenirCart(curCart);
        renderSouvenirs();
      });
    });
  }

  // --------------------------------------------------------------------------
  // Unified Category Directory Hub & Quick-Jump Drawer
  // --------------------------------------------------------------------------
  const NAV_SECTIONS = [
    { id: "festivals", ico: "🎄", title: "冬季限定活動", sub: "羽子板市・聖誕市集・煙火" },
    { id: "map-section", ico: "🗺️", title: "互動地圖＆匯出", sub: "標記地圖・KML・Full Map" },
    { id: "ski-jr", ico: "🏂", title: "JR周遊券＆滑雪", sub: "3日券回本・4層雪況・首班車" },
    { id: "itinerary", ico: "📅", title: "7 天詳細行程", sub: "每日動線・A/B分隊・雨備" },
    { id: "food-guide", ico: "🍽️", title: "嚴選必吃美食", sub: "鰻魚飯5店・4.0★+/300+評" },
    { id: "budget", ico: "💰", title: "三級預算＆分帳", sub: "貴婦/平民/經濟・三家庭拆帳" },
    { id: "tax-free", ico: "🧾", title: "2026 退稅新制", sub: "11/1 先付後退・成田T1流程" },
    { id: "coupons", ico: "🏷️", title: "外國人優惠券", sub: "18大藥妝/電器/商場/機場券" },
    { id: "souvenirs", ico: "🎁", title: "必買伴手禮", sub: "20款售價入數・機場可買・海關" },
    { id: "checklist", ico: "🧳", title: "行前檢查清單", sub: "滑雪裝備・保險・Suica/PayPay" },
  ];

  function initQuickNavigation() {
    const hubGrid = document.getElementById("quick-hub-grid");
    const drawerModal = document.getElementById("nav-drawer-modal");
    const drawerGrid = document.getElementById("nav-drawer-grid");
    const openBtns = [
      document.getElementById("open-nav-drawer-btn"),
      document.getElementById("mobile-open-drawer-btn"),
    ].filter(Boolean);
    const closeBtn = document.getElementById("nav-drawer-close");

    if (hubGrid) {
      hubGrid.innerHTML = NAV_SECTIONS.map(
        (s) => `
        <a href="#${s.id}" class="quick-hub-card">
          <span class="quick-hub-ico">${s.ico}</span>
          <div>
            <div class="quick-hub-title">${s.title}</div>
            <div class="quick-hub-sub">${s.sub}</div>
          </div>
        </a>`
      ).join("");
    }

    if (drawerGrid) {
      drawerGrid.innerHTML = NAV_SECTIONS.map(
        (s) => `
        <a href="#${s.id}" class="nav-drawer-card nav-jump-link" data-section="${s.id}">
          <div class="nav-drawer-card-head">
            <span style="font-size:1.3rem;line-height:1;">${s.ico}</span>
            <span class="nav-drawer-now" style="display:none;">目前位置</span>
          </div>
          <div class="quick-hub-title">${s.title}</div>
          <div class="quick-hub-sub">${s.sub}</div>
        </a>`
      ).join("");
    }

    const closeDrawer = () => {
      if (drawerModal) drawerModal.classList.remove("open");
    };
    const openDrawer = () => {
      if (drawerModal) drawerModal.classList.add("open");
    };

    openBtns.forEach((btn) => btn.addEventListener("click", openDrawer));
    if (closeBtn) closeBtn.addEventListener("click", closeDrawer);
    if (drawerModal) {
      drawerModal.addEventListener("click", (e) => {
        if (e.target === drawerModal) closeDrawer();
      });
      drawerModal.querySelectorAll(".nav-jump-link").forEach((a) => {
        a.addEventListener("click", closeDrawer);
      });
    }
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeDrawer();
    });

    // Active section indicator across top navbar & drawer
    if (typeof IntersectionObserver !== "undefined") {
      const setCurrentSection = (secId) => {
        document.querySelectorAll(".nav-link").forEach((lnk) => {
          lnk.classList.toggle("active", lnk.getAttribute("href") === `#${secId}`);
        });
        if (drawerGrid) {
          drawerGrid.querySelectorAll(".nav-drawer-card").forEach((card) => {
            const isCur = card.getAttribute("data-section") === secId;
            card.classList.toggle("is-current", isCur);
            const nowBadge = card.querySelector(".nav-drawer-now");
            if (nowBadge) nowBadge.style.display = isCur ? "inline-block" : "none";
          });
        }
      };

      const observer = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              setCurrentSection(entry.target.id);
            }
          });
        },
        { rootMargin: "-25% 0px -65% 0px", threshold: 0 }
      );

      NAV_SECTIONS.forEach((s) => {
        const el = document.getElementById(s.id);
        if (el) observer.observe(el);
      });
    }
  }

  function initLineShareButtons() {
    const shareAddrBtn = document.getElementById("share-address-line-btn");
    if (shareAddrBtn) {
      shareAddrBtn.addEventListener("click", () => {
        const msg =
          `🛏️【2026東京6晚民宿地址】\n` +
          `〒130-0003 東京都墨田区横川4-9-14\n` +
          `🚇 押上駅步行 5–7 分（京成Access直達成田T1）／JR錦糸町駅步行 10–12 分\n` +
          `📍 Google Maps：https://www.google.com/maps/search/?api=1&query=35.70488,139.81478\n` +
          `🔗 完整旅遊攻略：${LIFF_URL}`;
        shareTextToLine(msg);
      });
    }

    const shareAppBtn = document.getElementById("share-app-line-btn");
    if (shareAppBtn) {
      shareAppBtn.addEventListener("click", () => {
        const msg =
          `❄️【2026東京暨湯澤滑雪之旅 7天6夜攻略 App】\n` +
          `📅 2026/12/17(四) ~ 12/23(三)｜5大1小專屬\n` +
          `含每日動線、互動地圖、滑雪決策樹、2026退稅新制、18大外國人優惠券與20款伴手禮！\n` +
          `👉 直接點開使用：${LIFF_URL}`;
        shareTextToLine(msg);
      });
    }
  }

  // --------------------------------------------------------------------------
  // Boot
  // --------------------------------------------------------------------------
  document.addEventListener("DOMContentLoaded", () => {
    initThemeAndSnow();
    initUtilities();
    initQuickNavigation();
    initLineShareButtons();
    renderFestivals();
    initMap();
    renderSkiPlans();
    renderDayTabs();
    renderItinerary();
    renderFoodDirectory();
    initBudgetInputs();
    renderBudget();
    initCouponSearch();
    renderCoupons();
    renderSouvenirs();
    renderChecklist();
    if (initialDeepLinkTarget) {
      scrollToTargetSection(initialDeepLinkTarget);
    }
    initLineLiff();
  });
})();
