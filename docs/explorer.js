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

  var SERIES_COLORS = ["#b8180e", "#0d0d0d", "#a66c00", "#0e6b6b", "#5c347a", "#1f6b36", "#8c341d", "#2c5282"];

  var I18N = {
    en: {
      nav_century: "I. 1913–1987",
      nav_republics: "II. Republics",
      nav_transition: "III. 1990–2025",
      nav_regions: "IV. Regions",
      nav_elections: "V. Elections",
      nav_errata: "Errata",
      nav_catalog: "Index (145)",
      nav_r: "R Package",
      hero_line1: "SVOD",
      hero_lede: "One hundred twelve years of Soviet and Russian quantitative history — 145 SHA-256 verified tables, 3,591,949 observations, and every original print misprint left intact.",
      cover_plate_h: "Archive Span · Six Bundled Panels",
      copy: "Copy",
      copied: "Copied",
      copy_r: "Copy R Code",
      copy_cite: "Copy Citation",
      show_r: "Reproducible R snippet",
      p1_num: "Plate I · Goskomstat 1987",
      p1_title: "Plan Versus Reality",
      p1_copy: "Soviet anniversary yearbooks routinely printed 1987 plan targets in the same table as realized output. Svod splits every series strictly into realized observations and plan figures, preserving pre-1940 and post-1940 territorial border notes.",
      lbl_measure_36: "Measure (36 series)",
      p2_num: "Plate II · Union Republics",
      p2_title: "Fifteen Republics, Never Double-Counted",
      p2_copy: "Before dissolution, the USSR spanned fifteen union republics from the RSFSR to Estonia. Svod isolates union totals from constituent republics so cross-republic sums reconcile against printed census totals.",
      lbl_series: "Republic Series",
      p3_num: "Plate III · Transition Panel",
      p3_title: "Shock & Divergence",
      p3_copy: "Twenty-one post-Soviet and Central European comparators from World Bank WDI and Maddison Project Database 2023. Toggle the 1990 baseline index to trace mortality shocks and GDP recovery side by side.",
      lbl_indicator: "Indicator",
      index_1990: "Index all series to 1990 = 100",
      lbl_countries: "Countries (21 available)",
      p4_num: "Plate IV · Rosstat Subjects",
      p4_title: "The Matryoshka Trap",
      p4_copy: "Raw Russian regional tables include Tyumen and Arkhangelsk twice: once combined with their autonomous okrugs (KhMAO, YaNAO, Nenets) and once separately. Uncheck deduplication to watch the exact double-counted inflation appear in vermilion.",
      lbl_year: "Year",
      dedupe_on: "Apply svod_dedupe_regions() — exclude nested parent oblasts",
      p5_num: "Plate V · Precinct Returns",
      p5_title: "One Million Precincts",
      p5_copy: "All eleven Russian national contests aggregated from over 1.045 million raw precinct protocols. Remote electronic voting (DEG) stays quarantined from paper precincts, and truncated 2004/2021 RED files are replaced by complete S19 records.",
      lbl_contest: "Contest Type",
      show_online: "Show online remote voting rows (2021 / 2024) separately",
      err_title: "Archival Forensics & Errata",
      err_sub: "Svod never silently alters primary records. Original 1991 Moscow print misprints, HTML OCR corruptions, OKTMO collisions, and upstream GitHub file truncations are preserved verbatim and documented with evidence.",
      case1_h: "The Two-Million Soviet Misprint (1991)",
      case1_p: "On page 68 of Goskomstat's 1990 yearbook, USSR rural population on 1 Jan 1991 prints as 96,381 thousand instead of 98,381 thousand — a boldface 8 → 6 typesetting failure repeated across RSFSR (146,543 vs 148,543) and six other cells, verified directly against printed page scans pp. 67–73.",
      case2_h: "ERR-ELEC-03: Truncated Election CSVs",
      case2_p: "In the upstream RED repository (commit ee9ead07), 2004.csv and 2021.csv truncate mid-line at 4.4 MiB and exactly 12.0 MiB. Svod caught both truncations during precinct reconciliation and substituted complete untruncated S19 files (95,426 and 94,952 UIKs) tagged explicitly by source_id.",
      lbl_err_kind: "Defect Kind",
      lbl_dataset: "Dataset",
      cat_title: "Complete Archive Index",
      cat_sub: "Instant offline search across all 145 SHA-256 verified tables and 3,135 Rosstat regional indicator codes (try Y477110005, pensions, elections, or mun_births).",
      mode_datasets: "Datasets (145)",
      mode_indicators: "Indicators (3,135)",
      lbl_search: "Filter (EN / RU / indicator code)",
      lbl_collection: "Collection",
      lbl_license: "License Bucket",
      rpkg_title: "One-Line R Workbench",
      rpkg_sub: "Six curated panels ship offline inside the svod package; all 145 extended tables download on demand from GitHub Releases data-v0.3.0 with automatic SHA-256 verification and local caching.",
      r_install_h: "Install & Offline Search",
      r_fetch_h: "Verified One-Line Fetch",
      r_geo_h: "Crosswalk & Deduplication",
      r_panel_h: "Municipal Balance & Errata",
      bundled_h: "Bundled Offline Datasets in svod 0.3.0",
      footer_left: "SVOD v0.3.0 · MIT Software · Upstream Licenses Preserved Per Dataset",
      all: "All",
      reported_lbl: "Realized (reported)",
      plan_lbl: "1987 Plan target"
    },
    ru: {
      nav_century: "I. 1913–1987",
      nav_republics: "II. Республики",
      nav_transition: "III. 1990–2025",
      nav_regions: "IV. Регионы",
      nav_elections: "V. Выборы",
      nav_errata: "Опечатки",
      nav_catalog: "Каталог (145)",
      nav_r: "Пакет R",
      hero_line1: "СВОД",
      hero_lede: "Сто двенадцать лет советской и российской статистики — 145 таблиц с проверкой SHA-256, 3 591 949 наблюдений и каждая типографская опечатка первоисточников без скрытых правок.",
      cover_plate_h: "Охват архива · Шесть встроенных панелей",
      copy: "Копировать",
      copied: "Скопировано",
      copy_r: "R-код",
      copy_cite: "Цитирование",
      show_r: "Воспроизводимый код на R",
      p1_num: "Таблица I · Госкомстат 1987",
      p1_title: "План и реальность",
      p1_copy: "Юбилейные ежегодники СССР печатали плановые задания 1987 года в одних таблицах с фактическим выпуском. Svod строго разделяет факт и план, сохраняя оговорки о границах до и после 1940 года.",
      lbl_measure_36: "Показатель (36 рядов)",
      p2_num: "Таблица II · Союзные республики",
      p2_title: "Пятнадцать республик без двойного счёта",
      p2_copy: "Союзные итоги в Svod строго отделены от пятнадцати республик — суммы по республикам точно сходятся с переписными итогами.",
      lbl_series: "Республиканская серия",
      p3_num: "Таблица III · Постсоветский переход",
      p3_title: "Шок и расхождение",
      p3_copy: "Двадцать одна постсоветская и сравнительная страна (World Bank WDI и Maddison 2023). Включите индекс 1990 = 100 для сравнения траекторий восстановления.",
      lbl_indicator: "Показатель",
      index_1990: "Индексировать ряды к 1990 = 100",
      lbl_countries: "Страны (доступно 21)",
      p4_num: "Таблица IV · Субъекты РФ",
      p4_title: "Ловушка матрёшек",
      p4_copy: "Исходные таблицы Росстата включают Тюменскую и Архангельскую области дважды — вместе с автономными округами и без них. Снимите галочку, чтобы увидеть двойной счёт в алом цвете.",
      lbl_year: "Год",
      dedupe_on: "Применить svod_dedupe_regions() — исключить составные области",
      p5_num: "Таблица V · Протоколы УИК",
      p5_title: "Миллион участков",
      p5_copy: "Все одиннадцать федеральных кампаний из более чем 1,045 млн протоколов УИК. ДЭГ отделён от бумажных участков, а оборванные файлы 2004 и 2021 гг. заменены полными из S19.",
      lbl_contest: "Тип выборов",
      show_online: "Показать строки ДЭГ (2021 / 2024) отдельно",
      err_title: "Архивная криминалистика",
      err_sub: "Svod не исправляет первоисточники молча. Опечатки московского издания 1991 г., ошибки OCR, коллизии ОКТМО и обрывы исходных CSV зафиксированы с доказательствами.",
      case1_h: "Двухмиллионная опечатка 1991 года",
      case1_p: "На с. 68 ежегодника Госкомстата за 1990 г. сельское население СССР на 1 января 1991 г. напечатано как 96 381 тыс. вместо 98 381 тыс. — сбой полужирного набора 8 → 6, повторившийся для РСФСР (146 543 vs 148 543) и ещё шести ячеек.",
      case2_h: "ERR-ELEC-03: оборванные CSV выборов",
      case2_p: "В репозитории RED (коммит ee9ead07) файлы 2004.csv и 2021.csv обрываются посреди строки (4,4 и ровно 12,0 МиБ). Svod выявил обрыв и подставил полные файлы S19 (95 426 и 94 952 УИК) с явной меткой source_id.",
      lbl_err_kind: "Тип дефекта",
      lbl_dataset: "Таблица",
      cat_title: "Полный указатель архива",
      cat_sub: "Мгновенный офлайн-поиск по 145 таблицам и 3 135 региональным показателям Росстата (попробуйте Y477110005, pensions, elections, mun_births).",
      mode_datasets: "Таблицы (145)",
      mode_indicators: "Показатели (3 135)",
      lbl_search: "Фильтр (EN / RU / код показателя)",
      lbl_collection: "Коллекция",
      lbl_license: "Лицензия",
      rpkg_title: "Работа в R в одну строку",
      rpkg_sub: "Шесть панелей встроены в пакет svod офлайн; все 145 таблиц загружаются по запросу с GitHub Releases data-v0.3.0 с проверкой SHA-256 и кэшированием.",
      r_install_h: "Установка и офлайн-поиск",
      r_fetch_h: "Загрузка с проверкой SHA-256",
      r_geo_h: "Справочник регионов и дедупликация",
      r_panel_h: "Муниципальная панель и опечатки",
      bundled_h: "Встроенные офлайн-датасеты svod 0.3.0",
      footer_left: "SVOD v0.3.0 · Код MIT · Лицензии первоисточников сохранены в каждой таблице",
      all: "Все",
      reported_lbl: "Факт",
      plan_lbl: "План 1987"
    }
  };

  var state = {
    lang: "en",
    centuryMeasure: "Electricity generation",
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

  var rCodeMap = { p1: "", p1Cite: "", p2: "", p3: "", p4: "", p5: "" };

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

  function mountSvg(stageId, svgHtml) {
    var stage = document.getElementById(stageId);
    stage.innerHTML = svgHtml + '<div class="tooltip-float" hidden></div>';
    var tip = stage.querySelector(".tooltip-float");
    var svg = stage.querySelector("svg");
    if (!svg) return;
    svg.querySelectorAll("[data-tip]").forEach(function (el) {
      el.addEventListener("mousemove", function (e) {
        var box = stage.getBoundingClientRect();
        tip.innerHTML = el.getAttribute("data-tip");
        tip.hidden = false;
        var left = e.clientX - box.left + 14;
        var top = e.clientY - box.top - 12;
        if (left + 260 > box.width) left = Math.max(6, left - 275);
        tip.style.left = left + "px";
        tip.style.top = Math.max(4, top) + "px";
      });
      el.addEventListener("mouseleave", function () { tip.hidden = true; });
    });
  }

  // Dataset -> indicator text haystack for catalog search (Y477110005 -> ru26_01)
  var dsMeasureHaystack = {};
  D.measures.forEach(function (m) {
    if (!dsMeasureHaystack[m[0]]) dsMeasureHaystack[m[0]] = [];
    dsMeasureHaystack[m[0]].push(m[1] + " " + m[2]);
  });
  Object.keys(dsMeasureHaystack).forEach(function (k) {
    dsMeasureHaystack[k] = dsMeasureHaystack[k].join(" ").toLowerCase();
  });

  // COVER GRAPHIC: Constructivist Temporal Span Diagram (1913-2025)
  function renderCover() {
    var ru = state.lang === "ru";
    var tracks = [
      { id: "ussr_century", label: ru ? "СССР: ВЕК" : "USSR CENTURY", a: 1913, b: 1987, color: "#f04a3a", rows: "292 rows" },
      { id: "ussr_republics", label: ru ? "15 РЕСПУБЛИК" : "15 REPUBLICS", a: 1979, b: 1990, color: "#ffffff", rows: "480 rows" },
      { id: "post_soviet_transition", label: ru ? "21 СТРАНА" : "21 TRANSITION", a: 1990, b: 2025, color: "#d4941a", rows: "756 rows" },
      { id: "russia_regions_core", label: ru ? "87 РЕГИОНОВ" : "87 REGIONS", a: 2001, b: 2024, color: "#f04a3a", rows: "2,088 rows" },
      { id: "russia_elections", label: ru ? "11 ВЫБОРОВ" : "11 ELECTIONS", a: 2000, b: 2024, color: "#ffffff", rows: "1.045M UIKs" },
      { id: "svod_regions_dict", label: ru ? "ГЕОСЛОВАРЬ" : "GEO CROSSWALK", a: 1922, b: 2025, color: "#787872", rows: "109 territories" }
    ];
    var W = 540, H = 266, ml = 122, mr = 16, mt = 18, mb = 32;
    var pw = W - ml - mr;
    var sx = function (y) { return ml + ((y - 1913) / (2025 - 1913)) * pw; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Archive temporal span 1913 to 2025">'];
    // Vertical epoch gridlines (1913, 1940, 1991, 2025)
    [1913, 1940, 1979, 1991, 2025].forEach(function (yr) {
      var x = sx(yr).toFixed(1);
      var is91 = yr === 1991;
      parts.push('<line x1="' + x + '" y1="' + mt + '" x2="' + x + '" y2="' + (H - mb) + '" stroke="' + (is91 ? "#d62818" : "#2f2d29") + '" stroke-width="' + (is91 ? "2" : "1") + '"' + (is91 ? ' stroke-dasharray="4,3"' : '') + '/>');
      parts.push('<text x="' + x + '" y="' + (H - 10) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11" fill="' + (is91 ? "#d62818" : "#b4ada0") + '">' + yr + '</text>');
    });
    tracks.forEach(function (tr, i) {
      var y = mt + 14 + i * 35;
      var x1 = sx(tr.a), x2 = sx(tr.b);
      var bw = Math.max(10, x2 - x1);
      parts.push('<text x="' + (ml - 10) + '" y="' + (y + 13) + '" text-anchor="end" font-family="Oswald,sans-serif" font-weight="600" font-size="13" letter-spacing="0.06em" fill="#f2ece1">' + tr.label + '</text>');
      parts.push('<rect x="' + x1.toFixed(1) + '" y="' + y + '" width="' + bw.toFixed(1) + '" height="18" fill="' + tr.color + '" data-tip="' + esc(tr.id + " (" + tr.a + "–" + tr.b + "): " + tr.rows) + '"/>');
    });
    parts.push("</svg>");
    mountSvg("cover-svg-stage", parts.join(""));

    var m = D.meta;
    document.getElementById("poster-facts").innerHTML =
      '<div><strong>' + fmtNum(m.total_datasets, 0) + '</strong><span>' + (state.lang === "ru" ? "таблиц в релизе" : "verified tables") + '</span></div>' +
      '<div><strong>' + fmtNum(m.total_measures, 0) + '</strong><span>' + (state.lang === "ru" ? "показателей Росстата" : "regional indicators") + '</span></div>' +
      '<div><strong>' + fmtNum(m.total_errata, 0) + '</strong><span>' + (state.lang === "ru" ? "архивных опечаток" : "forensic errata") + '</span></div>';
  }

  // PLATE I: USSR CENTURY (1913-1987)
  function initCenturySelect() {
    var measures = [];
    var seen = {};
    century.forEach(function (r) {
      if (!seen[r.measure_en]) { seen[r.measure_en] = true; measures.push(r); }
    });
    if (!seen[state.centuryMeasure]) state.centuryMeasure = measures[0].measure_en;
    var sel = document.getElementById("sel-century");
    sel.innerHTML = measures.map(function (m) {
      var lbl = state.lang === "ru" ? m.measure_ru : m.measure_en;
      return '<option value="' + esc(m.measure_en) + '"' + (m.measure_en === state.centuryMeasure ? " selected" : "") + '>' + esc(lbl + " (" + m.unit + ")") + '</option>';
    }).join("");
  }

  function renderPlate1() {
    initCenturySelect();
    var rows = century.filter(function (r) { return r.measure_en === state.centuryMeasure; })
      .sort(function (a, b) { return a.year - b.year; });
    var sample = rows[0];
    var reported = rows.filter(function (r) { return r.basis === "reported" && r.value != null; });
    var planned = rows.filter(function (r) { return r.basis === "plan" && r.value != null; });
    var allPts = reported.concat(planned);

    document.getElementById("p1-chart-title").textContent = state.lang === "ru" ? sample.measure_ru : sample.measure_en;
    document.getElementById("p1-unit").textContent = sample.unit + " · " + sample.domain;
    document.getElementById("p1-legend").innerHTML =
      '<span><i class="swatch" style="background:#111111"></i>' + esc(t("reported_lbl")) + '</span>' +
      (planned.length ? '<span><i class="swatch" style="background:#d62818"></i>' + esc(t("plan_lbl")) + '</span>' : '');

    var W = 820, H = 370, ml = 66, mr = 32, mt = 26, mb = 44;
    var pw = W - ml - mr, ph = H - mt - mb;
    var xs = allPts.map(function (d) { return d.year; });
    var ys = allPts.map(function (d) { return d.value; });
    var minX = Math.min.apply(null, xs), maxX = Math.max.apply(null, xs);
    if (minX === maxX) { minX -= 1; maxX += 1; }
    var minY = Math.min(0, Math.min.apply(null, ys));
    var maxY = Math.max.apply(null, ys) * 1.14 || 1;
    var sx = function (x) { return ml + ((x - minX) / (maxX - minX)) * pw; };
    var sy = function (y) { return mt + ph - ((y - minY) / (maxY - minY)) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(sample.measure_en) + '">'];
    for (var g = 0; g <= 4; g++) {
      var gyVal = minY + (maxY - minY) * (g / 4);
      var gy = sy(gyVal);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#cdc5b5" stroke-width="1"/>');
      parts.push('<text x="' + (ml - 10) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#46423b">' + esc(fmtNum(gyVal, 1)) + '</text>');
    }
    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#111111" stroke-width="2.5"/>');
    var uniqYears = Array.from(new Set(xs)).sort(function (a, b) { return a - b; });
    var lastYr = uniqYears[uniqYears.length - 1];
    var lastX = sx(lastYr);
    var prevLabelX = -1e9;
    uniqYears.forEach(function (yr, idx) {
      var x = sx(yr);
      parts.push('<line x1="' + x.toFixed(1) + '" y1="' + (mt + ph) + '" x2="' + x.toFixed(1) + '" y2="' + (mt + ph + 6) + '" stroke="#111111" stroke-width="2"/>');
      var isFirst = idx === 0;
      var isLast = yr === lastYr;
      var fitsPrev = (x - prevLabelX) >= 48;
      var fitsLast = isLast || (lastX - x) >= 48;
      if (isFirst || isLast || (fitsPrev && fitsLast)) {
        parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 23) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="12" font-weight="600" fill="#111111">' + yr + '</text>');
        prevLabelX = x;
      }
    });

    if (reported.length > 1) {
      var area = "M" + sx(reported[0].year).toFixed(1) + "," + (mt + ph) + " " +
        reported.map(function (d) { return "L" + sx(d.year).toFixed(1) + "," + sy(d.value).toFixed(1); }).join(" ") +
        " L" + sx(reported[reported.length - 1].year).toFixed(1) + "," + (mt + ph) + " Z";
      parts.push('<path d="' + area + '" fill="#111111" fill-opacity="0.06"/>');
      var line = reported.map(function (d, i) { return (i ? "L" : "M") + sx(d.year).toFixed(1) + "," + sy(d.value).toFixed(1); }).join(" ");
      parts.push('<path d="' + line + '" fill="none" stroke="#111111" stroke-width="3.2"/>');
    }
    if (reported.length && planned.length) {
      var lastR = reported[reported.length - 1], firstP = planned[0];
      parts.push('<line x1="' + sx(lastR.year) + '" y1="' + sy(lastR.value) + '" x2="' + sx(firstP.year) + '" y2="' + sy(firstP.value) + '" stroke="#d62818" stroke-width="2.6" stroke-dasharray="6,4"/>');
    }
    reported.forEach(function (d, idx) {
      var cx = sx(d.year), cy = sy(d.value);
      var tip = d.year + " (" + t("reported_lbl") + "): " + fmtNum(d.value, 2) + " " + sample.unit;
      parts.push('<rect x="' + (cx - 4.5).toFixed(1) + '" y="' + (cy - 4.5).toFixed(1) + '" width="9" height="9" fill="#111111" stroke="#f2ece1" stroke-width="1.5" data-tip="' + esc(tip) + '"/>');
      if (idx === 0) {
        parts.push('<text x="' + cx.toFixed(1) + '" y="' + (cy - 11).toFixed(1) + '" text-anchor="start" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#111111">' + esc(fmtNum(d.value, 1)) + '</text>');
      } else if (idx === reported.length - 1) {
        parts.push('<text x="' + (cx - 10).toFixed(1) + '" y="' + (cy + 19).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#111111">' + d.year + ': ' + esc(fmtNum(d.value, 1)) + '</text>');
      }
    });
    planned.forEach(function (d) {
      var x = sx(d.year), y = sy(d.value);
      var tip = d.year + " (" + t("plan_lbl") + "): " + fmtNum(d.value, 2) + " " + sample.unit;
      parts.push('<polygon points="' + x + ',' + (y - 7.5) + ' ' + (x + 7.5) + ',' + y + ' ' + x + ',' + (y + 7.5) + ' ' + (x - 7.5) + ',' + y + '" fill="#d62818" stroke="#f2ece1" stroke-width="1.5" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (y - 13).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#d62818">1987 PLAN: ' + esc(fmtNum(d.value, 1)) + '</text>');
    });
    parts.push("</svg>");
    mountSvg("p1-stage", parts.join(""));

    document.getElementById("p1-note").textContent =
      "Border scope: " + sample.border_scope + " · Source: Goskomstat USSR, Narodnoe khozyaistvo SSSR za 70 let (1987), via Istmat (" + sample.source_locator + ").";

    rCodeMap.p1 = 'library(svod)\nsubset(ussr_century, measure_en == "' + sample.measure_en + '")[, c("year", "basis", "value", "unit")]';
    rCodeMap.p1Cite = "Goskomstat USSR (1987), Narodnoe khozyaistvo SSSR za 70 let, via Svod v0.3.0 (ussr_century).";
    document.getElementById("p1-code").textContent = rCodeMap.p1;
  }

  // PLATE II: FIFTEEN UNION REPUBLICS (1979-1990)
  function renderPlate2() {
    var dsIds = Array.from(new Set(republics.map(function (r) { return r.dataset_id; })));
    if (dsIds.indexOf(state.repDataset) < 0) state.repDataset = dsIds[0];
    document.getElementById("sel-rep-ds").innerHTML = dsIds.map(function (id) {
      return '<option value="' + esc(id) + '"' + (id === state.repDataset ? " selected" : "") + '>' + esc(id) + '</option>';
    }).join("");

    var sub = republics.filter(function (r) { return r.dataset_id === state.repDataset && r.entity_level === "republic" && r.value != null; });
    var periods = Array.from(new Set(sub.map(function (r) { return r.period; }))).sort();
    var latestP = periods[periods.length - 1];
    var rows = sub.filter(function (r) { return r.period === latestP; }).sort(function (a, b) { return b.value - a.value; });
    var unit = rows[0] ? rows[0].unit : "";
    var sumRep = rows.reduce(function (a, r) { return a + r.value; }, 0);

    document.getElementById("p2-chart-title").textContent = state.repDataset + " · " + latestP;
    document.getElementById("p2-unit").textContent = unit;
    document.getElementById("p2-stat").innerHTML =
      '<span class="big-num">' + fmtNum(sumRep, 1) + '</span>' +
      '<span class="big-desc">Sum across 15 constituent republics (' + esc(unit) + ') · union row excluded</span>';

    var W = 820, barH = 22, gap = 8, ml = 165, mr = 86, mt = 8, mb = 16;
    var H = mt + mb + rows.length * (barH + gap);
    var maxV = Math.max.apply(null, rows.map(function (r) { return r.value; })) || 1;
    var pw = W - ml - mr;

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Fifteen USSR union republics">'];
    rows.forEach(function (r, idx) {
      var y = mt + idx * (barH + gap);
      var w = Math.max(4, (r.value / maxV) * pw);
      var lbl = state.lang === "ru" ? r.name_ru : r.name_en;
      var tip = lbl + " (" + r.period + "): " + fmtNum(r.value, 1) + " " + unit;
      var fill = idx === 0 ? "#d62818" : (idx < 3 ? "#f2ece1" : "#9c9488");
      parts.push('<text x="' + (ml - 12) + '" y="' + (y + 15) + '" text-anchor="end" font-family="IBM Plex Sans,sans-serif" font-weight="500" font-size="13" fill="#f2ece1">' + esc(lbl) + '</text>');
      parts.push('<rect x="' + ml + '" y="' + y + '" width="' + w.toFixed(1) + '" height="' + barH + '" fill="' + fill + '" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + (ml + w + 8).toFixed(1) + '" y="' + (y + 15) + '" font-family="IBM Plex Mono,monospace" font-size="12" font-weight="500" fill="#f2ece1">' + esc(fmtNum(r.value, 1)) + '</text>');
    });
    parts.push("</svg>");
    mountSvg("p2-stage", parts.join(""));

    document.getElementById("p2-note").textContent = "Source: Goskomstat USSR 1989/1990 statistical yearbooks, via Svod v0.3.0 (ussr_republics).";
    rCodeMap.p2 = 'library(svod)\nsubset(ussr_republics, dataset_id == "' + state.repDataset + '" & entity_level == "republic" & period == "' + latestP + '")';
    document.getElementById("p2-code").textContent = rCodeMap.p2;
  }

  // PLATE III: POST-SOVIET TRANSITION (1990-2025)
  var TRANS_INDS = [
    { key: "life_expectancy", en: "Life expectancy at birth (years)", ru: "Ожидаемая продолжительность жизни (лет)" },
    { key: "gdp_per_capita_maddison", en: "GDP per capita (Maddison, 2011 int-$)", ru: "ВВП на душу населения (Maddison, 2011 $)" },
    { key: "gdp_per_capita_wdi_const", en: "GDP per capita (WDI, const 2015 USD)", ru: "ВВП на душу населения (WDI, 2015 USD)" },
    { key: "fertility_rate", en: "Total fertility rate (births / woman)", ru: "Суммарный коэффициент рождаемости" },
    { key: "infant_mortality", en: "Infant mortality (per 1,000 births)", ru: "Младенческая смертность (на 1000)" },
    { key: "urban_pct", en: "Urban population share (%)", ru: "Доля городского населения (%)" }
  ];

  function initTransitionControls() {
    document.getElementById("sel-trans-ind").innerHTML = TRANS_INDS.map(function (x) {
      return '<option value="' + x.key + '"' + (x.key === state.transInd ? " selected" : "") + '>' + esc(state.lang === "ru" ? x.ru : x.en) + '</option>';
    }).join("");

    var allCountries = [];
    var seen = {};
    transition.forEach(function (r) {
      if (!seen[r.iso3]) { seen[r.iso3] = true; allCountries.push(r.iso3); }
    });
    allCountries.sort();
    var box = document.getElementById("trans-countries");
    box.innerHTML = allCountries.map(function (iso) {
      var ch = state.transCountries.indexOf(iso) >= 0;
      return '<label class="country-chip"><input type="checkbox" class="chk-iso" value="' + iso + '"' + (ch ? " checked" : "") + '>' + iso + '</label>';
    }).join("");
    box.querySelectorAll(".chk-iso").forEach(function (el) {
      el.addEventListener("change", function () {
        var picked = [];
        box.querySelectorAll(".chk-iso:checked").forEach(function (c) { picked.push(c.value); });
        state.transCountries = picked.length ? picked : ["RUS"];
        renderPlate3();
      });
    });
  }

  function renderPlate3() {
    var indObj = TRANS_INDS.filter(function (x) { return x.key === state.transInd; })[0] || TRANS_INDS[0];
    document.getElementById("p3-chart-title").textContent = state.lang === "ru" ? indObj.ru : indObj.en;
    document.getElementById("p3-unit").textContent = state.transIndex ? "INDEX 1990 = 100" : "LEVELS · 1990–2025";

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
        return { year: r.year, val: state.transIndex && base90 ? (100 * raw / base90) : raw, raw: raw, country: r.country };
      });
      return { iso: iso, color: SERIES_COLORS[idx % SERIES_COLORS.length], pts: pts };
    }).filter(function (s) { return s.pts.length > 0; });

    document.getElementById("p3-legend").innerHTML = seriesList.map(function (s) {
      return '<span><i class="swatch" style="background:' + s.color + '"></i>' + esc(s.iso) + '</span>';
    }).join("");

    var allPts = [];
    seriesList.forEach(function (s) { allPts = allPts.concat(s.pts); });
    var W = 820, H = 380, ml = 62, mr = 54, mt = 20, mb = 40;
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
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#cdc5b5"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#46423b">' + esc(fmtNum(gyVal, 1)) + '</text>');
    }
    if (1991 >= minX && 1991 <= maxX) {
      var x91 = sx(1991);
      parts.push('<line x1="' + x91 + '" y1="' + mt + '" x2="' + x91 + '" y2="' + (mt + ph) + '" stroke="#d62818" stroke-width="1.5" stroke-dasharray="4,3"/>');
      parts.push('<text x="' + (x91 + 5) + '" y="' + (mt + 12) + '" font-family="IBM Plex Mono,monospace" font-size="10.5" fill="#d62818">1991</text>');
    }
    if (state.transIndex && minY <= 100 && maxY >= 100) {
      parts.push('<line x1="' + ml + '" y1="' + sy(100) + '" x2="' + (W - mr) + '" y2="' + sy(100) + '" stroke="#111111" stroke-width="1.5" stroke-dasharray="5,4"/>');
    }
    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#111111" stroke-width="2.5"/>');
    for (var yr = 1990; yr <= 2025; yr += 5) {
      if (yr >= minX && yr <= maxX) {
        parts.push('<text x="' + sx(yr) + '" y="' + (mt + ph + 22) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#111111">' + yr + '</text>');
      }
    }
    seriesList.forEach(function (s) {
      var dPath = s.pts.map(function (p, i) { return (i ? "L" : "M") + sx(p.year).toFixed(1) + "," + sy(p.val).toFixed(1); }).join(" ");
      parts.push('<path d="' + dPath + '" fill="none" stroke="' + s.color + '" stroke-width="' + (s.iso === "RUS" ? "3.2" : "2.2") + '"/>');
      var last = s.pts[s.pts.length - 1];
      parts.push('<text x="' + (sx(last.year) + 6).toFixed(1) + '" y="' + (sy(last.val) + 4).toFixed(1) + '" font-family="Oswald,sans-serif" font-size="13" font-weight="700" fill="' + s.color + '">' + esc(s.iso) + '</text>');
      s.pts.forEach(function (p) {
        var tip = p.country + " (" + p.year + "): " + fmtNum(p.val, 1) + (state.transIndex ? " [raw " + fmtNum(p.raw, 1) + "]" : "");
        parts.push('<circle cx="' + sx(p.year).toFixed(1) + '" cy="' + sy(p.val).toFixed(1) + '" r="4" fill="' + s.color + '" opacity="0.01" data-tip="' + esc(tip) + '"/>');
      });
    });
    parts.push("</svg>");
    mountSvg("p3-stage", parts.join(""));

    document.getElementById("p3-note").textContent = "Source: World Bank WDI (CC BY 4.0) & Maddison Project Database 2023 (CC BY 4.0), via Svod v0.3.0 (post_soviet_transition).";
    rCodeMap.p3 = 'library(svod)\nsubset(post_soviet_transition, iso3 %in% c("' + state.transCountries.join('", "') + '"))[, c("iso3", "year", "' + state.transInd + '")]';
    document.getElementById("p3-code").textContent = rCodeMap.p3;
  }

  // PLATE IV: RUSSIAN REGIONS & THE MATRYOSHKA TRAP (2001-2024)
  var REG_INDS = [
    { key: "grp_million_rub", en: "Gross Regional Product (million RUB)", ru: "ВРП (млн руб.)", summable: true },
    { key: "population_thousands", en: "Population (thousands)", ru: "Численность населения (тыс. чел.)", summable: true },
    { key: "grp_per_capita_rub", en: "GRP per capita (RUB)", ru: "ВРП на душу населения (руб.)", summable: false },
    { key: "avg_monthly_wage_rub", en: "Average monthly wage (RUB)", ru: "Среднемесячная зарплата (руб.)", summable: false },
    { key: "life_expectancy_total", en: "Life expectancy, total (years)", ru: "Ожидаемая продолжительность жизни (лет)", summable: false },
    { key: "unemployment_pct", en: "Unemployment rate (%)", ru: "Уровень безработицы (%)", summable: false },
    { key: "poverty_pct", en: "Poverty rate (%)", ru: "Уровень бедности (%)", summable: false }
  ];

  function renderPlate4() {
    var indObj = REG_INDS.filter(function (x) { return x.key === state.regInd; })[0] || REG_INDS[0];
    document.getElementById("sel-reg-ind").innerHTML = REG_INDS.map(function (x) {
      return '<option value="' + x.key + '"' + (x.key === state.regInd ? " selected" : "") + '>' + esc(state.lang === "ru" ? x.ru : x.en) + '</option>';
    }).join("");

    var years = Array.from(new Set(regions.filter(function (r) { return r[state.regInd] != null; }).map(function (r) { return r.year; }))).sort(function (a, b) { return b - a; });
    if (years.indexOf(state.regYear) < 0) state.regYear = years[0];
    document.getElementById("sel-reg-yr").innerHTML = years.map(function (y) {
      return '<option value="' + y + '"' + (y === state.regYear ? " selected" : "") + '>' + y + '</option>';
    }).join("");

    var rawYear = regions.filter(function (r) { return r.year === state.regYear && r[state.regInd] != null; });
    var shown = state.regDedupe ? rawYear.filter(function (r) { return !r.is_nested_parent; }) : rawYear.slice();
    shown.sort(function (a, b) { return b[state.regInd] - a[state.regInd]; });
    var top18 = shown.slice(0, 18);

    document.getElementById("p4-chart-title").textContent = (state.lang === "ru" ? indObj.ru : indObj.en) + " · " + state.regYear;
    document.getElementById("p4-unit").textContent = shown.length + " SUBJECTS ACTIVE";

    var statEl = document.getElementById("p4-stat");
    if (indObj.summable) {
      var sumRaw = rawYear.reduce(function (a, r) { return a + r[state.regInd]; }, 0);
      var sumClean = rawYear.filter(function (r) { return !r.is_nested_parent; }).reduce(function (a, r) { return a + r[state.regInd]; }, 0);
      var delta = sumRaw - sumClean;
      statEl.className = "plate-callout-stat" + (state.regDedupe ? "" : " alert");
      statEl.innerHTML = state.regDedupe
        ? '<span class="big-num">' + fmtNum(sumClean, 1) + '</span><span class="big-desc">DEDUPED NATIONAL SUM · prevented +' + fmtNum(delta, 1) + ' nested double-counting</span>'
        : '<span class="big-num">+' + fmtNum(delta, 1) + ' PHANTOM</span><span class="big-desc">WARNING: raw sum (' + fmtNum(sumRaw, 1) + ') double-counts Tyumen &amp; Arkhangelsk parents</span>';
    } else {
      statEl.className = "plate-callout-stat";
      statEl.innerHTML = '<span class="big-num">' + fmtNum(top18[0] ? top18[0][state.regInd] : 0, 1) + '</span><span class="big-desc">Highest subject (' + esc(top18[0] ? top18[0].territory_ru : "") + ')</span>';
    }

    var W = 820, barH = 19, gap = 6, ml = 235, mr = 94, mt = 8, mb = 14;
    var H = mt + mb + top18.length * (barH + gap);
    var maxV = Math.max.apply(null, top18.map(function (r) { return r[state.regInd]; })) || 1;
    var pw = W - ml - mr;

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian Regions top 18">'];
    top18.forEach(function (r, idx) {
      var y = mt + idx * (barH + gap);
      var val = r[state.regInd];
      var w = Math.max(3, (val / maxV) * pw);
      var fill = r.is_nested_parent ? "#b8180e" : "#0d0d0d";
      var label = r.territory_ru.length > 32 ? r.territory_ru.slice(0, 31) + "\u2026" : r.territory_ru;
      var tip = r.territory_ru + " (OKTMO " + r.oktmo + "): " + fmtNum(val, 1) + (r.is_nested_parent ? " [NESTED PARENT — DOUBLE-COUNTED]" : "");
      parts.push('<text x="' + (ml - 10) + '" y="' + (y + 13.5) + '" text-anchor="end" font-family="IBM Plex Sans,sans-serif" font-weight="' + (r.is_nested_parent ? "600" : "400") + '" font-size="12" fill="' + fill + '">' + esc(label) + '</text>');
      parts.push('<rect x="' + ml + '" y="' + y + '" width="' + w.toFixed(1) + '" height="' + barH + '" fill="' + fill + '" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + (ml + w + 7).toFixed(1) + '" y="' + (y + 13.5) + '" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="' + fill + '">' + esc(fmtNum(val, 1)) + '</text>');
    });
    parts.push("</svg>");
    mountSvg("p4-stage", parts.join(""));

    document.getElementById("p4-note").textContent = "Source: Rosstat via To Be Precise (CC BY 4.0), Svod v0.3.0 (russia_regions_core). Vermilion bars mark nested parent oblasts when deduplication is off.";
    rCodeMap.p4 = 'library(svod)\nr <- subset(russia_regions_core, year == ' + state.regYear + ')\n' +
      (state.regDedupe ? 'r <- svod_dedupe_regions(r, nested = "exclude_parents")\n' : '') +
      'head(r[order(-r$' + state.regInd + '), c("oktmo", "territory_ru", "' + state.regInd + '")], 18)';
    document.getElementById("p4-code").textContent = rCodeMap.p4;
  }

  // PLATE V: RUSSIAN FEDERAL ELECTIONS (2000-2024)
  function renderPlate5() {
    var filtered = elections.filter(function (r) {
      if (state.elecType !== "all" && r.election_type !== state.elecType) return false;
      if (!state.elecOnline && r.voting_mode === "online_aggregate") return false;
      return true;
    });
    var groups = {};
    filtered.forEach(function (r) {
      var k = r.year + "|" + r.election_type + "|" + r.voting_mode;
      if (!groups[k]) {
        groups[k] = { year: r.year, type: r.election_type, mode: r.voting_mode, source: r.source_id, regions: 0, precincts: 0, reg: 0, cast: 0, leader: 0 };
      }
      var g = groups[k];
      g.regions += 1; g.precincts += (r.precincts || 0); g.reg += (r.registered_voters || 0);
      g.cast += (r.ballots_cast || 0); g.leader += (r.leader_votes || 0);
    });
    var rows = Object.keys(groups).map(function (k) {
      var g = groups[k];
      g.turnout = g.reg > 0 ? (100 * g.cast / g.reg) : null;
      g.leaderPct = g.cast > 0 ? (100 * g.leader / g.cast) : null;
      return g;
    }).sort(function (a, b) { return a.year - b.year || a.mode.localeCompare(b.mode); });

    document.getElementById("p5-chart-title").textContent = state.lang === "ru" ? "Явка и доля лидера (УИК)" : "Turnout & Leading Share (Precinct Totals)";
    document.getElementById("p5-unit").textContent = rows.length + " CONTEST SLICES";
    document.getElementById("p5-legend").innerHTML =
      '<span><i class="swatch" style="background:#f2ece1"></i>Turnout % (cast / registered)</span>' +
      '<span><i class="swatch" style="background:#d62818"></i>Leading candidate / party share %</span>';

    var offRows = rows.filter(function (r) { return r.mode === "offline_precincts"; });
    var W = 820, H = 310, ml = 50, mr = 24, mt = 18, mb = 44;
    var pw = W - ml - mr, ph = H - mt - mb;
    var sx = function (i) { return ml + (offRows.length > 1 ? (i / (offRows.length - 1)) * pw : pw / 2); };
    var sy = function (y) { return mt + ph - (y / 100) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian Federal Elections 2000 to 2024">'];
    [0, 25, 50, 75, 100].forEach(function (v) {
      var gy = sy(v);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#2c2a27"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11" fill="#b4ada0">' + v + '%</text>');
    });
    if (offRows.length > 1) {
      var pT = offRows.map(function (r, i) { return (i ? "L" : "M") + sx(i).toFixed(1) + "," + sy(r.turnout).toFixed(1); }).join(" ");
      var pL = offRows.map(function (r, i) { return (i ? "L" : "M") + sx(i).toFixed(1) + "," + sy(r.leaderPct).toFixed(1); }).join(" ");
      parts.push('<path d="' + pT + '" fill="none" stroke="#f2ece1" stroke-width="2.6"/>');
      parts.push('<path d="' + pL + '" fill="none" stroke="#d62818" stroke-width="3"/>');
    }
    offRows.forEach(function (r, i) {
      var x = sx(i);
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 18) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#f2ece1">' + r.year + '</text>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 33) + '" text-anchor="middle" font-family="Oswald,sans-serif" font-size="10.5" letter-spacing="0.06em" fill="#b4ada0">' + (r.type === "presidential" ? "PRES" : "DUMA") + '</text>');
      var tipT = r.year + " " + r.type + " (" + r.source + ") — Turnout: " + fmtNum(r.turnout, 1) + "% | Cast: " + fmtNum(r.cast, 0);
      var tipL = r.year + " " + r.type + " (" + r.source + ") — Leader share: " + fmtNum(r.leaderPct, 1) + "%";
      parts.push('<rect x="' + (x - 4).toFixed(1) + '" y="' + (sy(r.turnout) - 4).toFixed(1) + '" width="8" height="8" fill="#f2ece1" data-tip="' + esc(tipT) + '"/>');
      parts.push('<rect x="' + (x - 4.5).toFixed(1) + '" y="' + (sy(r.leaderPct) - 4.5).toFixed(1) + '" width="9" height="9" fill="#d62818" data-tip="' + esc(tipL) + '"/>');
    });
    parts.push("</svg>");
    mountSvg("p5-stage", parts.join(""));

    document.getElementById("p5-table").innerHTML =
      '<table><thead><tr><th>Year</th><th>Type</th><th>Mode</th><th>Source</th><th class="num">Precincts</th><th class="num">Ballots Cast</th><th class="num">Turnout</th><th class="num">Leader</th></tr></thead><tbody>' +
      rows.map(function (r) {
        return '<tr><td class="mono"><strong>' + r.year + '</strong></td><td>' + esc(r.type) + '</td><td class="mono">' + esc(r.mode) + '</td>' +
          '<td class="mono">' + (r.source === "S19" ? '<span class="stamp">S19</span>' : esc(r.source)) + '</td>' +
          '<td class="num">' + fmtNum(r.precincts, 0) + '</td><td class="num">' + fmtNum(r.cast, 0) + '</td>' +
          '<td class="num">' + fmtNum(r.turnout, 1) + '%</td><td class="num">' + fmtNum(r.leaderPct, 1) + '%</td></tr>';
      }).join("") + '</tbody></table>';

    document.getElementById("p5-note").textContent = "Source: Tarasenko, Bogatyrev & Savin (2026) RED (S18, CC BY 4.0) + Kobak, Shpilkin & Pshenichnikov (S19, 2004 & 2021).";
    rCodeMap.p5 = 'library(svod)\naggregate(cbind(registered_voters, ballots_cast) ~ year + election_type + voting_mode, data = russia_elections, sum)';
    document.getElementById("p5-code").textContent = rCodeMap.p5;
  }

  // ACT III: ERRATA TABLE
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
    document.getElementById("err-count").textContent = list.length + " / " + D.errata.length + " ERRATA";
    document.getElementById("err-table-wrap").innerHTML =
      '<table><thead><tr><th>ID</th><th>Dataset</th><th>Territory / Scope</th><th>Kind</th><th>Printed / Raw</th><th>Verified Reconciliation</th><th>Evidence</th></tr></thead><tbody>' +
      list.map(function (e) {
        return '<tr><td class="mono"><strong>' + esc(e.erratum_id) + '</strong></td>' +
          '<td class="mono">' + esc(e.dataset_id) + '</td><td>' + esc(e.territory) + '</td>' +
          '<td><span class="stamp">' + esc(e.kind) + '</span></td>' +
          '<td class="mono">' + esc(e.printed_or_raw) + '</td><td>' + esc(e.reconciled_or_note) + '</td>' +
          '<td class="mono">' + esc(e.source_evidence) + '</td></tr>';
      }).join("") + '</tbody></table>';
  }

  // ACT IV: CATALOG & 3,135 REGIONAL INDICATORS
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
      document.getElementById("cat-count").textContent = list.length + " / " + D.catalog.length + " DATASETS SHOWN";
      var base = D.meta.release_base;
      document.getElementById("cat-table-wrap").innerHTML =
        '<table><thead><tr><th>Dataset ID</th><th>Title</th><th>Collection</th><th>Period</th><th class="num">Rows</th><th>License</th><th>Access</th></tr></thead><tbody>' +
        list.map(function (c) {
          var cmd = 'svod_get("' + c.dataset_id + '")';
          var dl = base + "/" + encodeURIComponent(c.asset_csv_gz);
          return '<tr><td class="mono"><strong>' + esc(c.dataset_id) + '</strong></td>' +
            '<td>' + esc(c.title) + '</td><td class="mono">' + esc(c.library) + '</td><td class="mono">' + esc(c.period) + '</td>' +
            '<td class="num">' + fmtNum(c.rows, 0) + '</td>' +
            '<td><span class="stamp stamp-dark">' + esc(c.license_bucket) + '</span></td>' +
            '<td style="white-space:nowrap">' +
              '<button type="button" class="btn-flat" data-copy-raw="' + esc(cmd) + '">svod_get()</button> ' +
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
        mlist.length + " / " + D.measures.length + " INDICATORS MATCHED" + (mlist.length > 200 ? " (SHOWING FIRST 200)" : "");
      document.getElementById("cat-table-wrap").innerHTML =
        '<table><thead><tr><th>Code</th><th>Dataset</th><th>Indicator (RU)</th><th>Unit</th><th class="num">Reported</th><th>Last Yr</th><th>R</th></tr></thead><tbody>' +
        cap.map(function (m) {
          var cmd = 'svod_get("' + m[0] + '", indicator = "' + m[1] + '")';
          return '<tr><td class="mono"><strong>' + esc(m[1]) + '</strong></td><td class="mono">' + esc(m[0]) + '</td>' +
            '<td>' + esc(m[2]) + '</td><td class="mono">' + esc(m[3]) + '</td>' +
            '<td class="num">' + fmtNum(m[5], 0) + '</td><td class="mono">' + esc(m[6]) + '</td>' +
            '<td><button type="button" class="btn-flat" data-copy-raw="' + esc(cmd) + '">Copy</button></td></tr>';
        }).join("") + '</tbody></table>';
    }
  }

  // ACT V: BUNDLED DATASETS TABLE
  function renderBundled() {
    var bundled = [
      ["ussr_century", "1913–1987", century.length, "36 long-run Soviet macro indicators; realized observations strictly separated from 1987 plan targets."],
      ["ussr_republics", "1979–1990", republics.length, "15 Soviet union republics + union totals across censuses and economic accounts."],
      ["post_soviet_transition", "1990–2025", transition.length, "21 post-Soviet & comparator states (World Bank WDI + Maddison Project 2023)."],
      ["russia_regions_core", "2001–2024", regions.length, "87 Russian federal subjects across 9 indicators with nested Tyumen/Arkhangelsk flags."],
      ["russia_elections", "2000–2024", elections.length, "All 11 national contests (>1.045M precincts) with offline vs online voting separated."],
      ["svod_regions_dict", "1922–2025", geoDict.length, "109-row Cyrillic/English/OKTMO/OKATO/ISO/Soviet geography crosswalk."]
    ];
    document.getElementById("bundled-table-wrap").innerHTML =
      '<table><thead><tr><th>Object</th><th>Period</th><th class="num">Rows</th><th>Scope</th></tr></thead><tbody>' +
      bundled.map(function (b) {
        return '<tr><td class="mono"><strong>' + b[0] + '</strong></td><td class="mono">' + b[1] + '</td><td class="num">' + fmtNum(b[2], 0) + '</td><td>' + esc(b[3]) + '</td></tr>';
      }).join("") + '</tbody></table>';
  }

  function applyLang() {
    document.documentElement.lang = state.lang;
    document.getElementById("lang-toggle").textContent = state.lang === "en" ? "RU" : "EN";
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    renderCover();
    renderPlate1();
    renderPlate2();
    initTransitionControls();
    renderPlate3();
    renderPlate4();
    renderPlate5();
    renderErrata();
    renderCatalog();
    renderBundled();
  }

  // Event bindings
  document.getElementById("lang-toggle").addEventListener("click", function () {
    state.lang = state.lang === "en" ? "ru" : "en";
    applyLang();
  });
  document.getElementById("sel-century").addEventListener("change", function (e) { state.centuryMeasure = e.target.value; renderPlate1(); });
  document.getElementById("sel-rep-ds").addEventListener("change", function (e) { state.repDataset = e.target.value; renderPlate2(); });
  document.getElementById("sel-trans-ind").addEventListener("change", function (e) { state.transInd = e.target.value; renderPlate3(); });
  document.getElementById("chk-trans-idx").addEventListener("change", function (e) { state.transIndex = e.target.checked; renderPlate3(); });
  document.getElementById("sel-reg-ind").addEventListener("change", function (e) { state.regInd = e.target.value; renderPlate4(); });
  document.getElementById("sel-reg-yr").addEventListener("change", function (e) { state.regYear = Number(e.target.value); renderPlate4(); });
  document.getElementById("chk-reg-dedupe").addEventListener("change", function (e) { state.regDedupe = e.target.checked; renderPlate4(); });
  document.getElementById("sel-elec-type").addEventListener("change", function (e) { state.elecType = e.target.value; renderPlate5(); });
  document.getElementById("chk-elec-on").addEventListener("change", function (e) { state.elecOnline = e.target.checked; renderPlate5(); });

  document.getElementById("p1-copy-r").addEventListener("click", function (e) { copyText(rCodeMap.p1, e.currentTarget); });
  document.getElementById("p1-copy-cite").addEventListener("click", function (e) { copyText(rCodeMap.p1Cite, e.currentTarget); });
  document.getElementById("p2-copy-r").addEventListener("click", function (e) { copyText(rCodeMap.p2, e.currentTarget); });
  document.getElementById("p3-copy-r").addEventListener("click", function (e) { copyText(rCodeMap.p3, e.currentTarget); });
  document.getElementById("p4-copy-r").addEventListener("click", function (e) { copyText(rCodeMap.p4, e.currentTarget); });
  document.getElementById("p5-copy-r").addEventListener("click", function (e) { copyText(rCodeMap.p5, e.currentTarget); });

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
  initErrataFilters();
  initCatalogFilters();
  applyLang();
})();
