(function () {
  "use strict";

  var D = window.SVOD_DATA;
  if (!D) return;

  function unpack(tbl) {
    var cols = tbl.cols;
    return tbl.rows.map(function (r) {
      var o = {};
      for (var i = 0; i < cols.length; i++) o[cols[i]] = r[i];
      return o;
    });
  }

  var century = unpack(D.ussr_century);
  var republics = unpack(D.ussr_republics);
  var transition = unpack(D.post_soviet_transition);
  var regions = unpack(D.russia_regions_core);
  var elections = unpack(D.russia_elections);
  var geoDict = unpack(D.svod_regions_dict);

  var PALETTE = ["#972817", "#065e5c", "#233534", "#a06a1c", "#4d648d", "#6e4b7a", "#3a7d44", "#b85028"];

  var I18N = {
    en: {
      tab_explore: "Explore Data",
      tab_catalog: "Catalog & Indicators",
      tab_errata: "Archival Errata",
      tab_rpkg: "R Package",
      hero_title: "Soviet and Russian Research Data Archive",
      hero_lede: "Reproducible historical and modern statistics (1913\u20132025) from Goskomstat yearbooks, Rosstat regional and municipal registers, Russian precinct election records, and post-Soviet transition panels \u2014 preserving raw printed errata, nested territories, and SHA-256 checksums.",
      stat_ds: "Versioned datasets",
      stat_obs: "Verified observations",
      stat_ind: "Regional indicators",
      stat_err: "Documented errata",
      chart_century: "USSR Century (1913\u20131987)",
      chart_republics: "USSR Republics (1979\u20131990)",
      chart_transition: "Post-Soviet Transition (1990\u20132025)",
      chart_regions: "Russian Regions (2001\u20132024)",
      chart_elections: "Russian Elections (2000\u20132024)",
      copy_r: "Copy R Code",
      copy_cite: "Copy Citation",
      copied: "Copied",
      copy: "Copy",
      show_r_code: "Reproducible R snippet",
      cat_title: "Catalog & Regional Indicator Index",
      cat_sub: "Search all 145 versioned datasets and 3,135 Rosstat regional indicator codes (such as Y477110005) offline.",
      mode_datasets: "Datasets (145)",
      mode_indicators: "Regional Indicators (3,135)",
      lbl_search: "Search (EN / RU / indicator code)",
      lbl_collection: "Collection",
      lbl_license: "License bucket",
      err_title: "Archival Forensics & Source Errata",
      err_sub: "Svod never silently alters primary sources. Original print misprints, HTML OCR defects, nested OKTMO collisions, and upstream file truncations are preserved verbatim and documented with verifiable evidence.",
      lbl_err_kind: "Defect kind",
      lbl_dataset: "Dataset",
      rpkg_title: "One-Line Access in R",
      rpkg_sub: "The svod R package ships six curated datasets offline and retrieves any of the 145 versioned GitHub Releases tables in one line with automatic SHA-256 verification and local caching.",
      r_install_h: "Install & Explore Offline",
      r_fetch_h: "One-Line SHA-256 Verified Retrieval",
      r_geo_h: "Region Crosswalk & Deduplication",
      r_panel_h: "Municipal Panel & Vintage Comparison",
      bundled_h: "Bundled Offline Datasets in svod 0.3.0",
      footer_left: "Svod v0.3.0 \u00b7 MIT software \u00b7 Per-dataset upstream licenses preserved via svod_cite()",
      all: "All",
      dedupe_on: "Exclude nested parents (Tyumen & Arkhangelsk)",
      index_1990: "Index to 1990 = 100",
      show_online: "Include online remote voting (2021 / 2024)",
      reported_lbl: "Reported (realized)",
      plan_lbl: "1987 Plan target"
    },
    ru: {
      tab_explore: "\u0413\u0440\u0430\u0444\u0438\u043a\u0438",
      tab_catalog: "\u041a\u0430\u0442\u0430\u043b\u043e\u0433 \u0438 \u043f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u0438",
      tab_errata: "\u0410\u0440\u0445\u0438\u0432\u043d\u044b\u0435 \u043e\u043f\u0435\u0447\u0430\u0442\u043a\u0438",
      tab_rpkg: "\u041f\u0430\u043a\u0435\u0442 R",
      hero_title: "\u0421\u0432\u043e\u0434 \u2014 \u0430\u0440\u0445\u0438\u0432 \u0441\u043e\u0432\u0435\u0442\u0441\u043a\u043e\u0439 \u0438 \u0440\u043e\u0441\u0441\u0438\u0439\u0441\u043a\u043e\u0439 \u0441\u0442\u0430\u0442\u0438\u0441\u0442\u0438\u043a\u0438",
      hero_lede: "\u0412\u043e\u0441\u043f\u0440\u043e\u0438\u0437\u0432\u043e\u0434\u0438\u043c\u044b\u0435 \u0434\u0430\u043d\u043d\u044b\u0435 (1913\u20132025) \u0438\u0437 \u0435\u0436\u0435\u0433\u043e\u0434\u043d\u0438\u043a\u043e\u0432 \u0413\u043e\u0441\u043a\u043e\u043c\u0441\u0442\u0430\u0442\u0430, \u0440\u0435\u0433\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u044b\u0445 \u0438 \u043c\u0443\u043d\u0438\u0446\u0438\u043f\u0430\u043b\u044c\u043d\u044b\u0445 \u0431\u0430\u0437 \u0420\u043e\u0441\u0441\u0442\u0430\u0442\u0430, \u0443\u0447\u0430\u0441\u0442\u043a\u043e\u0432\u044b\u0445 \u0438\u0442\u043e\u0433\u043e\u0432 \u0432\u044b\u0431\u043e\u0440\u043e\u0432 \u0438 \u043f\u043e\u0441\u0442\u0441\u043e\u0432\u0435\u0442\u0441\u043a\u0438\u0445 \u043f\u0430\u043d\u0435\u043b\u0435\u0439 \u2014 \u0441 \u0444\u0438\u043a\u0441\u0430\u0446\u0438\u0435\u0439 \u043e\u043f\u0435\u0447\u0430\u0442\u043e\u043a, \u043c\u0430\u0442\u0440\u0451\u0448\u0435\u0447\u043d\u044b\u0445 \u0440\u0435\u0433\u0438\u043e\u043d\u043e\u0432 \u0438 \u0445\u044d\u0448\u0435\u0439 SHA-256.",
      stat_ds: "\u0412\u0435\u0440\u0441\u0438\u043e\u043d\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0445 \u0442\u0430\u0431\u043b\u0438\u0446",
      stat_obs: "\u041f\u0440\u043e\u0432\u0435\u0440\u0435\u043d\u043d\u044b\u0445 \u043d\u0430\u0431\u043b\u044e\u0434\u0435\u043d\u0438\u0439",
      stat_ind: "\u0420\u0435\u0433\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u044b\u0445 \u043f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u0435\u0439",
      stat_err: "\u0417\u0430\u0444\u0438\u043a\u0441\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0445 \u043e\u043f\u0435\u0447\u0430\u0442\u043e\u043a",
      chart_century: "\u0421\u0421\u0421\u0420: \u0432\u0435\u043a \u0432 \u0446\u0438\u0444\u0440\u0430\u0445 (1913\u20131987)",
      chart_republics: "\u0420\u0435\u0441\u043f\u0443\u0431\u043b\u0438\u043a\u0438 \u0421\u0421\u0421\u0420 (1979\u20131990)",
      chart_transition: "\u041f\u043e\u0441\u0442\u0441\u043e\u0432\u0435\u0442\u0441\u043a\u0438\u0439 \u043f\u0435\u0440\u0435\u0445\u043e\u0434 (1990\u20132025)",
      chart_regions: "\u0420\u0435\u0433\u0438\u043e\u043d\u044b \u0420\u043e\u0441\u0441\u0438\u0438 (2001\u20132024)",
      chart_elections: "\u0412\u044b\u0431\u043e\u0440\u044b \u0432 \u0420\u043e\u0441\u0441\u0438\u0438 (2000\u20132024)",
      copy_r: "\u041a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u0442\u044c R-\u043a\u043e\u0434",
      copy_cite: "\u041a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0441\u0441\u044b\u043b\u043a\u0443",
      copied: "\u0421\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u043e",
      copy: "\u041a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u0442\u044c",
      show_r_code: "\u0412\u043e\u0441\u043f\u0440\u043e\u0438\u0437\u0432\u043e\u0434\u0438\u043c\u044b\u0439 \u043a\u043e\u0434 \u043d\u0430 R",
      cat_title: "\u041a\u0430\u0442\u0430\u043b\u043e\u0433 \u0442\u0430\u0431\u043b\u0438\u0446 \u0438 \u0440\u0435\u0433\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u044b\u0445 \u043f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u0435\u0439",
      cat_sub: "\u041e\u0444\u043b\u0430\u0439\u043d-\u043f\u043e\u0438\u0441\u043a \u043f\u043e \u0432\u0441\u0435\u043c 145 \u0442\u0430\u0431\u043b\u0438\u0446\u0430\u043c \u0438 3 135 \u043f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044f\u043c \u0420\u043e\u0441\u0441\u0442\u0430\u0442\u0430 (\u043d\u0430\u043f\u0440., Y477110005).",
      mode_datasets: "\u0422\u0430\u0431\u043b\u0438\u0446\u044b (145)",
      mode_indicators: "\u0420\u0435\u0433\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u044b\u0435 \u043f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u0438 (3 135)",
      lbl_search: "\u041f\u043e\u0438\u0441\u043a (EN / RU / \u043a\u043e\u0434 \u043f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044f)",
      lbl_collection: "\u041a\u043e\u043b\u043b\u0435\u043a\u0446\u0438\u044f",
      lbl_license: "\u041b\u0438\u0446\u0435\u043d\u0437\u0438\u044f",
      err_title: "\u0410\u0440\u0445\u0438\u0432\u043d\u0430\u044f \u043a\u0440\u0438\u043c\u0438\u043d\u0430\u043b\u0438\u0441\u0442\u0438\u043a\u0430 \u0438 \u0440\u0435\u0435\u0441\u0442\u0440 \u043e\u043f\u0435\u0447\u0430\u0442\u043e\u043a",
      err_sub: "Svod \u043d\u0438\u043a\u043e\u0433\u0434\u0430 \u043d\u0435 \u043f\u0440\u0430\u0432\u0438\u0442 \u043f\u0435\u0440\u0432\u043e\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a\u0438 \u043c\u043e\u043b\u0447\u0430. \u041e\u043f\u0435\u0447\u0430\u0442\u043a\u0438 \u0442\u0438\u043f\u043e\u0433\u0440\u0430\u0444\u0438\u0438 1991 \u0433., \u043e\u0448\u0438\u0431\u043a\u0438 OCR, \u043a\u043e\u043b\u043b\u0438\u0437\u0438\u0438 \u041e\u041a\u0422\u041c\u041e \u0438 \u043e\u0431\u0440\u044b\u0432\u044b \u0438\u0441\u0445\u043e\u0434\u043d\u044b\u0445 CSV \u0437\u0430\u0434\u043e\u043a\u0443\u043c\u0435\u043d\u0442\u0438\u0440\u043e\u0432\u0430\u043d\u044b \u0441 \u0434\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044c\u0441\u0442\u0432\u0430\u043c\u0438.",
      lbl_err_kind: "\u0422\u0438\u043f \u0434\u0435\u0444\u0435\u043a\u0442\u0430",
      lbl_dataset: "\u0422\u0430\u0431\u043b\u0438\u0446\u0430",
      rpkg_title: "\u0414\u043e\u0441\u0442\u0443\u043f \u0432 \u043e\u0434\u043d\u0443 \u0441\u0442\u0440\u043e\u043a\u0443 \u0432 R",
      rpkg_sub: "\u041f\u0430\u043a\u0435\u0442 svod \u0432\u043a\u043b\u044e\u0447\u0430\u0435\u0442 \u0448\u0435\u0441\u0442\u044c \u043e\u0444\u043b\u0430\u0439\u043d-\u043f\u0430\u043d\u0435\u043b\u0435\u0439 \u0438 \u0437\u0430\u0433\u0440\u0443\u0436\u0430\u0435\u0442 \u043b\u044e\u0431\u0443\u044e \u0438\u0437 145 \u0442\u0430\u0431\u043b\u0438\u0446 \u0441 GitHub Releases \u0441 \u0430\u0432\u0442\u043e\u043f\u0440\u043e\u0432\u0435\u0440\u043a\u043e\u0439 SHA-256 \u0438 \u043b\u043e\u043a\u0430\u043b\u044c\u043d\u044b\u043c \u043a\u044d\u0448\u0435\u043c.",
      r_install_h: "\u0423\u0441\u0442\u0430\u043d\u043e\u0432\u043a\u0430 \u0438 \u043e\u0444\u043b\u0430\u0439\u043d-\u0434\u0430\u043d\u043d\u044b\u0435",
      r_fetch_h: "\u0417\u0430\u0433\u0440\u0443\u0437\u043a\u0430 \u0441 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u043e\u0439 SHA-256",
      r_geo_h: "\u0421\u043f\u0440\u0430\u0432\u043e\u0447\u043d\u0438\u043a \u0440\u0435\u0433\u0438\u043e\u043d\u043e\u0432 \u0438 \u0434\u0435\u0434\u0443\u043f\u043b\u0438\u043a\u0430\u0446\u0438\u044f",
      r_panel_h: "\u041c\u0443\u043d\u0438\u0446\u0438\u043f\u0430\u043b\u044c\u043d\u0430\u044f \u043f\u0430\u043d\u0435\u043b\u044c \u0438 \u043e\u043f\u0435\u0447\u0430\u0442\u043a\u0438",
      bundled_h: "\u0412\u0441\u0442\u0440\u043e\u0435\u043d\u043d\u044b\u0435 \u043e\u0444\u043b\u0430\u0439\u043d-\u0434\u0430\u0442\u0430\u0441\u0435\u0442\u044b \u0432 svod 0.3.0",
      footer_left: "Svod v0.3.0 \u00b7 \u041a\u043e\u0434 MIT \u00b7 \u041b\u0438\u0446\u0435\u043d\u0437\u0438\u0438 \u043f\u0435\u0440\u0432\u043e\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a\u043e\u0432 \u0441\u043e\u0445\u0440\u0430\u043d\u0435\u043d\u044b \u0432 svod_cite()",
      all: "\u0412\u0441\u0435",
      dedupe_on: "\u0418\u0441\u043a\u043b\u044e\u0447\u0438\u0442\u044c \u0441\u043e\u0441\u0442\u0430\u0432\u043d\u044b\u0435 \u043e\u0431\u043b\u0430\u0441\u0442\u0438 (\u0422\u044e\u043c\u0435\u043d\u044c \u0438 \u0410\u0440\u0445\u0430\u043d\u0433\u0435\u043b\u044c\u0441\u043a)",
      index_1990: "\u0418\u043d\u0434\u0435\u043a\u0441 1990 = 100",
      show_online: "\u041f\u043e\u043a\u0430\u0437\u0430\u0442\u044c \u0414\u042d\u0413 (\u043e\u043d\u043b\u0430\u0439\u043d 2021 / 2024)",
      reported_lbl: "\u0424\u0430\u043a\u0442",
      plan_lbl: "\u041f\u043b\u0430\u043d 1987"
    }
  };

  var state = {
    lang: "en",
    tab: "explore",
    chart: "century",
    centuryMeasure: "Crude steel output",
    repDataset: "ussr_population",
    transInd: "life_expectancy",
    transIndex: false,
    transCountries: ["RUS", "EST", "POL", "UKR", "KAZ"],
    regInd: "grp_million_rub",
    regYear: 2023,
    regDedupe: true,
    elecType: "all",
    elecOnline: true,
    catMode: "datasets",
    catQuery: "",
    catLib: "",
    catLic: "",
    errKind: "",
    errDs: ""
  };

  var currentRCode = "";
  var currentCite = "";

  function t(k) { return (I18N[state.lang] && I18N[state.lang][k]) || I18N.en[k] || k; }
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function fmtNum(n, digits) {
    if (n == null || isNaN(n)) return "\u2014";
    return Number(n).toLocaleString(state.lang === "ru" ? "ru-RU" : "en-US", {
      maximumFractionDigits: digits == null ? 1 : digits
    });
  }

  function copyText(txt, btn) {
    var done = function () {
      if (!btn) return;
      var orig = btn.textContent;
      btn.textContent = t("copied");
      btn.classList.add("copied");
      setTimeout(function () {
        btn.textContent = orig;
        btn.classList.remove("copied");
      }, 1300);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(done, function () { fallbackCopy(txt); done(); });
    } else {
      fallbackCopy(txt);
      done();
    }
  }
  function fallbackCopy(txt) {
    var ta = document.createElement("textarea");
    ta.value = txt;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(ta);
  }

  // Build lookup of dataset_id -> indicator text for catalog search (e.g. Y477110005 -> ru26_01)
  var dsMeasureHaystack = {};
  D.measures.forEach(function (m) {
    var ds = m[0];
    if (!dsMeasureHaystack[ds]) dsMeasureHaystack[ds] = [];
    dsMeasureHaystack[ds].push(m[1] + " " + m[2]);
  });
  Object.keys(dsMeasureHaystack).forEach(function (k) {
    dsMeasureHaystack[k] = dsMeasureHaystack[k].join(" ").toLowerCase();
  });

  function renderStats() {
    var m = D.meta;
    document.getElementById("version-tag").textContent = "v" + m.version;
    document.getElementById("archive-stats").innerHTML =
      "<div><dt>" + esc(t("stat_ds")) + "</dt><dd>" + fmtNum(m.total_datasets, 0) + "</dd></div>" +
      "<div><dt>" + esc(t("stat_obs")) + "</dt><dd>" + fmtNum(m.total_observations, 0) + "</dd></div>" +
      "<div><dt>" + esc(t("stat_ind")) + "</dt><dd>" + fmtNum(m.total_measures, 0) + "</dd></div>" +
      "<div><dt>" + esc(t("stat_err")) + "</dt><dd>" + fmtNum(m.total_errata, 0) + "</dd></div>";
  }

  function applyLang() {
    document.documentElement.lang = state.lang;
    document.getElementById("lang-toggle").textContent = state.lang === "en" ? "RU" : "EN";
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    renderStats();
    renderActiveChart();
    renderCatalog();
    renderErrata();
    renderBundledTable();
  }

  // SVG tooltip helper
  var tip = document.getElementById("chart-tooltip");
  function showTip(evt, html) {
    var stage = document.getElementById("chart-stage").getBoundingClientRect();
    tip.innerHTML = html;
    tip.hidden = false;
    var left = evt.clientX - stage.left + 12;
    var top = evt.clientY - stage.top - 10;
    if (left + 250 > stage.width) left = Math.max(8, left - 260);
    tip.style.left = left + "px";
    tip.style.top = Math.max(4, top) + "px";
  }
  function hideTip() { tip.hidden = true; }

  function bindSvgTips(svgEl) {
    svgEl.querySelectorAll("[data-tip]").forEach(function (el) {
      el.addEventListener("mousemove", function (e) { showTip(e, el.getAttribute("data-tip")); });
      el.addEventListener("mouseleave", hideTip);
    });
  }

  function setChartStage(svgMarkup) {
    var stage = document.getElementById("chart-stage");
    stage.innerHTML = svgMarkup + '<div class="chart-tooltip" id="chart-tooltip" hidden></div>';
    tip = document.getElementById("chart-tooltip");
    var svg = stage.querySelector("svg");
    if (svg) bindSvgTips(svg);
  }

  // CHART 1: USSR Century (1913-1987)
  function renderCentury() {
    var measures = [];
    var seen = {};
    century.forEach(function (r) {
      if (!seen[r.measure_en]) { seen[r.measure_en] = true; measures.push(r); }
    });
    if (!seen[state.centuryMeasure]) state.centuryMeasure = measures[0].measure_en;

    var rows = century.filter(function (r) { return r.measure_en === state.centuryMeasure; });
    rows.sort(function (a, b) { return a.year - b.year; });
    var sample = rows[0];

    document.getElementById("chart-title").textContent =
      state.lang === "ru" ? sample.measure_ru : sample.measure_en;
    document.getElementById("chart-subtitle").textContent =
      (state.lang === "ru" ? "Единица: " : "Unit: ") + sample.unit + " · " + sample.domain;

    var ctrl = document.getElementById("chart-controls");
    ctrl.innerHTML = '<div class="control-group" style="flex:1 1 320px">' +
      '<label for="sel-century">' + (state.lang === "ru" ? "Показатель (36 рядов, 1913–1987)" : "Measure (36 series, 1913–1987)") + '</label>' +
      '<select id="sel-century">' +
      measures.map(function (m) {
        var lbl = state.lang === "ru" ? m.measure_ru : m.measure_en;
        return '<option value="' + esc(m.measure_en) + '"' + (m.measure_en === state.centuryMeasure ? " selected" : "") + '>' + esc(lbl + " (" + m.unit + ")") + '</option>';
      }).join("") + '</select></div>';
    document.getElementById("sel-century").addEventListener("change", function (e) {
      state.centuryMeasure = e.target.value;
      renderCentury();
    });

    var callout = document.getElementById("chart-callout");
    callout.hidden = false;
    callout.innerHTML = '<strong>' + (state.lang === "ru" ? "Границы СССР: " : "Border scope: ") + '</strong>' + esc(sample.border_scope);

    var reported = rows.filter(function (r) { return r.basis === "reported" && r.value != null; });
    var planned = rows.filter(function (r) { return r.basis === "plan" && r.value != null; });
    var allPts = reported.concat(planned);

    document.getElementById("chart-legend").innerHTML =
      '<span class="legend-item"><span class="swatch" style="background:#065e5c"></span>' + esc(t("reported_lbl")) + '</span>' +
      (planned.length ? '<span class="legend-item"><span class="swatch" style="background:#972817;border-top:2px dashed #972817;height:0"></span>' + esc(t("plan_lbl")) + '</span>' : '');

    var W = 960, H = 360, ml = 72, mr = 30, mt = 24, mb = 44;
    var pw = W - ml - mr, ph = H - mt - mb;
    var xs = allPts.map(function (d) { return d.year; });
    var ys = allPts.map(function (d) { return d.value; });
    var minX = Math.min.apply(null, xs), maxX = Math.max.apply(null, xs);
    if (minX === maxX) { minX -= 1; maxX += 1; }
    var minY = Math.min(0, Math.min.apply(null, ys));
    var maxY = Math.max.apply(null, ys) * 1.12 || 1;
    var sx = function (x) { return ml + ((x - minX) / (maxX - minX)) * pw; };
    var sy = function (y) { return mt + ph - ((y - minY) / (maxY - minY)) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(sample.measure_en) + '">'];
    for (var g = 0; g <= 4; g++) {
      var gyVal = minY + (maxY - minY) * (g / 4);
      var gy = sy(gyVal);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#dadfd8" stroke-width="1"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="Consolas,monospace" font-size="11" fill="#4b5a57">' + esc(fmtNum(gyVal, 1)) + '</text>');
    }
    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#233534" stroke-width="1.5"/>');
    var uniqYears = Array.from(new Set(allPts.map(function (d) { return d.year; }))).sort(function (a, b) { return a - b; });
    uniqYears.forEach(function (yr) {
      var x = sx(yr);
      parts.push('<line x1="' + x + '" y1="' + (mt + ph) + '" x2="' + x + '" y2="' + (mt + ph + 5) + '" stroke="#233534"/>');
      parts.push('<text x="' + x + '" y="' + (mt + ph + 20) + '" text-anchor="middle" font-family="Consolas,monospace" font-size="11" fill="#192523">' + yr + '</text>');
    });

    if (reported.length > 1) {
      var dPath = reported.map(function (d, i) { return (i ? "L" : "M") + sx(d.year).toFixed(1) + "," + sy(d.value).toFixed(1); }).join(" ");
      parts.push('<path d="' + dPath + '" fill="none" stroke="#065e5c" stroke-width="2.5"/>');
    }
    if (reported.length && planned.length) {
      var lastR = reported[reported.length - 1];
      var firstP = planned[0];
      parts.push('<line x1="' + sx(lastR.year) + '" y1="' + sy(lastR.value) + '" x2="' + sx(firstP.year) + '" y2="' + sy(firstP.value) + '" stroke="#972817" stroke-width="2" stroke-dasharray="5,4"/>');
    }
    reported.forEach(function (d) {
      var tipTxt = d.year + " (" + t("reported_lbl") + "): " + fmtNum(d.value, 2) + " " + sample.unit;
      parts.push('<circle cx="' + sx(d.year).toFixed(1) + '" cy="' + sy(d.value).toFixed(1) + '" r="5" fill="#065e5c" stroke="#fcfaf4" stroke-width="1.5" data-tip="' + esc(tipTxt) + '"/>');
    });
    planned.forEach(function (d) {
      var x = sx(d.year), y = sy(d.value);
      var tipTxt = d.year + " (" + t("plan_lbl") + "): " + fmtNum(d.value, 2) + " " + sample.unit;
      parts.push('<polygon points="' + x + ',' + (y - 6) + ' ' + (x + 6) + ',' + y + ' ' + x + ',' + (y + 6) + ' ' + (x - 6) + ',' + y + '" fill="#fcfaf4" stroke="#972817" stroke-width="2.2" data-tip="' + esc(tipTxt) + '"/>');
    });
    parts.push("</svg>");
    setChartStage(parts.join(""));

    document.getElementById("chart-note").textContent =
      "Source: Goskomstat USSR, Narodnoe khozyaistvo SSSR za 70 let (1987), via Istmat (" + sample.source_locator + ").";
    document.getElementById("chart-extra-table").innerHTML = "";

    currentRCode = 'library(svod)\nsubset(ussr_century, measure_en == "' + sample.measure_en + '")[, c("year", "basis", "value", "unit")]';
    currentCite = "Goskomstat USSR (1987), Narodnoe khozyaistvo SSSR za 70 let, via Svod v0.3.0 (ussr_century).";
    document.getElementById("chart-r-preview").textContent = currentRCode;
  }

  // CHART 2: USSR Republics (1979-1990)
  function renderRepublics() {
    var dsIds = Array.from(new Set(republics.map(function (r) { return r.dataset_id; })));
    if (dsIds.indexOf(state.repDataset) < 0) state.repDataset = dsIds[0];

    var sub = republics.filter(function (r) { return r.dataset_id === state.repDataset && r.entity_level === "republic" && r.value != null; });
    var periods = Array.from(new Set(sub.map(function (r) { return r.period; }))).sort();
    var latestP = periods[periods.length - 1];
    var rows = sub.filter(function (r) { return r.period === latestP; }).sort(function (a, b) { return b.value - a.value; });
    var unit = rows[0] ? rows[0].unit : "";

    document.getElementById("chart-title").textContent =
      (state.lang === "ru" ? "Союзные республики СССР: " : "USSR Union Republics: ") + state.repDataset;
    document.getElementById("chart-subtitle").textContent =
      (state.lang === "ru" ? "Период: " : "Period: ") + latestP + " · " + unit + " (union total excluded)";

    var ctrl = document.getElementById("chart-controls");
    ctrl.innerHTML = '<div class="control-group">' +
      '<label for="sel-rep-ds">' + (state.lang === "ru" ? "Серия" : "Series") + '</label>' +
      '<select id="sel-rep-ds">' +
      dsIds.map(function (id) {
        return '<option value="' + esc(id) + '"' + (id === state.repDataset ? " selected" : "") + '>' + esc(id) + '</option>';
      }).join("") + '</select></div>';
    document.getElementById("sel-rep-ds").addEventListener("change", function (e) {
      state.repDataset = e.target.value;
      renderRepublics();
    });

    document.getElementById("chart-callout").hidden = true;
    document.getElementById("chart-legend").innerHTML = "";

    var W = 960, barH = 22, gap = 7, ml = 165, mr = 95, mt = 14, mb = 24;
    var H = mt + mb + rows.length * (barH + gap);
    var maxV = Math.max.apply(null, rows.map(function (r) { return r.value; })) || 1;
    var pw = W - ml - mr;

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="USSR Republics">'];
    rows.forEach(function (r, idx) {
      var y = mt + idx * (barH + gap);
      var w = Math.max(2, (r.value / maxV) * pw);
      var lbl = state.lang === "ru" ? r.name_ru : r.name_en;
      var tipTxt = lbl + " (" + r.period + "): " + fmtNum(r.value, 1) + " " + unit;
      parts.push('<text x="' + (ml - 10) + '" y="' + (y + 15) + '" text-anchor="end" font-family="system-ui,sans-serif" font-size="13" fill="#192523">' + esc(lbl) + '</text>');
      parts.push('<rect x="' + ml + '" y="' + y + '" width="' + w.toFixed(1) + '" height="' + barH + '" fill="' + (idx === 0 ? "#972817" : "#065e5c") + '" data-tip="' + esc(tipTxt) + '"/>');
      parts.push('<text x="' + (ml + w + 7).toFixed(1) + '" y="' + (y + 15) + '" font-family="Consolas,monospace" font-size="12" fill="#192523">' + esc(fmtNum(r.value, 1)) + '</text>');
    });
    parts.push("</svg>");
    setChartStage(parts.join(""));

    var sumRep = rows.reduce(function (acc, r) { return acc + r.value; }, 0);
    document.getElementById("chart-note").textContent =
      "Sum across 15 union republics (" + latestP + "): " + fmtNum(sumRep, 1) + " " + unit + ". Source: Goskomstat USSR 1989/1990 yearbooks.";
    document.getElementById("chart-extra-table").innerHTML = "";

    currentRCode = 'library(svod)\nsubset(ussr_republics, dataset_id == "' + state.repDataset + '" & entity_level == "republic" & period == "' + latestP + '")';
    currentCite = "Goskomstat USSR (1990), Narodnoe khozyaistvo SSSR v 1989 g., via Svod v0.3.0 (ussr_republics).";
    document.getElementById("chart-r-preview").textContent = currentRCode;
  }

  // CHART 3: Post-Soviet Transition (1990-2025)
  var TRANS_INDS = [
    { key: "life_expectancy", en: "Life expectancy at birth (years)", ru: "Ожидаемая продолжительность жизни (лет)" },
    { key: "gdp_per_capita_maddison", en: "GDP per capita (Maddison, 2011 int-$)", ru: "ВВП на душу населения (Maddison, 2011 $)" },
    { key: "gdp_per_capita_wdi_const", en: "GDP per capita (WDI, const 2015 USD)", ru: "ВВП на душу населения (WDI, пост. 2015 USD)" },
    { key: "fertility_rate", en: "Total fertility rate (births / woman)", ru: "Суммарный коэффициент рождаемости" },
    { key: "infant_mortality", en: "Infant mortality (per 1,000 live births)", ru: "Младенческая смертность (на 1000 рожд.)" },
    { key: "urban_pct", en: "Urban population share (%)", ru: "Доля городского населения (%)" }
  ];

  function renderTransition() {
    var indObj = TRANS_INDS.filter(function (x) { return x.key === state.transInd; })[0] || TRANS_INDS[0];
    var allCountries = [];
    var cSeen = {};
    transition.forEach(function (r) {
      if (!cSeen[r.iso3]) { cSeen[r.iso3] = true; allCountries.push({ iso3: r.iso3, country: r.country }); }
    });
    allCountries.sort(function (a, b) { return a.iso3.localeCompare(b.iso3); });

    document.getElementById("chart-title").textContent = state.lang === "ru" ? indObj.ru : indObj.en;
    document.getElementById("chart-subtitle").textContent =
      state.transIndex
        ? (state.lang === "ru" ? "Индекс восстановления: 1990 = 100 (21 страна)" : "Recovery index: 1990 = 100 across 21 post-Soviet & comparator states")
        : (state.lang === "ru" ? "1990–2025, 21 постсоветская и сравнительная страна" : "1990–2025 across 21 post-Soviet & comparator states");

    var ctrl = document.getElementById("chart-controls");
    ctrl.innerHTML =
      '<div class="control-group" style="flex:1 1 280px">' +
      '<label for="sel-trans-ind">' + (state.lang === "ru" ? "Показатель" : "Indicator") + '</label>' +
      '<select id="sel-trans-ind">' +
      TRANS_INDS.map(function (x) {
        return '<option value="' + x.key + '"' + (x.key === state.transInd ? " selected" : "") + '>' + esc(state.lang === "ru" ? x.ru : x.en) + '</option>';
      }).join("") + '</select></div>' +
      '<label class="check-inline"><input type="checkbox" id="chk-trans-idx"' + (state.transIndex ? " checked" : "") + '> ' + esc(t("index_1990")) + '</label>' +
      '<div class="country-picker" style="width:100%">' +
      allCountries.map(function (c) {
        var ch = state.transCountries.indexOf(c.iso3) >= 0;
        return '<label><input type="checkbox" class="chk-iso" value="' + c.iso3 + '"' + (ch ? " checked" : "") + '> ' + c.iso3 + '</label>';
      }).join("") + '</div>';

    document.getElementById("sel-trans-ind").addEventListener("change", function (e) { state.transInd = e.target.value; renderTransition(); });
    document.getElementById("chk-trans-idx").addEventListener("change", function (e) { state.transIndex = e.target.checked; renderTransition(); });
    ctrl.querySelectorAll(".chk-iso").forEach(function (el) {
      el.addEventListener("change", function () {
        var picked = [];
        ctrl.querySelectorAll(".chk-iso:checked").forEach(function (c) { picked.push(c.value); });
        state.transCountries = picked.length ? picked : ["RUS"];
        renderTransition();
      });
    });

    document.getElementById("chart-callout").hidden = true;

    var seriesList = state.transCountries.map(function (iso, idx) {
      var rows = transition.filter(function (r) { return r.iso3 === iso && r[state.transInd] != null; })
        .sort(function (a, b) { return a.year - b.year; });
      var base90 = null;
      for (var i = 0; i < rows.length; i++) {
        if (rows[i].year === 1990 && rows[i][state.transInd]) { base90 = rows[i][state.transInd]; break; }
      }
      if (!base90 && rows.length) base90 = rows[0][state.transInd];
      var pts = rows.map(function (r) {
        var raw = r[state.transInd];
        var val = state.transIndex && base90 ? (100 * raw / base90) : raw;
        return { year: r.year, val: val, raw: raw, country: r.country };
      });
      return { iso: iso, color: PALETTE[idx % PALETTE.length], pts: pts };
    }).filter(function (s) { return s.pts.length > 0; });

    document.getElementById("chart-legend").innerHTML = seriesList.map(function (s) {
      return '<span class="legend-item"><span class="swatch" style="background:' + s.color + '"></span>' + esc(s.iso) + '</span>';
    }).join("");

    var allPts = [];
    seriesList.forEach(function (s) { allPts = allPts.concat(s.pts); });
    var W = 960, H = 370, ml = 68, mr = 58, mt = 20, mb = 40;
    var pw = W - ml - mr, ph = H - mt - mb;
    var minX = Math.min.apply(null, allPts.map(function (p) { return p.year; }));
    var maxX = Math.max.apply(null, allPts.map(function (p) { return p.year; }));
    var minY = Math.min.apply(null, allPts.map(function (p) { return p.val; }));
    var maxY = Math.max.apply(null, allPts.map(function (p) { return p.val; }));
    var padY = (maxY - minY) * 0.08 || 1;
    minY -= padY; maxY += padY;
    var sx = function (x) { return ml + ((x - minX) / Math.max(1, maxX - minX)) * pw; };
    var sy = function (y) { return mt + ph - ((y - minY) / Math.max(1e-6, maxY - minY)) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(indObj.en) + '">'];
    for (var g = 0; g <= 4; g++) {
      var gyVal = minY + (maxY - minY) * (g / 4);
      var gy = sy(gyVal);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#dadfd8"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="Consolas,monospace" font-size="11" fill="#4b5a57">' + esc(fmtNum(gyVal, 1)) + '</text>');
    }
    if (state.transIndex && minY <= 100 && maxY >= 100) {
      parts.push('<line x1="' + ml + '" y1="' + sy(100) + '" x2="' + (W - mr) + '" y2="' + sy(100) + '" stroke="#233534" stroke-dasharray="4,4"/>');
    }
    for (var yr = 1990; yr <= 2025; yr += 5) {
      if (yr >= minX && yr <= maxX) {
        parts.push('<text x="' + sx(yr) + '" y="' + (mt + ph + 20) + '" text-anchor="middle" font-family="Consolas,monospace" font-size="11" fill="#192523">' + yr + '</text>');
      }
    }
    seriesList.forEach(function (s) {
      var dPath = s.pts.map(function (p, i) { return (i ? "L" : "M") + sx(p.year).toFixed(1) + "," + sy(p.val).toFixed(1); }).join(" ");
      parts.push('<path d="' + dPath + '" fill="none" stroke="' + s.color + '" stroke-width="2.2"/>');
      var last = s.pts[s.pts.length - 1];
      parts.push('<text x="' + (sx(last.year) + 6).toFixed(1) + '" y="' + (sy(last.val) + 4).toFixed(1) + '" font-family="Consolas,monospace" font-size="11" font-weight="700" fill="' + s.color + '">' + esc(s.iso) + '</text>');
      s.pts.forEach(function (p) {
        var tipTxt = p.country + " (" + p.year + "): " + fmtNum(p.val, 1) + (state.transIndex ? " [raw " + fmtNum(p.raw, 1) + "]" : "");
        parts.push('<circle cx="' + sx(p.year).toFixed(1) + '" cy="' + sy(p.val).toFixed(1) + '" r="3.5" fill="' + s.color + '" opacity="0.01" data-tip="' + esc(tipTxt) + '"/>');
      });
    });
    parts.push("</svg>");
    setChartStage(parts.join(""));

    document.getElementById("chart-note").textContent =
      "Source: World Bank WDI (CC BY 4.0) & Maddison Project Database 2023 (CC BY 4.0), via Svod v0.3.0 (post_soviet_transition).";
    document.getElementById("chart-extra-table").innerHTML = "";

    currentRCode = 'library(svod)\nsubset(post_soviet_transition, iso3 %in% c("' + state.transCountries.join('", "') + '"))[, c("iso3", "year", "' + state.transInd + '")]';
    currentCite = "World Bank WDI & Maddison Project Database 2023, compiled in Svod v0.3.0 (post_soviet_transition).";
    document.getElementById("chart-r-preview").textContent = currentRCode;
  }

  // CHART 4: Russian Regions (2001-2024) + Live Nested-Region Deduplication Toggle
  var REG_INDS = [
    { key: "grp_million_rub", en: "Gross Regional Product (million RUB)", ru: "ВРП (млн руб.)", summable: true },
    { key: "population_thousands", en: "Population (thousands)", ru: "Численность населения (тыс. чел.)", summable: true },
    { key: "grp_per_capita_rub", en: "GRP per capita (RUB)", ru: "ВРП на душу населения (руб.)", summable: false },
    { key: "avg_monthly_wage_rub", en: "Average monthly wage (RUB)", ru: "Среднемесячная зарплата (руб.)", summable: false },
    { key: "life_expectancy_total", en: "Life expectancy, total (years)", ru: "Ожидаемая продолжительность жизни (лет)", summable: false },
    { key: "unemployment_pct", en: "Unemployment rate (%)", ru: "Уровень безработицы (%)", summable: false },
    { key: "poverty_pct", en: "Poverty rate (%)", ru: "Уровень бедности (%)", summable: false }
  ];

  function renderRegions() {
    var indObj = REG_INDS.filter(function (x) { return x.key === state.regInd; })[0] || REG_INDS[0];
    var years = Array.from(new Set(regions.filter(function (r) { return r[state.regInd] != null; }).map(function (r) { return r.year; }))).sort(function (a, b) { return b - a; });
    if (years.indexOf(state.regYear) < 0) state.regYear = years[0];

    var rawYear = regions.filter(function (r) { return r.year === state.regYear && r[state.regInd] != null; });
    var shown = state.regDedupe ? rawYear.filter(function (r) { return !r.is_nested_parent; }) : rawYear.slice();
    shown.sort(function (a, b) { return b[state.regInd] - a[state.regInd]; });
    var top20 = shown.slice(0, 20);

    document.getElementById("chart-title").textContent =
      (state.lang === "ru" ? indObj.ru : indObj.en) + " — " + state.regYear;
    document.getElementById("chart-subtitle").textContent =
      (state.lang === "ru" ? "Топ-20 субъектов РФ (" + shown.length + " регионов в выборке)" : "Top 20 federal subjects (" + shown.length + " rows active)");

    var ctrl = document.getElementById("chart-controls");
    ctrl.innerHTML =
      '<div class="control-group" style="flex:1 1 260px">' +
      '<label for="sel-reg-ind">' + (state.lang === "ru" ? "Показатель" : "Indicator") + '</label>' +
      '<select id="sel-reg-ind">' +
      REG_INDS.map(function (x) {
        return '<option value="' + x.key + '"' + (x.key === state.regInd ? " selected" : "") + '>' + esc(state.lang === "ru" ? x.ru : x.en) + '</option>';
      }).join("") + '</select></div>' +
      '<div class="control-group" style="min-width:120px">' +
      '<label for="sel-reg-yr">' + (state.lang === "ru" ? "Год" : "Year") + '</label>' +
      '<select id="sel-reg-yr">' +
      years.map(function (y) {
        return '<option value="' + y + '"' + (y === state.regYear ? " selected" : "") + '>' + y + '</option>';
      }).join("") + '</select></div>' +
      '<label class="check-inline"><input type="checkbox" id="chk-reg-dedupe"' + (state.regDedupe ? " checked" : "") + '> ' + esc(t("dedupe_on")) + '</label>';

    document.getElementById("sel-reg-ind").addEventListener("change", function (e) { state.regInd = e.target.value; renderRegions(); });
    document.getElementById("sel-reg-yr").addEventListener("change", function (e) { state.regYear = Number(e.target.value); renderRegions(); });
    document.getElementById("chk-reg-dedupe").addEventListener("change", function (e) { state.regDedupe = e.target.checked; renderRegions(); });

    var callout = document.getElementById("chart-callout");
    if (indObj.summable) {
      var sumRaw = rawYear.reduce(function (a, r) { return a + r[state.regInd]; }, 0);
      var sumClean = rawYear.filter(function (r) { return !r.is_nested_parent; }).reduce(function (a, r) { return a + r[state.regInd]; }, 0);
      var delta = sumRaw - sumClean;
      callout.hidden = false;
      callout.innerHTML = state.regDedupe
        ? '<strong>svod_dedupe_regions() ACTIVE:</strong> National sum = <strong>' + fmtNum(sumClean, 1) + '</strong> (' + shown.length + ' non-overlapping subjects; prevented <strong>+' + fmtNum(delta, 1) + '</strong> nested Tyumen/Arkhangelsk double-counting).'
        : '<strong>WARNING (raw nested parents included):</strong> National sum = <strong>' + fmtNum(sumRaw, 1) + '</strong> — overstates total by <strong>+' + fmtNum(delta, 1) + '</strong> due to Tyumen &amp; Arkhangelsk parent rows!';
    } else {
      callout.hidden = true;
    }

    document.getElementById("chart-legend").innerHTML = "";
    var W = 960, barH = 20, gap = 6, ml = 250, mr = 105, mt = 10, mb = 20;
    var H = mt + mb + top20.length * (barH + gap);
    var maxV = Math.max.apply(null, top20.map(function (r) { return r[state.regInd]; })) || 1;
    var pw = W - ml - mr;

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian Regions">'];
    top20.forEach(function (r, idx) {
      var y = mt + idx * (barH + gap);
      var val = r[state.regInd];
      var w = Math.max(2, (val / maxV) * pw);
      var fill = r.is_nested_parent ? "#972817" : "#065e5c";
      var label = r.territory_ru.length > 34 ? r.territory_ru.slice(0, 33) + "\u2026" : r.territory_ru;
      var tipTxt = r.territory_ru + " (OKTMO " + r.oktmo + "): " + fmtNum(val, 1) + (r.is_nested_parent ? " [NESTED PARENT]" : "");
      parts.push('<text x="' + (ml - 8) + '" y="' + (y + 14) + '" text-anchor="end" font-family="system-ui,sans-serif" font-size="12" fill="#192523">' + esc(label) + '</text>');
      parts.push('<rect x="' + ml + '" y="' + y + '" width="' + w.toFixed(1) + '" height="' + barH + '" fill="' + fill + '" data-tip="' + esc(tipTxt) + '"/>');
      parts.push('<text x="' + (ml + w + 6).toFixed(1) + '" y="' + (y + 14) + '" font-family="Consolas,monospace" font-size="11" fill="#192523">' + esc(fmtNum(val, 1)) + '</text>');
    });
    parts.push("</svg>");
    setChartStage(parts.join(""));

    document.getElementById("chart-note").textContent =
      "Source: Rosstat via To Be Precise (CC BY 4.0), Svod v0.3.0 (russia_regions_core). Crimson bars indicate nested parent oblasts when deduplication is disabled.";
    document.getElementById("chart-extra-table").innerHTML = "";

    currentRCode = 'library(svod)\nr <- subset(russia_regions_core, year == ' + state.regYear + ')\n' +
      (state.regDedupe ? 'r <- svod_dedupe_regions(r, nested = "exclude_parents")\n' : '') +
      'head(r[order(-r$' + state.regInd + '), c("oktmo", "territory_ru", "' + state.regInd + '")], 20)';
    currentCite = "To Be Precise / Rosstat (CC BY 4.0), compiled in Svod v0.3.0 (russia_regions_core).";
    document.getElementById("chart-r-preview").textContent = currentRCode;
  }

  // CHART 5: Russian Federal Elections (2000-2024)
  function renderElections() {
    var filtered = elections.filter(function (r) {
      if (state.elecType !== "all" && r.election_type !== state.elecType) return false;
      if (!state.elecOnline && r.voting_mode === "online_aggregate") return false;
      return true;
    });

    // Aggregate per (year, election_type, voting_mode)
    var groups = {};
    filtered.forEach(function (r) {
      var k = r.year + "|" + r.election_type + "|" + r.voting_mode;
      if (!groups[k]) {
        groups[k] = {
          year: r.year, type: r.election_type, mode: r.voting_mode, source: r.source_id,
          regions: 0, precincts: 0, reg: 0, cast: 0, leader: 0
        };
      }
      var g = groups[k];
      g.regions += 1;
      g.precincts += (r.precincts || 0);
      g.reg += (r.registered_voters || 0);
      g.cast += (r.ballots_cast || 0);
      g.leader += (r.leader_votes || 0);
    });
    var rows = Object.keys(groups).map(function (k) {
      var g = groups[k];
      g.turnout = g.reg > 0 ? (100 * g.cast / g.reg) : null;
      g.leaderPct = g.cast > 0 ? (100 * g.leader / g.cast) : null;
      return g;
    }).sort(function (a, b) { return a.year - b.year || a.mode.localeCompare(b.mode); });

    document.getElementById("chart-title").textContent =
      state.lang === "ru" ? "Федеральные выборы в России (2000–2024)" : "Russian Federal Elections (2000–2024)";
    document.getElementById("chart-subtitle").textContent =
      state.lang === "ru" ? "11 национальных кампаний (>1,045 млн протоколов УИК), ДЭГ отделено от бумажных участков" : "All 11 national contests (>1.045M precinct rows), keeping online remote voting strictly separate";

    var ctrl = document.getElementById("chart-controls");
    ctrl.innerHTML =
      '<div class="control-group">' +
      '<label for="sel-elec-type">' + (state.lang === "ru" ? "Тип выборов" : "Contest type") + '</label>' +
      '<select id="sel-elec-type">' +
      '<option value="all"' + (state.elecType === "all" ? " selected" : "") + '>' + esc(t("all")) + ' (11)</option>' +
      '<option value="presidential"' + (state.elecType === "presidential" ? " selected" : "") + '>Presidential (6)</option>' +
      '<option value="parliamentary"' + (state.elecType === "parliamentary" ? " selected" : "") + '>Parliamentary (5)</option>' +
      '</select></div>' +
      '<label class="check-inline"><input type="checkbox" id="chk-elec-on"' + (state.elecOnline ? " checked" : "") + '> ' + esc(t("show_online")) + '</label>';

    document.getElementById("sel-elec-type").addEventListener("change", function (e) { state.elecType = e.target.value; renderElections(); });
    document.getElementById("chk-elec-on").addEventListener("change", function (e) { state.elecOnline = e.target.checked; renderElections(); });

    var callout = document.getElementById("chart-callout");
    callout.hidden = false;
    callout.innerHTML = '<strong>ERR-ELEC-03 provenance audit:</strong> Upstream RED (S18) truncated <code>2004.csv</code> and <code>2021.csv</code> mid-line on GitHub; Svod verified and substituted complete untruncated precinct CSVs from Kobak et al. (<code>S19</code>).';

    document.getElementById("chart-legend").innerHTML =
      '<span class="legend-item"><span class="swatch" style="background:#065e5c"></span>Turnout % (cast / registered)</span>' +
      '<span class="legend-item"><span class="swatch" style="background:#972817"></span>Leading candidate / party share %</span>';

    var offRows = rows.filter(function (r) { return r.mode === "offline_precincts"; });
    var W = 960, H = 330, ml = 56, mr = 30, mt = 20, mb = 44;
    var pw = W - ml - mr, ph = H - mt - mb;
    var sx = function (i) { return ml + (offRows.length > 1 ? (i / (offRows.length - 1)) * pw : pw / 2); };
    var sy = function (y) { return mt + ph - (y / 100) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian Federal Elections">'];
    [0, 25, 50, 75, 100].forEach(function (v) {
      var gy = sy(v);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#dadfd8"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="Consolas,monospace" font-size="11" fill="#4b5a57">' + v + '%</text>');
    });
    if (offRows.length > 1) {
      var pTurn = offRows.map(function (r, i) { return (i ? "L" : "M") + sx(i).toFixed(1) + "," + sy(r.turnout).toFixed(1); }).join(" ");
      var pLead = offRows.map(function (r, i) { return (i ? "L" : "M") + sx(i).toFixed(1) + "," + sy(r.leaderPct).toFixed(1); }).join(" ");
      parts.push('<path d="' + pTurn + '" fill="none" stroke="#065e5c" stroke-width="2.4"/>');
      parts.push('<path d="' + pLead + '" fill="none" stroke="#972817" stroke-width="2.4"/>');
    }
    offRows.forEach(function (r, i) {
      var x = sx(i);
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 18) + '" text-anchor="middle" font-family="Consolas,monospace" font-size="11" fill="#192523">' + r.year + '</text>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 32) + '" text-anchor="middle" font-family="Consolas,monospace" font-size="10" fill="#4b5a57">' + (r.type === "presidential" ? "Pres" : "Duma") + '</text>');
      var tipT = r.year + " " + r.type + " (" + r.source + ") — Turnout: " + fmtNum(r.turnout, 1) + "% | Cast: " + fmtNum(r.cast, 0);
      var tipL = r.year + " " + r.type + " (" + r.source + ") — Leader share: " + fmtNum(r.leaderPct, 1) + "%";
      parts.push('<circle cx="' + x.toFixed(1) + '" cy="' + sy(r.turnout).toFixed(1) + '" r="5" fill="#065e5c" stroke="#fcfaf4" stroke-width="1.5" data-tip="' + esc(tipT) + '"/>');
      parts.push('<circle cx="' + x.toFixed(1) + '" cy="' + sy(r.leaderPct).toFixed(1) + '" r="5" fill="#972817" stroke="#fcfaf4" stroke-width="1.5" data-tip="' + esc(tipL) + '"/>');
    });
    parts.push("</svg>");
    setChartStage(parts.join(""));

    document.getElementById("chart-note").textContent =
      "Source: Tarasenko, Bogatyrev & Savin (2026) RED (S18, CC BY 4.0) + Kobak, Shpilkin & Pshenichnikov (S19, 2004 & 2021).";

    document.getElementById("chart-extra-table").innerHTML =
      '<div class="table-wrap"><table><thead><tr>' +
      '<th>Year</th><th>Type</th><th>Mode</th><th>Source</th><th class="num">Regions</th><th class="num">Precincts</th><th class="num">Ballots cast</th><th class="num">Turnout %</th><th class="num">Leader %</th>' +
      '</tr></thead><tbody>' +
      rows.map(function (r) {
        return '<tr><td class="mono">' + r.year + '</td><td>' + esc(r.type) + '</td><td class="mono">' + esc(r.mode) + '</td>' +
          '<td class="mono">' + esc(r.source) + '</td><td class="num">' + r.regions + '</td><td class="num">' + fmtNum(r.precincts, 0) + '</td>' +
          '<td class="num">' + fmtNum(r.cast, 0) + '</td><td class="num">' + fmtNum(r.turnout, 1) + '%</td><td class="num">' + fmtNum(r.leaderPct, 1) + '%</td></tr>';
      }).join("") + '</tbody></table></div>';

    currentRCode = 'library(svod)\n# Bundled regional aggregates (or full download via svod_get("rus_elections_regional")):\n' +
      'aggregate(cbind(registered_voters, ballots_cast) ~ year + election_type + voting_mode, data = russia_elections, sum)';
    currentCite = "Tarasenko, Bogatyrev & Savin (2026) RED + Kobak et al., compiled in Svod v0.3.0 (russia_elections).";
    document.getElementById("chart-r-preview").textContent = currentRCode;
  }

  function renderActiveChart() {
    document.querySelectorAll("[data-chart]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-chart") === state.chart));
    });
    if (state.chart === "century") renderCentury();
    else if (state.chart === "republics") renderRepublics();
    else if (state.chart === "transition") renderTransition();
    else if (state.chart === "regions") renderRegions();
    else renderElections();
  }

  // TAB 2: Catalog & 3,135 Regional Indicators
  function initCatalogFilters() {
    var libs = Array.from(new Set(D.catalog.map(function (c) { return c.library; }))).sort();
    var lics = Array.from(new Set(D.catalog.map(function (c) { return c.license_bucket; }))).sort();
    document.getElementById("cat-lib").innerHTML = '<option value="">' + esc(t("all")) + '</option>' +
      libs.map(function (x) { return '<option value="' + esc(x) + '">' + esc(x) + '</option>'; }).join("");
    document.getElementById("cat-lic").innerHTML = '<option value="">' + esc(t("all")) + '</option>' +
      lics.map(function (x) { return '<option value="' + esc(x) + '">' + esc(x) + '</option>'; }).join("");
  }

  function renderCatalog() {
    var q = state.catQuery.trim().toLowerCase();
    var words = q ? q.split(/\s+/) : [];
    document.getElementById("mode-datasets").setAttribute("aria-pressed", String(state.catMode === "datasets"));
    document.getElementById("mode-indicators").setAttribute("aria-pressed", String(state.catMode === "indicators"));
    document.getElementById("cat-lib-wrap").hidden = state.catMode !== "datasets";
    document.getElementById("cat-lic-wrap").hidden = state.catMode !== "datasets";

    if (state.catMode === "datasets") {
      var list = D.catalog.filter(function (c) {
        if (state.catLib && c.library !== state.catLib) return false;
        if (state.catLic && c.license_bucket !== state.catLic) return false;
        if (!words.length) return true;
        var hay = (c.dataset_id + " " + c.title + " " + c.domain + " " + c.library + " " + c.period + " " + (dsMeasureHaystack[c.dataset_id] || "")).toLowerCase();
        return words.every(function (w) { return hay.indexOf(w) >= 0; });
      });
      document.getElementById("cat-count").textContent = list.length + " / " + D.catalog.length + " datasets shown";
      var base = D.meta.release_base;
      document.getElementById("cat-table-wrap").innerHTML =
        '<table><thead><tr><th>Dataset ID</th><th>Title</th><th>Collection</th><th>Period</th><th class="num">Rows</th><th>License</th><th>Access</th></tr></thead><tbody>' +
        list.map(function (c) {
          var cmd = 'svod_get("' + c.dataset_id + '")';
          var dl = base + "/" + encodeURIComponent(c.asset_csv_gz);
          return '<tr>' +
            '<td class="mono"><strong>' + esc(c.dataset_id) + '</strong></td>' +
            '<td>' + esc(c.title) + '</td>' +
            '<td class="mono">' + esc(c.library) + '</td>' +
            '<td class="mono">' + esc(c.period) + '</td>' +
            '<td class="num">' + fmtNum(c.rows, 0) + '</td>' +
            '<td><span class="tag-lic">' + esc(c.license_bucket) + '</span></td>' +
            '<td style="white-space:nowrap">' +
              '<button type="button" class="btn btn-copy" data-copy-raw="' + esc(cmd) + '">svod_get()</button> ' +
              '<a class="mono" href="' + esc(dl) + '" target="_blank" rel="noopener">.csv.gz</a>' +
            '</td></tr>';
        }).join("") + '</tbody></table>';
    } else {
      var mlist = D.measures.filter(function (m) {
        if (!words.length) return true;
        var hay = (m[0] + " " + m[1] + " " + m[2] + " " + m[3] + " " + m[4]).toLowerCase();
        return words.every(function (w) { return hay.indexOf(w) >= 0; });
      });
      var cap = mlist.slice(0, 200);
      document.getElementById("cat-count").textContent =
        mlist.length + " / " + D.measures.length + " regional indicators matched" + (mlist.length > 200 ? " (showing first 200 — narrow search)" : "");
      document.getElementById("cat-table-wrap").innerHTML =
        '<table><thead><tr><th>Code</th><th>Dataset</th><th>Indicator (RU)</th><th>Unit</th><th class="num">Reported</th><th>Last yr</th><th>R</th></tr></thead><tbody>' +
        cap.map(function (m) {
          var cmd = 'svod_get("' + m[0] + '", indicator = "' + m[1] + '")';
          return '<tr>' +
            '<td class="mono"><strong>' + esc(m[1]) + '</strong></td>' +
            '<td class="mono">' + esc(m[0]) + '</td>' +
            '<td>' + esc(m[2]) + '</td>' +
            '<td class="mono">' + esc(m[3]) + '</td>' +
            '<td class="num">' + fmtNum(m[5], 0) + '</td>' +
            '<td class="mono">' + esc(m[6]) + '</td>' +
            '<td><button type="button" class="btn btn-copy" data-copy-raw="' + esc(cmd) + '">Copy</button></td></tr>';
        }).join("") + '</tbody></table>';
    }
  }

  // TAB 3: Errata
  function initErrataFilters() {
    var kinds = Array.from(new Set(D.errata.map(function (e) { return e.kind; }))).sort();
    var dss = Array.from(new Set(D.errata.map(function (e) { return e.dataset_id; }))).sort();
    document.getElementById("err-kind").innerHTML = '<option value="">' + esc(t("all")) + '</option>' +
      kinds.map(function (k) { return '<option value="' + esc(k) + '">' + esc(k) + '</option>'; }).join("");
    document.getElementById("err-ds").innerHTML = '<option value="">' + esc(t("all")) + '</option>' +
      dss.map(function (d) { return '<option value="' + esc(d) + '">' + esc(d) + '</option>'; }).join("");
  }

  function renderErrata() {
    var list = D.errata.filter(function (e) {
      if (state.errKind && e.kind !== state.errKind) return false;
      if (state.errDs && e.dataset_id !== state.errDs) return false;
      return true;
    });
    document.getElementById("err-count").textContent = list.length + " / " + D.errata.length + " archival errata";
    document.getElementById("err-table-wrap").innerHTML =
      '<table><thead><tr><th>ID</th><th>Dataset</th><th>Territory / Scope</th><th>Kind</th><th>Printed / Raw</th><th>Verified Reconciliation</th><th>Evidence</th></tr></thead><tbody>' +
      list.map(function (e) {
        return '<tr>' +
          '<td class="mono"><strong>' + esc(e.erratum_id) + '</strong></td>' +
          '<td class="mono">' + esc(e.dataset_id) + '</td>' +
          '<td>' + esc(e.territory) + '</td>' +
          '<td><span class="tag-err">' + esc(e.kind) + '</span></td>' +
          '<td class="mono">' + esc(e.printed_or_raw) + '</td>' +
          '<td>' + esc(e.reconciled_or_note) + '</td>' +
          '<td class="mono">' + esc(e.source_evidence) + '</td></tr>';
      }).join("") + '</tbody></table>';
  }

  // TAB 4: Bundled Datasets Table
  function renderBundledTable() {
    var bundled = [
      ["ussr_century", "1913–1987", century.length, "36 long-run Soviet macro indicators; reported vs 1987 plan explicitly separated."],
      ["ussr_republics", "1979–1990", republics.length, "15 Soviet union republics + union totals across censuses and economic accounts."],
      ["post_soviet_transition", "1990–2025", transition.length, "21 post-Soviet & comparator states (WDI + Maddison Project 2023)."],
      ["russia_regions_core", "2001–2024", regions.length, "87 Russian federal subjects across 9 core indicators with nested parent/child flags."],
      ["russia_elections", "2000–2024", elections.length, "All 11 national contests (>1.045M precincts) with offline vs online separation."],
      ["svod_regions_dict", "1922–2025", geoDict.length, "109-row Cyrillic/English/OKTMO/OKATO/ISO/Soviet geography crosswalk."]
    ];
    document.getElementById("bundled-table-wrap").innerHTML =
      '<table><thead><tr><th>Object</th><th>Period</th><th class="num">Rows</th><th>Scope</th></tr></thead><tbody>' +
      bundled.map(function (b) {
        return '<tr><td class="mono"><strong>' + b[0] + '</strong></td><td class="mono">' + b[1] + '</td><td class="num">' + fmtNum(b[2], 0) + '</td><td>' + esc(b[3]) + '</td></tr>';
      }).join("") + '</tbody></table>';
  }

  // Tab navigation
  function setTab(tab) {
    if (["explore", "catalog", "errata", "rpkg"].indexOf(tab) < 0) tab = "explore";
    state.tab = tab;
    document.querySelectorAll(".tab-btn").forEach(function (b) {
      b.setAttribute("aria-selected", String(b.getAttribute("data-tab") === tab));
    });
    document.querySelectorAll(".panel").forEach(function (p) {
      p.hidden = (p.id !== "panel-" + tab);
    });
    if (window.location.hash !== "#" + tab) {
      try { history.replaceState(null, "", "#" + tab); } catch (e) {}
    }
  }

  // Event wiring
  document.querySelectorAll(".tab-btn").forEach(function (b) {
    b.addEventListener("click", function () { setTab(b.getAttribute("data-tab")); });
  });
  document.querySelectorAll("[data-chart]").forEach(function (b) {
    b.addEventListener("click", function () {
      state.chart = b.getAttribute("data-chart");
      renderActiveChart();
    });
  });
  document.getElementById("lang-toggle").addEventListener("click", function () {
    state.lang = state.lang === "en" ? "ru" : "en";
    applyLang();
  });
  document.getElementById("copy-r-btn").addEventListener("click", function (e) {
    copyText(currentRCode, e.currentTarget);
  });
  document.getElementById("copy-cite-btn").addEventListener("click", function (e) {
    copyText(currentCite, e.currentTarget);
  });
  document.getElementById("mode-datasets").addEventListener("click", function () { state.catMode = "datasets"; renderCatalog(); });
  document.getElementById("mode-indicators").addEventListener("click", function () { state.catMode = "indicators"; renderCatalog(); });
  document.getElementById("cat-query").addEventListener("input", function (e) { state.catQuery = e.target.value; renderCatalog(); });
  document.getElementById("cat-lib").addEventListener("change", function (e) { state.catLib = e.target.value; renderCatalog(); });
  document.getElementById("cat-lic").addEventListener("change", function (e) { state.catLic = e.target.value; renderCatalog(); });
  document.getElementById("err-kind").addEventListener("change", function (e) { state.errKind = e.target.value; renderErrata(); });
  document.getElementById("err-ds").addEventListener("change", function (e) { state.errDs = e.target.value; renderErrata(); });

  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-copy-raw], [data-copy-target]");
    if (!btn) return;
    if (btn.hasAttribute("data-copy-raw")) {
      copyText(btn.getAttribute("data-copy-raw"), btn);
    } else {
      var target = document.getElementById(btn.getAttribute("data-copy-target"));
      if (target) copyText(target.textContent, btn);
    }
  });

  // Boot
  initCatalogFilters();
  initErrataFilters();
  applyLang();
  var initHash = (window.location.hash || "").replace(/^#/, "");
  if (initHash) setTab(initHash);
})();
