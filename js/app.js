/* =========================================================
   خواطر ودروس التفسير — الشيخ محمد متولي الشعراوي
   إعداد الراجي عفو ربه محمود مبارك — 01027775348
   ========================================================= */
(function () {
  "use strict";

  /* ---------------- أدوات ---------------- */
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function loadScript(src) {
    return new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = src; s.async = true;
      s.onload = resolve;
      s.onerror = function () { reject(new Error("تعذر تحميل " + src)); };
      document.head.appendChild(s);
    });
  }

  function fmtTime(sec) {
    if (sec == null || isNaN(sec) || sec < 0) return "0:00";
    sec = Math.floor(sec);
    var h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
    function p(n) { return (n < 10 ? "0" : "") + n; }
    return h > 0 ? h + ":" + p(m) + ":" + p(s) : m + ":" + p(s);
  }

  function normAr(s) {
    return String(s || "")
      .replace(/[ً-ْٰ]/g, "")
      .replace(/ـ/g, "")
      .replace(/[أإآٱ]/g, "ا")
      .replace(/ى/g, "ي").replace(/ة/g, "ه")
      .replace(/ؤ/g, "و").replace(/ئ/g, "ي")
      .replace(/[^ء-يa-z0-9\s]/gi, "")
      .replace(/\s+/g, " ").trim().toLowerCase();
  }

  function wordsHtml(text) {
    return String(text || "").split(/\s+/).filter(Boolean)
      .map(function (w, i) {
        return '<span class="w" style="animation-delay:' + (i * 0.07).toFixed(2) + 's">' + esc(w) + "</span>";
      }).join(" ");
  }

  /* ---------------- حالة البرنامج ---------------- */
  var PAGE = 60;
  var SPEEDS = [1, 1.25, 1.5, 1.75, 2];

  var state = {
    collections: null,      // بيانات المجموعات
    currentCol: null,       // المجموعة المفتوحة حاليا
    list: [],               // الحلقات المعروضة (بعد التصفية)
    query: "",
    surahFilter: "",        // "" = الكل | "n" رقم سورة | "none"
    shown: 0,
    current: null,          // الحلقة المشغّلة حاليا
    speedIdx: 0,
    scrubbing: false,
    favs: loadJSON("sharawy_favs_v1", []),
    positions: loadJSON("sharawy_pos_v1", {}),
    last: loadJSON("sharawy_last_v1", null)
  };

  function loadJSON(key, fb) {
    try { var v = localStorage.getItem(key); return v ? JSON.parse(v) : fb; }
    catch (e) { return fb; }
  }
  function saveJSON(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) {}
  }

  function epKey(ep) { return ep._col + ":" + ep.n; }
  function isFav(ep) { return state.favs.indexOf(epKey(ep)) !== -1; }

  /* ---------------- عناصر ---------------- */
  var els = {
    splash: $("#splash"),
    home: $("#view-home"), list: $("#view-list"), favView: $("#view-fav"),
    grid: $("#collectionsGrid"),
    statEpisodes: $("#statEpisodes"), statCollections: $("#statCollections"),
    continueHead: $("#continueHead"), continueRow: $("#continueRow"),
    listTitle: $("#listTitle"), listDesc: $("#listDesc"),
    search: $("#searchInput"), searchClear: $("#searchClear"),
    surahFilter: $("#surahFilter"),
    listCount: $("#listCount"), episodes: $("#episodesList"),
    btnMore: $("#btnMore"), empty: $("#emptyState"),
    favList: $("#favList"), favEmpty: $("#favEmpty"),
    mini: $("#miniPlayer"), miniBar: $("#miniBar"), miniPlay: $("#btnMiniPlay"),
    miniTitle: $("#miniTitle"), miniSub: $("#miniSub"), miniNext: $("#btnMiniNext"),
    player: $("#playerFull"), pCollection: $("#playerCollection"),
    pTitle: $("#playerTitle"), pSummary: $("#playerSummary"),
    discNum: $("#discNum"), disc: $("#disc"), eq: $("#eq"),
    seek: $("#seek"), timeNow: $("#timeNow"), timeTotal: $("#timeTotal"),
    play: $("#btnPlay"), prev: $("#btnPrev"), next: $("#btnNext"),
    back15: $("#btnBack15"), fwd15: $("#btnFwd15"),
    speed: $("#btnSpeed"), speedLabel: $("#speedLabel"),
    download: $("#btnDownload"), favBtn: $("#btnFav"),
    intro: $("#introCard"), introTitle: $("#introTitle"),
    introSummary: $("#introSummary"), introNum: $("#introNum"),
    introCollection: $("#introCollection"),
    audio: $("#audio"), toast: $("#toast")
  };

  var toastTimer = null;
  function toast(msg, ms) {
    els.toast.textContent = msg;
    els.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { els.toast.hidden = true; }, ms || 2600);
  }

  /* ---------------- التنقّل بين العروض ---------------- */
  function showView(name) {
    els.home.hidden = name !== "home";
    els.list.hidden = name !== "list";
    els.favView.hidden = name !== "fav";
    window.scrollTo({ top: 0, behavior: "auto" });
  }

  /* ---------------- الصفحة الرئيسية ---------------- */
  function totalEpisodes() {
    return state.collections.reduce(function (a, c) { return a + (c.count || 0); }, 0);
  }

  function renderHome() {
    els.statEpisodes.textContent = totalEpisodes().toLocaleString("ar-EG");
    els.statCollections.textContent = state.collections.length;

    els.grid.innerHTML = "";
    state.collections.forEach(function (col, i) {
      var card = document.createElement("button");
      card.className = "col-card";
      card.style.animationDelay = (i * 0.12) + "s";
      card.innerHTML =
        '<span class="col-badge">۞ المجموعة ' + (i + 1) + "</span>" +
        "<h4>" + esc(col.title) + "</h4>" +
        "<p>" + esc(col.desc) + "</p>" +
        '<span class="col-foot"><span class="col-count">' +
        Number(col.count).toLocaleString("ar-EG") + " حلقة</span>" +
        '<span class="col-go">←</span></span>';
      card.addEventListener("click", function () { openCollection(col.id); });
      els.grid.appendChild(card);
    });

    renderContinue();
  }

  function renderContinue() {
    var last = state.last;
    if (!last || !last.col) { els.continueHead.hidden = true; els.continueRow.hidden = true; return; }
    var col = state.collections.filter(function (c) { return c.id === last.col; })[0];
    if (!col) { els.continueHead.hidden = true; els.continueRow.hidden = true; return; }
    els.continueHead.hidden = false;
    els.continueRow.hidden = false;
    els.continueRow.innerHTML = "";
    var item = document.createElement("button");
    item.className = "continue-item";
    item.innerHTML =
      '<span class="num">' + last.n + "</span>" +
      '<span class="txt"><b>' + esc(last.title || "حلقة") + "</b>" +
      "<small>" + esc(col.title) + "</small></span>" +
      '<span class="go">▶ استئناف</span>';
    item.addEventListener("click", function () {
      ensureCollection(col.id).then(function () {
        var ep = findEp(col.id, last.n);
        if (ep) startEpisode(ep, { intro: true });
      });
    });
    els.continueRow.appendChild(item);
  }

  /* ---------------- تحميل بيانات مجموعة ---------------- */
  function ensureCollection(id) {
    window.SHARAWY_DATA = window.SHARAWY_DATA || {};
    if (window.SHARAWY_DATA[id]) return Promise.resolve(window.SHARAWY_DATA[id]);
    var col = state.collections.filter(function (c) { return c.id === id; })[0];
    if (!col) return Promise.reject(new Error("مجموعة غير معروفة"));
    toast("جارٍ تحميل الحلقات…", 1500);
    return loadScript("data/" + col.file + ".js").then(function () {
      var data = window.SHARAWY_DATA[id];
      data.episodes.forEach(function (ep) { ep._col = id; ep._colTitle = col.title; });
      return data;
    });
  }

  function findEp(colId, n) {
    var d = (window.SHARAWY_DATA || {})[colId];
    if (!d) return null;
    for (var i = 0; i < d.episodes.length; i++) if (d.episodes[i].n === n) return d.episodes[i];
    return null;
  }

  function openCollection(id) {
    ensureCollection(id).then(function (data) {
      state.currentCol = id;
      state.query = ""; state.surahFilter = ""; state.shown = 0;
      els.search.value = ""; els.searchClear.hidden = true;
      var col = state.collections.filter(function (c) { return c.id === id; })[0];
      els.listTitle.textContent = col.title;
      els.listDesc.textContent = col.desc;

      buildSurahFilter(data, col);
      applyFilters();
      showView("list");
      highlightPlaying();
    }).catch(function () { toast("تعذّر تحميل بيانات هذه المجموعة"); });
  }

  function buildSurahFilter(data, col) {
    var sel = els.surahFilter;
    sel.innerHTML = '<option value="">كل السور</option>';
    if (!col.filter) { sel.hidden = true; return; }
    sel.hidden = false;
    var seen = {}, nums = [], hasNone = false;
    data.episodes.forEach(function (ep) {
      if (ep.surah == null) hasNone = true;
      else if (!seen[ep.surah]) { seen[ep.surah] = true; nums.push(ep.surah); }
    });
    nums.sort(function (a, b) { return a - b; });
    var surahs = window.SHARAWY_SURAHS || [];
    nums.forEach(function (num) {
      var s = surahs[num - 1];
      if (!s) return;
      var opt = document.createElement("option");
      opt.value = String(num);
      opt.textContent = num + " — سورة " + s[1] + " (" + s[2] + ")";
      sel.appendChild(opt);
    });
    if (hasNone) {
      var o2 = document.createElement("option");
      o2.value = "none"; o2.textContent = "مقدمات وحلقات عامة";
      sel.appendChild(o2);
    }
    sel.value = state.surahFilter;
  }

  /* ---------------- تصفية وعرض الحلقات ---------------- */
  function applyFilters() {
    var data = window.SHARAWY_DATA[state.currentCol];
    if (!data) { state.list = []; return; }
    var q = normAr(state.query), sf = state.surahFilter;
    state.list = data.episodes.filter(function (ep) {
      if (sf === "none" && ep.surah != null) return false;
      if (sf && sf !== "none" && String(ep.surah) !== sf) return false;
      if (q) {
        var hay = normAr(ep.title + " " + (ep.summary || "") + " " + (ep.raw || ""));
        if (hay.indexOf(q) === -1) return false;
      }
      return true;
    });
    state.shown = 0;
    els.episodes.innerHTML = "";
    appendPage();
  }

  function epRowHtml(ep) {
    var dur = ep.dur ? fmtTime(ep.dur) : "—";
    var surahTxt = "";
    if (ep.surah != null && window.SHARAWY_SURAHS && window.SHARAWY_SURAHS[ep.surah - 1]) {
      surahTxt = "سورة " + window.SHARAWY_SURAHS[ep.surah - 1][1];
    }
    var fav = isFav(ep) ? "❤" : "♡";
    return {
      html:
        '<span class="ep-num">' + ep.n + "</span>" +
        '<span class="ep-body">' +
          '<p class="ep-title">' + esc(ep.title) + "</p>" +
          (ep.summary ? '<p class="ep-summary">' + esc(ep.summary) + "</p>" : "") +
          '<span class="ep-meta">' +
            (surahTxt ? '<span class="pill">' + esc(surahTxt) + "</span>" : "") +
            '<span class="pill">المدة: ' + dur + "</span>" +
          "</span>" +
        "</span>" +
        '<button class="ep-fav" data-fav="' + epKey(ep) + '" aria-label="مفضلة">' + fav + "</button>" +
        '<span class="ep-play">▶</span>',
      playing: state.current && epKey(state.current) === epKey(ep)
    };
  }

  function appendPage() {
    var slice = state.list.slice(state.shown, state.shown + PAGE);
    var frag = document.createDocumentFragment();
    slice.forEach(function (ep, idx) {
      var row = document.createElement("article");
      row.className = "ep" + (state.current && epKey(state.current) === epKey(ep) ? " playing" : "");
      row.setAttribute("tabindex", "0");
      row.dataset.col = ep._col; row.dataset.n = ep.n;
      row.style.animationDelay = Math.min(idx * 0.03, 0.5) + "s";
      var r = epRowHtml(ep);
      row.innerHTML = r.html;
      frag.appendChild(row);
    });
    els.episodes.appendChild(frag);
    state.shown += slice.length;
    els.listCount.textContent = state.list.length.toLocaleString("ar-EG");
    els.btnMore.hidden = state.shown >= state.list.length;
    els.empty.hidden = state.list.length !== 0;
  }

  function highlightPlaying() {
    $$(".ep", els.episodes).forEach(function (row) {
      var on = state.current && row.dataset.col === state.current._col &&
               Number(row.dataset.n) === state.current.n;
      row.classList.toggle("playing", !!on);
    });
    $$(".ep", els.favList).forEach(function (row) {
      var on = state.current && row.dataset.col === state.current._col &&
               Number(row.dataset.n) === state.current.n;
      row.classList.toggle("playing", !!on);
    });
  }

  /* ---------------- المفضلة ---------------- */
  function renderFavs() {
    els.favList.innerHTML = "";
    var eps = [];
    state.favs.forEach(function (k) {
      var parts = k.split(":");
      var ep = findEp(parts[0], Number(parts[1]));
      if (ep) eps.push(ep);
    });
    // تحميل بقية المجموعات للمفضلة عند الحاجة
    var need = {};
    state.favs.forEach(function (k) {
      var cid = k.split(":")[0];
      if (!window.SHARAWY_DATA || !window.SHARAWY_DATA[cid]) need[cid] = true;
    });
    var loads = Object.keys(need).map(function (id) { return ensureCollection(id).catch(function () {}); });
    Promise.all(loads).then(function () {
      eps = [];
      state.favs.forEach(function (k) {
        var parts = k.split(":");
        var ep = findEp(parts[0], Number(parts[1]));
        if (ep) eps.push(ep);
      });
      els.favList.innerHTML = "";
      eps.forEach(function (ep, idx) {
        var row = document.createElement("article");
        row.className = "ep" + (state.current && epKey(state.current) === epKey(ep) ? " playing" : "");
        row.setAttribute("tabindex", "0");
        row.dataset.col = ep._col; row.dataset.n = ep.n;
        row.style.animationDelay = Math.min(idx * 0.03, 0.5) + "s";
        row.innerHTML = epRowHtml(ep).html;
        els.favList.appendChild(row);
      });
      els.favEmpty.hidden = eps.length !== 0;
    });
  }

  function toggleFav(ep) {
    var k = epKey(ep), i = state.favs.indexOf(k);
    if (i === -1) { state.favs.push(k); toast("أُضيفت إلى المفضلة ❤"); }
    else { state.favs.splice(i, 1); toast("أُزيلت من المفضلة"); }
    saveJSON("sharawy_favs_v1", state.favs);
    syncFavUI(ep);
    if (!els.favView.hidden) renderFavs();
  }

  function syncFavUI(ep) {
    var k = epKey(ep), fav = isFav(ep);
    $$("[data-fav]").forEach(function (b) {
      if (b.dataset.fav === k) b.textContent = fav ? "❤" : "♡";
    });
    if (state.current && epKey(ep) === epKey(state.current)) {
      els.favBtn.textContent = fav ? "♥" : "♡";
      els.favBtn.style.color = fav ? "#e2705f" : "";
    }
  }

  /* ---------------- التشغيل ---------------- */
  var introTimer = null;

  function startEpisode(ep, opts) {
    opts = opts || {};
    state.current = ep;
    state.last = { col: ep._col, n: ep.n, title: ep.title };
    saveJSON("sharawy_last_v1", state.last);
    renderContinue();
    highlightPlaying();
    setupPlayer(ep);

    if (opts.intro === false) { beginAudio(ep); return; }
    showIntro(ep, function () { beginAudio(ep); });
  }

  function showIntro(ep, done) {
    els.introCollection.textContent = ep._colTitle || "";
    els.introNum.textContent = ep.n;
    els.introTitle.innerHTML = wordsHtml(ep.title);
    els.introSummary.textContent = ep.summary || "";
    els.intro.hidden = false;
    els.intro.classList.remove("closing");
    var finished = false;
    function finish() {
      if (finished) return; finished = true;
      clearTimeout(introTimer);
      els.intro.classList.add("closing");
      setTimeout(function () { els.intro.hidden = true; els.intro.classList.remove("closing"); }, 380);
      done();
    }
    els.intro.onclick = finish;
    introTimer = setTimeout(finish, 3200);
  }

  function beginAudio(ep) {
    var a = els.audio;
    a.src = ep.audio;
    a.playbackRate = SPEEDS[state.speedIdx];
    openPlayer();
    var p = a.play();
    if (p && p.catch) p.catch(function () {
      toast("تعذّر بدء التشغيل — تحقق من الاتصال ثم حاول مجددًا");
    });
    syncPlayUI();
  }

  function setupPlayer(ep) {
    els.pCollection.textContent = ep._colTitle || "";
    els.pTitle.innerHTML = wordsHtml(ep.title);
    els.pSummary.textContent = ep.summary || "";
    els.discNum.textContent = ep.n;
    els.download.href = ep.audio;
    els.favBtn.textContent = isFav(ep) ? "♥" : "♡";
    els.favBtn.style.color = isFav(ep) ? "#e2705f" : "";
    els.miniTitle.textContent = ep.title;
    els.miniSub.textContent = (ep._colTitle || "") + " — الدرس " + ep.n;
    els.timeNow.textContent = "0:00";
    els.timeTotal.textContent = ep.dur ? fmtTime(ep.dur) : "0:00";
    els.seek.value = 0; els.seek.style.setProperty("--p", "0%");
    els.miniBar.style.width = "0%";
    if ("mediaSession" in navigator) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({
          title: ep.title,
          artist: "الشيخ محمد متولي الشعراوي",
          album: ep._colTitle || "خواطر ودروس التفسير",
          artwork: [{ src: "icons/icon-512.png", sizes: "512x512", type: "image/png" }]
        });
      } catch (e) {}
    }
  }

  function openPlayer() {
    els.player.hidden = false;
    els.player.classList.remove("closing");
    document.body.style.overflow = "hidden";
    updateMiniVisibility();
  }

  function closePlayer() {
    els.player.classList.add("closing");
    setTimeout(function () {
      els.player.hidden = true;
      els.player.classList.remove("closing");
      document.body.style.overflow = "";
      updateMiniVisibility();
    }, 320);
  }

  function updateMiniVisibility() {
    els.mini.hidden = !(state.current && els.player.hidden && els.intro.hidden);
  }

  function syncPlayUI() {
    var playing = !els.audio.paused && !els.audio.ended;
    var icon = playing ? "❚❚" : "▶";
    els.play.querySelector(".ic-play").textContent = icon;
    els.miniPlay.querySelector(".ic-play").textContent = icon;
    els.disc.classList.toggle("paused", !playing);
    els.eq.classList.toggle("paused", !playing);
  }

  function togglePlay() {
    var a = els.audio;
    if (!state.current) return;
    if (a.paused) { var p = a.play(); if (p && p.catch) p.catch(function () {}); }
    else a.pause();
  }

  function currentIndex() {
    if (!state.list.length || !state.current) return -1;
    for (var i = 0; i < state.list.length; i++) {
      if (state.list[i]._col === state.current._col && state.list[i].n === state.current.n) return i;
    }
    return -1;
  }

  function step(dir) {
    var i = currentIndex();
    if (i === -1) {
      if (state.list.length) {
        startEpisode(state.list[dir > 0 ? 0 : state.list.length - 1], { intro: true });
      } else toast("اختر حلقة أولًا من القائمة");
      return;
    }
    var j = i + dir;
    if (j < 0 || j >= state.list.length) { toast(dir > 0 ? "هذه آخر حلقة في القائمة" : "هذه أول حلقة في القائمة"); return; }
    startEpisode(state.list[j], { intro: true });
  }

  function savePosition() {
    if (!state.current) return;
    var a = els.audio, k = epKey(state.current);
    if (a.duration && a.currentTime > 5 && a.currentTime < a.duration - 10) {
      state.positions[k] = Math.floor(a.currentTime);
    } else if (a.duration && a.currentTime >= a.duration - 10) {
      delete state.positions[k];
    }
    saveJSON("sharawy_pos_v1", state.positions);
  }

  /* ---------------- أحداث الصوت ---------------- */
  els.audio.addEventListener("loadedmetadata", function () {
    var a = els.audio;
    if (a.duration) els.timeTotal.textContent = fmtTime(a.duration);
    var pos = state.current ? state.positions[epKey(state.current)] : null;
    if (pos && a.duration && pos > 10 && pos < a.duration - 15) {
      a.currentTime = pos;
      toast("استئناف من " + fmtTime(pos));
    }
  });

  els.audio.addEventListener("timeupdate", function () {
    var a = els.audio;
    if (!a.duration) return;
    var pct = (a.currentTime / a.duration) * 100;
    els.miniBar.style.width = pct + "%";
    if (!state.scrubbing) {
      els.seek.value = Math.round((a.currentTime / a.duration) * 1000);
      els.seek.style.setProperty("--p", pct + "%");
      els.timeNow.textContent = fmtTime(a.currentTime);
    }
    if (Math.floor(a.currentTime) % 5 === 0) savePosition();
  });

  els.audio.addEventListener("play", syncPlayUI);
  els.audio.addEventListener("pause", function () { syncPlayUI(); savePosition(); });
  els.audio.addEventListener("ended", function () {
    syncPlayUI(); savePosition();
    var i = currentIndex();
    if (i !== -1 && i < state.list.length - 1) {
      setTimeout(function () { step(1); }, 600);
    } else {
      toast("انتهت الحلقات في هذه القائمة");
    }
  });
  els.audio.addEventListener("error", function () {
    if (state.current) toast("تعذّر تحميل الصوت — جرّب زر التنزيل لاحقًا");
  });

  /* ---------------- عناصر التحكم ---------------- */
  els.play.addEventListener("click", togglePlay);
  els.miniPlay.addEventListener("click", function (e) { e.stopPropagation(); togglePlay(); });
  els.miniNext.addEventListener("click", function (e) { e.stopPropagation(); step(1); });
  $("#btnMiniOpen").addEventListener("click", function () {
    if (state.current) { setupPlayerIfNeeded(); openPlayer(); }
  });
  function setupPlayerIfNeeded() {
    if (state.current) {
      els.pCollection.textContent = state.current._colTitle || "";
      els.pTitle.innerHTML = wordsHtml(state.current.title);
      els.pSummary.textContent = state.current.summary || "";
      els.discNum.textContent = state.current.n;
      els.download.href = state.current.audio;
    }
  }
  els.prev.addEventListener("click", function () { step(-1); });
  els.next.addEventListener("click", function () { step(1); });
  els.back15.addEventListener("click", function () { els.audio.currentTime = Math.max(0, els.audio.currentTime - 15); });
  els.fwd15.addEventListener("click", function () {
    var a = els.audio;
    if (a.duration) a.currentTime = Math.min(a.duration, a.currentTime + 15);
  });
  els.speed.addEventListener("click", function () {
    state.speedIdx = (state.speedIdx + 1) % SPEEDS.length;
    els.audio.playbackRate = SPEEDS[state.speedIdx];
    els.speedLabel.textContent = SPEEDS[state.speedIdx] + "×";
    toast("سرعة التشغيل: " + SPEEDS[state.speedIdx] + "×");
  });
  els.favBtn.addEventListener("click", function () {
    if (state.current) toggleFav(state.current);
  });
  $("#btnClosePlayer").addEventListener("click", closePlayer);

  els.seek.addEventListener("input", function () {
    state.scrubbing = true;
    var pct = Number(els.seek.value) / 10;
    els.seek.style.setProperty("--p", pct + "%");
    if (els.audio.duration) els.timeNow.textContent = fmtTime((pct / 100) * els.audio.duration);
  });
  els.seek.addEventListener("change", function () {
    var a = els.audio;
    if (a.duration) a.currentTime = (Number(els.seek.value) / 1000) * a.duration;
    state.scrubbing = false;
  });

  /* Media Session */
  if ("mediaSession" in navigator) {
    try {
      navigator.mediaSession.setActionHandler("play", function () { els.audio.play().catch(function () {}); });
      navigator.mediaSession.setActionHandler("pause", function () { els.audio.pause(); });
      navigator.mediaSession.setActionHandler("previoustrack", function () { step(-1); });
      navigator.mediaSession.setActionHandler("nexttrack", function () { step(1); });
      navigator.mediaSession.setActionHandler("seekbackward", function () { els.audio.currentTime = Math.max(0, els.audio.currentTime - 15); });
      navigator.mediaSession.setActionHandler("seekforward", function () {
        if (els.audio.duration) els.audio.currentTime = Math.min(els.audio.duration, els.audio.currentTime + 15);
      });
    } catch (e) {}
  }

  /* ---------------- قوائم الحلقات (تفويض) ---------------- */
  function onListClick(e) {
    var favBtn = e.target.closest("[data-fav]");
    var row = e.target.closest(".ep");
    if (favBtn) {
      e.stopPropagation();
      var parts = favBtn.dataset.fav.split(":");
      var ep = findEp(parts[0], Number(parts[1]));
      if (ep) toggleFav(ep);
      return;
    }
    if (row) {
      var ep2 = findEp(row.dataset.col, Number(row.dataset.n));
      if (ep2) {
        if (state.current && epKey(state.current) === epKey(ep2) && !els.audio.paused) {
          openPlayer();
        } else { state.list = state.list.length ? state.list : [ep2]; startEpisode(ep2, { intro: true }); }
      }
    }
  }
  [els.episodes, els.favList].forEach(function (box) {
    box.addEventListener("click", onListClick);
    box.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.target.classList.contains("ep")) e.target.click();
    });
  });

  els.btnMore.addEventListener("click", appendPage);
  els.search.addEventListener("input", function () {
    state.query = els.search.value;
    els.searchClear.hidden = !els.search.value;
    applyFilters();
  });
  els.searchClear.addEventListener("click", function () {
    els.search.value = ""; state.query = "";
    els.searchClear.hidden = true;
    applyFilters();
    els.search.focus();
  });
  els.surahFilter.addEventListener("change", function () {
    state.surahFilter = els.surahFilter.value;
    applyFilters();
  });

  $("#btnBack").addEventListener("click", function () { showView("home"); renderContinue(); });
  $("#btnBackFav").addEventListener("click", function () { showView("home"); });
  $("#brandHome").addEventListener("click", function () { showView("home"); renderContinue(); });
  $$(".footer-nav button").forEach(function (b) {
    b.addEventListener("click", function () {
      if (b.dataset.nav === "fav") { renderFavs(); showView("fav"); }
      else { showView("home"); renderContinue(); }
    });
  });

  /* إخفاء عناصر المشغل عند الضغط المزدوج على الشاشة */
  els.player.addEventListener("dblclick", function (e) {
    if (e.target.closest(".player-controls,.player-top,.player-timeline")) return;
    var elsToHide = $$(".player-stage,.player-controls,.player-timeline,.player-top", els.player);
    var hiddenNow = elsToHide[0] && elsToHide[0].style.opacity === "0";
    elsToHide.forEach(function (el) {
      el.style.transition = "opacity .35s";
      el.style.opacity = hiddenNow ? "" : "0";
      el.style.pointerEvents = hiddenNow ? "" : "none";
    });
  });

  /* ---------------- بدء التشغيل ---------------- */
  function boot() {
    loadScript("data/collections.js").then(function () {
      state.collections = window.SHARAWY_COLLECTIONS || [];
      renderHome();
    }).catch(function () {
      toast("تعذّر تحميل بيانات الحلقات — أعد تحميل الصفحة");
    });
    setTimeout(function () {
      els.splash.classList.add("hide");
      setTimeout(function () { els.splash.style.display = "none"; }, 800);
    }, 1400);

    if ("serviceWorker" in navigator) {
      window.addEventListener("load", function () {
        navigator.serviceWorker.register("sw.js").catch(function () {});
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else boot();
})();
