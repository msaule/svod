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

  // Build Russian -> English region name & Federal District lookup from svod_regions_dict
  var geoByRu = {};
  var geoByOktmo = {};
  geoDict.forEach(function (g) {
    if (g.name_ru) geoByRu[g.name_ru.toLowerCase().trim()] = g;
    if (g.oktmo && !geoByOktmo[g.oktmo]) geoByOktmo[g.oktmo] = g;
    if (g.aliases) {
      g.aliases.split("|").forEach(function (a) {
        var k = a.toLowerCase().trim();
        if (k && !geoByRu[k]) geoByRu[k] = g;
      });
    }
  });

  function regionMeta(r) {
    var k = (r.territory_ru || "").toLowerCase().trim();
    var hit = geoByRu[k] || geoByOktmo[r.oktmo] || null;
    var en = hit ? hit.name_en : r.territory_ru;
    // Shorten verbose English names cleanly for scatter labels
    en = en.replace(/^Republic of /, "")
           .replace(/ Autonomous Okrug.*$/, " AO")
           .replace(/ Oblast \(excl\. .*\)$/, " (core)")
           .replace(/ Oblast$/, "")
           .replace(/ Krai$/, "");
    var fd = hit ? (hit.federal_district || "Other") : "Other";
    return { en: en, ru: r.territory_ru, fd: fd };
  }

  // Heckbert / D3-style clean rounded axis ticks (never 1,423.6!)
  function niceScale(minVal, maxVal, targetCount) {
    targetCount = targetCount || 5;
    if (minVal === maxVal) { minVal -= 1; maxVal += 1; }
    var range = maxVal - minVal;
    var roughStep = range / Math.max(1, targetCount - 1);
    var pow10 = Math.pow(10, Math.floor(Math.log10(roughStep)));
    var norm = roughStep / pow10;
    var stepNorm = norm <= 1.2 ? 1 : (norm <= 2.2 ? 2 : (norm <= 3 ? 2.5 : (norm <= 6 ? 5 : 10)));
    var step = stepNorm * pow10;
    var niceMin = Math.floor(minVal / step) * step;
    var niceMax = Math.ceil(maxVal / step) * step;
    var ticks = [];
    for (var v = niceMin; v <= niceMax + step * 0.001; v += step) {
      ticks.push(Math.round(v * 1e6) / 1e6);
    }
    return { min: niceMin, max: niceMax, step: step, ticks: ticks };
  }

  function compactNum(n) {
    var a = Math.abs(n);
    if (a >= 1e6) return (n / 1e6).toFixed(a >= 1e7 ? 0 : 1).replace(/\.0$/, "") + "M";
    if (a >= 1e4) return (n / 1e3).toFixed(0) + "k";
    return fmtNum(n, a < 10 ? 1 : 0);
  }

  var SERIES_COLORS = ["#b8180e", "#0d0d0d", "#b57600", "#0e6b6b", "#5c347a", "#1f6b36", "#8c341d", "#2c5282"];

  var I18N = {
    en: {
      nav_century: "I. Plans vs Reality",
      nav_republics: "II. 15 Republics",
      nav_transition: "III. After 1991",
      nav_regions: "IV. 85 Regions",
      nav_elections: "V. Elections",
      nav_errata: "Receipts",
      nav_catalog: "All 145 Tables",
      nav_analyses: "Sample Analyses",
      nav_r: "Use in R",
      an_title: "What You Can Actually Research Here",
      an_sub: "Not just clean spreadsheets—145 linked tables spanning WWII demographics, wartime central banking, COMECON-to-China trade, 2,263 shrinking towns, and 1.045M election precincts. Click any finding below to open the full chart and 40-line R script.",
      an_4_h: "The WWII Scar in Soviet Gender Ratios",
      an_4_p: "Men per 100 women in 1959 Estonia, Ukraine, and RSFSR (−12.7M male deficit) vs. Central Asia, and why the scar still showed in 1987.",
      an_5_h: "Every Russian Monetary Crisis (2005–2026)",
      an_5_p: "263 consecutive months of CBR key rates and USD/RUB across 2008, 2014, 2020, Feb 2022, and the 2024–2026 rate era.",
      an_6_h: "Who Moscow Actually Traded With",
      an_6_p: "In 1989 East Germany and Cuba beat China; by 2021 China hit $141.4B (18.0% of Russian trade)—more than 2× Germany.",
      an_1_h: "The 17-Trillion-Ruble Ghost & Rosstat Revisions",
      an_1_p: "How raw Rosstat GRP double-counts Siberia by +10.96%, plus 84 quiet V1→V2 revisions (+404B RUB in Moscow alone).",
      an_2_h: "From 1980s Boom to Municipal Decline",
      an_2_p: "Central Asia's 37.9% share of Soviet growth, Russia's 21-year recovery to 1990 life expectancy, and 2,263 municipalities.",
      an_3_h: "Quadrupled Spread & Online Voting (DEG)",
      an_3_p: "Regional turnout IQR quadrupled from 2000 to 2021, while remote online ballots logged 92–95% turnout vs. 51–75% on paper.",
      hero_line1: "SVOD",
      hero_lede: "Soviet and Russian stats are a mess. Yearbooks mixed real output with 5-year wishful thinking, Rosstat double-counts Siberia twice, and someone in Moscow literally printed 96 million instead of 98 million in 1991. Svod fixes the plumbing, keeps the receipts, and loads 145 tables in one line of R.",
      cover_plate_h: "What Ships Inside the Package",
      copy: "Copy",
      copied: "Copied",
      copy_r: "Copy R Code",
      copy_cite: "Copy Citation",
      show_r: "See the R code",
      p1_num: "Plate I · Narhoz za 70 let",
      p1_title: "Real Numbers vs. 5-Year Wishes",
      p1_copy: "Goskomstat loved dropping 1987 plan targets right next to actual historical output in the exact same column. Here the solid black line is what actually happened and the red diamond is what Moscow hoped for. We split them cleanly so you never accidentally plot propaganda as GDP.",
      lbl_measure_36: "Pick any of 36 Soviet series",
      p2_num: "Plate II · 1979 vs 1989 Census",
      p2_title: "Who Was Actually Growing",
      p2_copy: "People talk about the late USSR like it was one stagnant block. Look at the last two Soviet censuses instead: Tajikistan grew 34% in a single decade and Uzbekistan jumped 29%, while Ukraine and Russia were already stalling out. Switch series to compare population, output, or trade.",
      lbl_series: "Pick a republic dataset",
      p3_num: "Plate III · WDI + Maddison",
      p3_title: "After 1991, Paths Split Fast",
      p3_copy: "The collapse didn't hit everyone the same way. Move your mouse across the chart to compare every country year by year, or flip on 1990 = 100 to watch Estonia and Poland take off while Russian life expectancy plunges through 1994.",
      lbl_indicator: "Metric",
      index_1990: "Rebase every country to 1990 = 100",
      lbl_countries: "Throw countries onto the chart (21 total)",
      p4_num: "Plate IV · Clean 85-Region Panel",
      p4_title: "One Country, Three Economies",
      p4_copy: "Russia isn't one economy. It's Moscow, a handful of Arctic oil and gas okrugs with sky-high GRP per capita, and 80 other regions living in a different decade. And yes: we already stripped Rosstat's duplicate Tyumen and Arkhangelsk parent rows out of the base dataset so your totals won't be off by 17 trillion rubles.",
      lbl_reg_view: "Chart view",
      lbl_year: "Year",
      p5_num: "Plate V · 1.045M Precinct Sheets",
      p5_title: "Eleven National Elections",
      p5_copy: "Every Russian presidential and Duma race since 2000, rolled up straight from over a million precinct protocols. Online voting (DEG) stays in its own bucket instead of muddying paper turnout. Bonus catch: the popular RED repo on GitHub silently cut off 2004 and 2021 mid-file, so we patched both from Kobak's complete files.",
      lbl_contest: "Filter races",
      show_online: "Show online remote voting (DEG) rows separately",
      err_title: "Receipts: Weird Stuff in the Sources",
      err_sub: "Most datasets quietly \"fix\" broken numbers behind your back. We don't. Every print typo, OCR glitch, OKTMO collision, and truncated upstream CSV we caught is logged here with the exact page or file proof.",
      case1_h: "The 1991 Typesetter Who Erased Two Million People",
      case1_p: "Open Goskomstat's 1990 yearbook to page 68: USSR rural population on Jan 1, 1991 reads 96,381 thousand instead of 98,381 thousand. A boldface \"8\" broke into a \"6\" across RSFSR (146,543 vs 148,543) and six other cells. We pulled the actual PDF scans of pages 67–73 to prove it wasn't OCR—it's in the 1991 Moscow ink.",
      case2_h: "ERR-ELEC-03: Two Election CSVs Cut Off Mid-Sentence",
      case2_p: "In the RED replication package on GitHub (commit ee9ead07), 2004.csv stops dead at 4.4 MiB and 2021.csv cuts off at literally 12.00 MiB mid-line. Instead of shipping half an election, we verified and swapped in the full untruncated S19 files (95,426 and 94,952 precincts) and tagged every row with its source.",
      lbl_err_kind: "What went wrong",
      lbl_dataset: "Dataset",
      cat_title: "All 145 Tables & 3,135 Codes",
      cat_sub: "Looking for Russian municipal births, 1991 Soviet pensions, BIS policy rates, or some obscure Rosstat code like Y477110005? Type it here, hit copy, paste it into R.",
      mode_datasets: "Tables (145)",
      mode_indicators: "Rosstat Codes (3,135)",
      lbl_search: "Search anything (EN / RU / code)",
      lbl_collection: "Collection",
      lbl_license: "License",
      rpkg_title: "Grab It in R",
      rpkg_sub: "Six clean datasets come baked straight into the package—no internet needed. Anything bigger pulls from GitHub Releases data-v0.3.0, checks its SHA-256 hash automatically, and caches locally so you only download it once.",
      r_install_h: "Install & Search Offline",
      r_fetch_h: "Pull Any of 145 Tables",
      r_geo_h: "Match Messy Region Names",
      r_panel_h: "8-Table Municipal Panel & Receipts",
      bundled_h: "Six Datasets Baked Into svod 0.3.0",
      footer_left: "SVOD v0.3.0 · MIT code · Original data licenses kept on every table",
      all: "All",
      reported_lbl: "Actual output",
      plan_lbl: "1987 Plan"
    },
    ru: {
      nav_century: "I. План и факт",
      nav_republics: "II. 15 республик",
      nav_transition: "III. После 1991",
      nav_regions: "IV. 85 регионов",
      nav_elections: "V. Выборы",
      nav_errata: "Улики",
      nav_catalog: "Все 145 таблиц",
      nav_analyses: "Примеры разборов",
      nav_r: "Код для R",
      an_title: "Что реально можно исследовать в Svod",
      an_sub: "Не просто чистые таблицы — 145 связанных датасетов про след войны в демографии, все кризисы рубля и ставки ЦБ, разворот торговли от СЭВ к Китаю, 2 263 муниципалитета и миллион участков. Нажмите на любую карточку, чтобы открыть график и готовый R-скрипт.",
      an_4_h: "Шрам войны в половом составе СССР",
      an_4_p: "78 мужчин на 100 женщин в 1959 году в Эстонии, на Украине и в РСФСР (минус 12,7 млн) против Центральной Азии.",
      an_5_h: "Все монетарные кризисы России (2005–2026)",
      an_5_p: "263 месяца ключевой ставки ЦБ и курса рубля подряд: 2008, 2014, 2020, февраль 2022 и 21% в 2024-м.",
      an_6_h: "С кем на самом деле торговала Москва",
      an_6_p: "В 1989 году ГДР и Куба обгоняли Китай; к 2021-му Китай вышел на $141,4 млрд (18,0% всего оборота России).",
      an_1_h: "17 трлн фантомного ВРП и пересмотры Росстата",
      an_1_p: "Как сырой ВРП завышает экономику на 10,96%, плюс 84 тихих пересмотра регионов между винтажами.",
      an_2_h: "От советского бума к убыли 91,3% районов",
      an_2_p: "Вклад Центральной Азии в рост СССР (37,9%), 21 год восстановления России и 2 263 муниципалитета.",
      an_3_h: "Разброс явки ×4 и онлайн-голосование (ДЭГ)",
      an_3_p: "Как региональный размах вырос вчетверо за 20 лет, и почему ДЭГ стабильно даёт 92–95% явки.",
      hero_line1: "СВОД",
      hero_lede: "С советской и российской статистикой вечно бардак. В ежегодниках СССР факт печатали в одной колонке с пятилетними мечтами, Росстат дважды считает Тюмень и ХМАО, а в московском издании 1991 года вообще потеряли два миллиона человек из-за типографской опечатки. Svod разбирает этот завал, хранит все доказательства и загружает 145 таблиц одной строкой в R.",
      cover_plate_h: "Что уже зашито в пакет",
      copy: "Скопировать",
      copied: "Готово",
      copy_r: "R-код",
      copy_cite: "Ссылка",
      show_r: "Показать код на R",
      p1_num: "Глава I · Нархоз за 70 лет",
      p1_title: "Факт против пятилетних планов",
      p1_copy: "Госкомстат обожал ставить план 1987 года в тот же столбец, что и реальный выпуск прошлых лет. Чёрная линия — что реально произвели, красный ромб — что планировали в Москве. Мы развели их по углам, чтобы план случайно не попал в ваши графики как факт.",
      lbl_measure_36: "Выбрать любой из 36 рядов",
      p2_num: "Глава II · Переписи 1979 и 1989",
      p2_title: "Кто на самом деле рос",
      p2_copy: "Поздний СССР часто представляют единым застойным монолитом. Посмотрите на две последние переписи: Таджикистан вырос на 34% за десять лет, Узбекистан — на 29%, а Украина и РСФСР уже почти стояли на месте. Можно переключить серию на промышленность или торговлю.",
      lbl_series: "Выбрать таблицу",
      p3_num: "Глава III · WDI и Maddison",
      p3_title: "После 1991 пути разошлись",
      p3_copy: "Девяностые ударили по всем очень по-разному. Ведите мышкой по графику, чтобы сравнить все страны в конкретном году, или включите базу 1990 = 100 — сразу видно, как Эстония и Польша ушли вперёд, пока в России обвалилась продолжительность жизни.",
      lbl_indicator: "Показатель",
      index_1990: "Привести все страны к 1990 = 100",
      lbl_countries: "Добавить страны на график (21 штука)",
      p4_num: "Глава IV · Чистая панель по 85 регионам",
      p4_title: "Одна страна, три экономики",
      p4_copy: "Россия — не единая экономика, а Москва, пара нефтегазовых северных округов и ещё 80 регионов с совсем другими цифрами. И да: мы заранее убрали из базовой таблицы дублирующиеся «матрёшки» Тюмени и Архангельска, чтобы сумма ВРП не улетала на 17 триллионов в потолок.",
      lbl_reg_view: "Вид графика",
      lbl_year: "Год",
      p5_num: "Глава V · 1,045 млн протоколов УИК",
      p5_title: "Одиннадцать федеральных выборов",
      p5_copy: "Все президентские и думские кампании с 2000 года, собранные прямо из миллиона участковых протоколов. Онлайн-голосование (ДЭГ) лежит отдельно и не смешивается с бумажными участками. Заодно мы поймали, что в базе RED на GitHub файлы 2004 и 2021 годов обрезаны посреди строки — заменили их на полные из архива Кобака.",
      lbl_contest: "Фильтр кампаний",
      show_online: "Показывать ДЭГ (онлайн) отдельной строкой",
      err_title: "Улики: что сломано в первоисточниках",
      err_sub: "Обычно авторы датасетов молча «подкручивают» странные цифры. Мы так не делаем. Каждая опечатка типографии, кривой OCR, конфликт ОКТМО и обрезанный CSV задокументированы здесь с номерами страниц и файлов.",
      case1_h: "Как наборщик в 1991 году стёр два миллиона человек",
      case1_p: "На 68-й странице «Нархоза-1990» сельское население СССР на 1 января 1991 года напечатано как 96 381 тыс. вместо 98 381 тыс. Полужирная «8» превратилась в «6» по всему развороту, включая РСФСР (146 543 вместо 148 543). Мы проверили живые сканы страниц 67–73 — это не OCR, а реальный брак московской типографии.",
      case2_h: "ERR-ELEC-03: два файла выборов оборвались на полуслове",
      case2_p: "В репозитории RED (коммит ee9ead07) файл 2004.csv обрывается на 4,4 МБ, а 2021.csv — ровно на 12,00 МБ прямо посреди строки. Вместо половины выборов мы подставили полные протоколы S19 (95 426 и 94 952 УИК) и явно пометили источник в каждой строке.",
      lbl_err_kind: "Тип проблемы",
      lbl_dataset: "Таблица",
      cat_title: "Все 145 таблиц и 3 135 кодов",
      cat_sub: "Нужна рождаемость по муниципалитетам, советские пенсии 1991 года, ключевая ставка BIS или странный код Росстата вроде Y477110005? Введите ниже, нажмите копировать и вставьте в R.",
      mode_datasets: "Таблицы (145)",
      mode_indicators: "Коды Росстата (3 135)",
      lbl_search: "Искать что угодно (EN / RU / код)",
      lbl_collection: "Раздел",
      lbl_license: "Лицензия",
      rpkg_title: "Открыть в R за секунду",
      rpkg_sub: "Шесть чистых датасетов уже внутри пакета — интернет не нужен. Остальные 145 таблиц сами скачиваются с GitHub Releases data-v0.3.0, проверяют SHA-256 и кэшируются на диск.",
      r_install_h: "Установка и офлайн-поиск",
      r_fetch_h: "Скачать любую из 145 таблиц",
      r_geo_h: "Свести кривые названия регионов",
      r_panel_h: "Муниципальная панель и улики",
      bundled_h: "Шесть датасетов прямо внутри svod 0.3.0",
      footer_left: "SVOD v0.3.0 · Код MIT · Оригинальные лицензии сохранены на каждой таблице",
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
    regView: "scatter_grp_le",
    regYear: 2023,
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
    if (!svg) return { stage: stage, svg: null, tip: tip };
    svg.querySelectorAll("[data-tip]").forEach(function (el) {
      el.addEventListener("mousemove", function (e) {
        var box = stage.getBoundingClientRect();
        tip.innerHTML = el.getAttribute("data-tip");
        tip.hidden = false;
        var left = e.clientX - box.left + 14;
        var top = e.clientY - box.top - 12;
        if (left + 270 > box.width) left = Math.max(6, left - 285);
        tip.style.left = left + "px";
        tip.style.top = Math.max(4, top) + "px";
      });
      el.addEventListener("mouseleave", function () { tip.hidden = true; });
    });
    return { stage: stage, svg: svg, tip: tip };
  }

  // Dataset -> indicator text haystack for catalog search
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
      { id: "ussr_century", label: ru ? "СССР: ВЕК" : "USSR CENTURY", a: 1913, b: 1987, color: "#f04a3a", tag: "1913–87", rows: "292 rows" },
      { id: "ussr_republics", label: ru ? "15 РЕСПУБЛИК" : "15 REPUBLICS", a: 1979, b: 1990, color: "#ffffff", tag: "79–90", rows: "480 rows" },
      { id: "post_soviet_transition", label: ru ? "21 СТРАНА" : "21 TRANSITION", a: 1990, b: 2025, color: "#d4941a", tag: "1990–2025", rows: "756 rows" },
      { id: "russia_regions_core", label: ru ? "85 РЕГИОНОВ" : "85 REGIONS", a: 2001, b: 2024, color: "#f04a3a", tag: "2001–24", rows: "2,040 rows (deduped)" },
      { id: "russia_elections", label: ru ? "11 ВЫБОРОВ" : "11 ELECTIONS", a: 2000, b: 2024, color: "#ffffff", tag: "2000–24", rows: "1.045M UIKs" },
      { id: "svod_regions_dict", label: ru ? "ГЕОСЛОВАРЬ" : "GEO CROSSWALK", a: 1922, b: 2025, color: "#787872", tag: "109 codes", rows: "109 territories" }
    ];
    var W = 540, H = 266, ml = 122, mr = 16, mt = 18, mb = 32;
    var pw = W - ml - mr;
    var sx = function (y) { return ml + ((y - 1913) / (2025 - 1913)) * pw; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Archive temporal span 1913 to 2025">'];
    [1913, 1940, 1979, 1991, 2025].forEach(function (yr) {
      var x = sx(yr).toFixed(1);
      var is91 = yr === 1991;
      parts.push('<line x1="' + x + '" y1="' + mt + '" x2="' + x + '" y2="' + (H - mb) + '" stroke="' + (is91 ? "#f04a3a" : "#2f2d29") + '" stroke-width="' + (is91 ? "2" : "1") + '"' + (is91 ? ' stroke-dasharray="4,3"' : '') + '/>');
      parts.push('<text x="' + x + '" y="' + (H - 10) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11" fill="' + (is91 ? "#f04a3a" : "#b8b8b2") + '">' + yr + '</text>');
    });
    tracks.forEach(function (tr, i) {
      var y = mt + 14 + i * 35;
      var x1 = sx(tr.a), x2 = sx(tr.b);
      var bw = Math.max(12, x2 - x1);
      parts.push('<text x="' + (ml - 10) + '" y="' + (y + 13) + '" text-anchor="end" font-family="Oswald,sans-serif" font-weight="600" font-size="13" letter-spacing="0.06em" fill="#ffffff">' + tr.label + '</text>');
      parts.push('<rect x="' + x1.toFixed(1) + '" y="' + y + '" width="' + bw.toFixed(1) + '" height="18" fill="' + tr.color + '" data-tip="' + esc(tr.id + " (" + tr.a + "–" + tr.b + "): " + tr.rows) + '"/>');
      if (bw > 68) {
        var txtCol = (tr.color === "#ffffff" || tr.color === "#d4941a") ? "#0d0d0d" : "#ffffff";
        parts.push('<text x="' + (x1 + 6).toFixed(1) + '" y="' + (y + 13) + '" font-family="IBM Plex Mono,monospace" font-size="10" font-weight="600" fill="' + txtCol + '" pointer-events="none">' + tr.tag + '</text>');
      }
    });
    parts.push("</svg>");
    mountSvg("cover-svg-stage", parts.join(""));

    var m = D.meta;
    document.getElementById("poster-facts").innerHTML =
      '<div><strong>' + fmtNum(m.total_datasets, 0) + '</strong><span>' + (ru ? "таблиц в релизе" : "verified tables") + '</span></div>' +
      '<div><strong>' + fmtNum(m.total_measures, 0) + '</strong><span>' + (ru ? "кодов Росстата" : "Rosstat indicators") + '</span></div>' +
      '<div><strong>' + fmtNum(m.total_errata, 0) + '</strong><span>' + (ru ? "задокументированных улик" : "source errata caught") + '</span></div>';
  }

  // PLATE I: USSR CENTURY (1913-1987) with niceScale() + 1940 border marker + Plan delta callout
  function initCenturySelect() {
    var measures = [];
    var seen = {};
    century.forEach(function (r) {
      if (!seen[r.measure_en]) { seen[r.measure_en] = true; measures.push(r); }
    });
    if (!seen[state.centuryMeasure]) state.centuryMeasure = measures[0].measure_en;
    document.getElementById("sel-century").innerHTML = measures.map(function (m) {
      var lbl = state.lang === "ru" ? m.measure_ru : m.measure_en;
      return '<option value="' + esc(m.measure_en) + '"' + (m.measure_en === state.centuryMeasure ? " selected" : "") + '>' + esc(lbl + " (" + m.unit + ")") + '</option>';
    }).join("");
  }

  function renderPlate1() {
    initCenturySelect();
    var ru = state.lang === "ru";
    var rows = century.filter(function (r) { return r.measure_en === state.centuryMeasure; })
      .sort(function (a, b) { return a.year - b.year; });
    var sample = rows[0];
    var reported = rows.filter(function (r) { return r.basis === "reported" && r.value != null; });
    var planned = rows.filter(function (r) { return r.basis === "plan" && r.value != null; });
    var allPts = reported.concat(planned);

    document.getElementById("p1-chart-title").textContent = ru ? sample.measure_ru : sample.measure_en;
    document.getElementById("p1-unit").textContent = sample.unit;
    document.getElementById("p1-legend").innerHTML =
      '<span><i class="swatch" style="background:#0d0d0d"></i>' + esc(t("reported_lbl")) + '</span>' +
      (planned.length ? '<span><i class="swatch" style="background:#b8180e"></i>' + esc(t("plan_lbl")) + '</span>' : '');

    // Callout stat comparing last reported vs 1987 plan (or first vs last reported)
    var p1Stat = document.getElementById("p1-stat");
    if (reported.length && planned.length) {
      var lr = reported[reported.length - 1], pl = planned[0];
      var pct = lr.value ? ((pl.value - lr.value) / lr.value) * 100 : 0;
      p1Stat.className = "plate-callout-stat alert";
      p1Stat.innerHTML = '<span class="big-num">' + (pct >= 0 ? "+" : "") + fmtNum(pct, 1) + '%</span>' +
        '<span class="big-desc">' + (ru
          ? "План 1987 (" + fmtNum(pl.value, 1) + ") vs факт " + lr.year + " (" + fmtNum(lr.value, 1) + " " + sample.unit + ")"
          : "1987 Plan (" + fmtNum(pl.value, 1) + ") vs. " + lr.year + " actual (" + fmtNum(lr.value, 1) + " " + sample.unit + ")") + '</span>';
    } else if (reported.length >= 2) {
      var f0 = reported[0], l0 = reported[reported.length - 1];
      p1Stat.className = "plate-callout-stat";
      p1Stat.innerHTML = '<span class="big-num">' + fmtNum(f0.value, 1) + ' → ' + fmtNum(l0.value, 1) + '</span>' +
        '<span class="big-desc">' + f0.year + ' to ' + l0.year + ' (' + esc(sample.unit) + ')</span>';
    } else {
      p1Stat.innerHTML = "";
    }

    var W = 820, H = 380, ml = 68, mr = 38, mt = 30, mb = 44;
    var pw = W - ml - mr, ph = H - mt - mb;
    var xs = allPts.map(function (d) { return d.year; });
    var ys = allPts.map(function (d) { return d.value; });
    var minX = Math.min.apply(null, xs), maxX = Math.max.apply(null, xs);
    if (minX === maxX) { minX -= 1; maxX += 1; }
    var yScale = niceScale(Math.min(0, Math.min.apply(null, ys)), Math.max.apply(null, ys) * 1.1, 5);
    var sx = function (x) { return ml + ((x - minX) / (maxX - minX)) * pw; };
    var sy = function (y) { return mt + ph - ((y - yScale.min) / (yScale.max - yScale.min)) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(sample.measure_en) + '">'];
    yScale.ticks.forEach(function (tv) {
      var gy = sy(tv);
      parts.push('<line x1="' + ml + '" y1="' + gy.toFixed(1) + '" x2="' + (W - mr) + '" y2="' + gy.toFixed(1) + '" stroke="#dcdcd6" stroke-width="1"/>');
      parts.push('<text x="' + (ml - 10) + '" y="' + (gy + 4).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#454542">' + esc(compactNum(tv)) + '</text>');
    });

    // Mark 1940 territorial border break when series spans across 1940
    if (minX < 1940 && maxX > 1940) {
      var x40 = sx(1940);
      parts.push('<line x1="' + x40.toFixed(1) + '" y1="' + mt + '" x2="' + x40.toFixed(1) + '" y2="' + (mt + ph) + '" stroke="#b8180e" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="3,3"/>');
      parts.push('<text x="' + (x40 + 6).toFixed(1) + '" y="' + (mt + 13) + '" font-family="IBM Plex Mono,monospace" font-size="10.5" fill="#b8180e">' + (ru ? "границы 1940" : "1940 borders") + '</text>');
    }

    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="2.5"/>');
    var uniqYears = Array.from(new Set(xs)).sort(function (a, b) { return a - b; });
    var lastYr = uniqYears[uniqYears.length - 1], lastX = sx(lastYr), prevLabelX = -1e9;
    uniqYears.forEach(function (yr, idx) {
      var x = sx(yr);
      parts.push('<line x1="' + x.toFixed(1) + '" y1="' + (mt + ph) + '" x2="' + x.toFixed(1) + '" y2="' + (mt + ph + 6) + '" stroke="#0d0d0d" stroke-width="2"/>');
      if (idx === 0 || yr === lastYr || ((x - prevLabelX) >= 50 && (lastX - x) >= 50)) {
        parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 23) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="12" font-weight="600" fill="#0d0d0d">' + yr + '</text>');
        prevLabelX = x;
      }
    });

    if (reported.length > 1) {
      var area = "M" + sx(reported[0].year).toFixed(1) + "," + (mt + ph) + " " +
        reported.map(function (d) { return "L" + sx(d.year).toFixed(1) + "," + sy(d.value).toFixed(1); }).join(" ") +
        " L" + sx(reported[reported.length - 1].year).toFixed(1) + "," + (mt + ph) + " Z";
      parts.push('<path d="' + area + '" fill="#0d0d0d" fill-opacity="0.06"/>');
      var line = reported.map(function (d, i) { return (i ? "L" : "M") + sx(d.year).toFixed(1) + "," + sy(d.value).toFixed(1); }).join(" ");
      parts.push('<path d="' + line + '" fill="none" stroke="#0d0d0d" stroke-width="3.2"/>');
    }
    if (reported.length && planned.length) {
      var lastR = reported[reported.length - 1], firstP = planned[0];
      parts.push('<line x1="' + sx(lastR.year) + '" y1="' + sy(lastR.value) + '" x2="' + sx(firstP.year) + '" y2="' + sy(firstP.value) + '" stroke="#b8180e" stroke-width="2.6" stroke-dasharray="6,4"/>');
    }
    reported.forEach(function (d, idx) {
      var cx = sx(d.year), cy = sy(d.value);
      var tip = "<strong>" + d.year + " (" + t("reported_lbl") + ")</strong><br>" + fmtNum(d.value, 2) + " " + sample.unit;
      parts.push('<rect x="' + (cx - 4.5).toFixed(1) + '" y="' + (cy - 4.5).toFixed(1) + '" width="9" height="9" fill="#0d0d0d" stroke="#ffffff" stroke-width="1.5" data-tip="' + esc(tip) + '"/>');
      if (idx === 0) {
        parts.push('<text x="' + (cx + 2).toFixed(1) + '" y="' + (cy - 11).toFixed(1) + '" text-anchor="start" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#0d0d0d">' + esc(fmtNum(d.value, 1)) + '</text>');
      } else if (idx === reported.length - 1) {
        parts.push('<text x="' + (cx - 12).toFixed(1) + '" y="' + (cy + 18).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#0d0d0d">' + d.year + ': ' + esc(fmtNum(d.value, 1)) + '</text>');
      }
    });
    planned.forEach(function (d) {
      var x = sx(d.year), y = sy(d.value);
      var tip = "<strong>" + d.year + " (" + t("plan_lbl") + ")</strong><br>" + fmtNum(d.value, 2) + " " + sample.unit;
      parts.push('<polygon points="' + x + ',' + (y - 7.5) + ' ' + (x + 7.5) + ',' + y + ' ' + x + ',' + (y + 7.5) + ' ' + (x - 7.5) + ',' + y + '" fill="#b8180e" stroke="#ffffff" stroke-width="1.5" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (y - 13).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#b8180e">' + (ru ? "ПЛАН 1987: " : "1987 PLAN: ") + esc(fmtNum(d.value, 1)) + '</text>');
    });
    parts.push("</svg>");
    mountSvg("p1-stage", parts.join(""));

    document.getElementById("p1-note").textContent =
      (ru ? "Границы: " : "Borders: ") + sample.border_scope + " · Goskomstat USSR (1987), Istmat (" + sample.source_locator + ").";

    rCodeMap.p1 = 'library(svod)\nsubset(ussr_century, measure_en == "' + sample.measure_en + '")[, c("year", "basis", "value", "unit")]';
    rCodeMap.p1Cite = "Goskomstat USSR (1987), Narodnoe khozyaistvo SSSR za 70 let, via Svod v0.3.0 (ussr_century).";
    document.getElementById("p1-code").textContent = rCodeMap.p1;
  }

  // PLATE II: FIFTEEN UNION REPUBLICS — 1979 -> 1989 Growth Lollipop Chart (or Ranked Share)
  function renderPlate2() {
    var ru = state.lang === "ru";
    var dsIds = Array.from(new Set(republics.map(function (r) { return r.dataset_id; })));
    if (dsIds.indexOf(state.repDataset) < 0) state.repDataset = dsIds[0];
    document.getElementById("sel-rep-ds").innerHTML = dsIds.map(function (id) {
      return '<option value="' + esc(id) + '"' + (id === state.repDataset ? " selected" : "") + '>' + esc(id) + '</option>';
    }).join("");

    var sub = republics.filter(function (r) { return r.dataset_id === state.repDataset && r.entity_level === "republic" && r.value != null; });
    var periods = Array.from(new Set(sub.map(function (r) { return r.period; }))).sort();

    // If population (1979 & 1989 censuses exist), plot 10-year % growth lollipop chart — way more illuminating!
    var has7989 = periods.indexOf("1979-01-17") >= 0 && periods.indexOf("1989-01-12") >= 0;
    if (has7989) {
      var p79 = {}, p89 = {};
      sub.forEach(function (r) {
        if (r.period === "1979-01-17") p79[r.name_en] = r;
        if (r.period === "1989-01-12") p89[r.name_en] = r;
      });
      var items = Object.keys(p89).filter(function (k) { return p79[k] && p79[k].value > 0; }).map(function (k) {
        var v79 = p79[k].value, v89 = p89[k].value;
        var pct = 100 * (v89 - v79) / v79;
        return { name_en: k, name_ru: p89[k].name_ru, v79: v79, v89: v89, add: v89 - v79, pct: pct };
      }).sort(function (a, b) { return b.pct - a.pct; });

      var top = items[0], bot = items[items.length - 1];
      document.getElementById("p2-chart-title").textContent = ru ? "Прирост населения между переписями 1979 и 1989 гг." : "10-Year Population Growth Between the Last Two Soviet Censuses (1979 → 1989)";
      document.getElementById("p2-unit").textContent = "% CHANGE · 15 REPUBLICS";
      document.getElementById("p2-stat").innerHTML =
        '<span class="big-num">+' + fmtNum(top.pct, 1) + '% vs +' + fmtNum(bot.pct, 1) + '%</span>' +
        '<span class="big-desc">' + esc((ru ? top.name_ru : top.name_en) + " vs. " + (ru ? bot.name_ru : bot.name_en) + " (1979–1989)") + '</span>';

      var W = 820, rowH = 29, ml = 165, mr = 140, mt = 14, mb = 32;
      var H = mt + mb + items.length * rowH;
      var xScale = niceScale(0, Math.max(35, top.pct * 1.05), 5);
      var pw = W - ml - mr;
      var sx = function (v) { return ml + ((v - xScale.min) / (xScale.max - xScale.min)) * pw; };

      var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="1979 to 1989 USSR republic population growth">'];
      xScale.ticks.forEach(function (tv) {
        var gx = sx(tv).toFixed(1);
        parts.push('<line x1="' + gx + '" y1="' + mt + '" x2="' + gx + '" y2="' + (H - mb) + '" stroke="#282825"/>');
        parts.push('<text x="' + gx + '" y="' + (H - 10) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11" fill="#b8b8b2">+' + tv + '%</text>');
      });
      // USSR overall growth reference line (~9.3%)
      var sum79 = items.reduce(function (a, x) { return a + x.v79; }, 0);
      var sum89 = items.reduce(function (a, x) { return a + x.v89; }, 0);
      var ussrPct = 100 * (sum89 - sum79) / sum79;
      var xAvg = sx(ussrPct).toFixed(1);
      parts.push('<line x1="' + xAvg + '" y1="' + mt + '" x2="' + xAvg + '" y2="' + (H - mb) + '" stroke="#d4941a" stroke-width="1.5" stroke-dasharray="4,3"/>');
      parts.push('<text x="' + (Number(xAvg) + 5) + '" y="' + (mt + 10) + '" font-family="IBM Plex Mono,monospace" font-size="10.5" fill="#d4941a">USSR +' + fmtNum(ussrPct, 1) + '%</text>');

      items.forEach(function (it, idx) {
        var y = mt + 18 + idx * rowH;
        var xEnd = sx(it.pct);
        var lbl = ru ? it.name_ru : it.name_en;
        var isBoom = it.pct >= 18;
        var col = isBoom ? "#f04a3a" : "#ffffff";
        var tip = "<strong>" + lbl + "</strong><br>1979: " + fmtNum(it.v79, 0) + "k → 1989: " + fmtNum(it.v89, 0) + "k<br>+" + fmtNum(it.add, 0) + "k (+" + fmtNum(it.pct, 1) + "%)";
        parts.push('<text x="' + (ml - 12) + '" y="' + (y + 4) + '" text-anchor="end" font-family="IBM Plex Sans,sans-serif" font-weight="' + (isBoom ? "600" : "400") + '" font-size="13" fill="' + col + '">' + esc(lbl) + '</text>');
        parts.push('<line x1="' + ml + '" y1="' + y + '" x2="' + xEnd.toFixed(1) + '" y2="' + y + '" stroke="' + col + '" stroke-width="' + (isBoom ? "4" : "2.5") + '" data-tip="' + esc(tip) + '"/>');
        parts.push('<rect x="' + (xEnd - 4.5).toFixed(1) + '" y="' + (y - 4.5) + '" width="9" height="9" fill="' + col + '" data-tip="' + esc(tip) + '"/>');
        parts.push('<text x="' + (xEnd + 11).toFixed(1) + '" y="' + (y + 4) + '" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="' + col + '">+' + fmtNum(it.pct, 1) + '% (' + compactNum(it.v89 * 1000) + ')</text>');
      });
      parts.push("</svg>");
      mountSvg("p2-stage", parts.join(""));
      document.getElementById("p2-note").textContent = "Source: 1979 and 1989 All-Union Censuses (Goskomstat USSR 1989 yearbook), via Svod v0.3.0 (ussr_republics).";
      rCodeMap.p2 = 'library(svod)\np79 <- subset(ussr_republics, dataset_id == "ussr_population" & entity_level == "republic" & period == "1979-01-17")\np89 <- subset(ussr_republics, dataset_id == "ussr_population" & entity_level == "republic" & period == "1989-01-12")\nm <- merge(p79[, c("name_en", "value")], p89[, c("name_en", "value")], by = "name_en")\nm$growth_pct <- round(100 * (m$value.y - m$value.x) / m$value.x, 1)\nm[order(-m$growth_pct), ]';
      document.getElementById("p2-code").textContent = rCodeMap.p2;
      return;
    }

    // Fallback for non-population republic series: ranked horizontal bars with USSR share %
    var latestP = periods[periods.length - 1];
    var rows = sub.filter(function (r) { return r.period === latestP; }).sort(function (a, b) { return b.value - a.value; });
    var unit = rows[0] ? rows[0].unit : "";
    var sumRep = rows.reduce(function (a, r) { return a + r.value; }, 0);
    document.getElementById("p2-chart-title").textContent = state.repDataset + " · " + latestP;
    document.getElementById("p2-unit").textContent = unit;
    document.getElementById("p2-stat").innerHTML =
      '<span class="big-num">' + fmtNum(sumRep, 1) + '</span>' +
      '<span class="big-desc">Sum of all 15 republics (' + esc(unit) + ')</span>';

    var W2 = 820, barH = 22, gap = 7, ml2 = 165, mr2 = 120, mt2 = 10, mb2 = 16;
    var H2 = mt2 + mb2 + rows.length * (barH + gap);
    var maxV = Math.max.apply(null, rows.map(function (r) { return r.value; })) || 1;
    var pw2 = W2 - ml2 - mr2;
    var p2 = ['<svg viewBox="0 0 ' + W2 + ' ' + H2 + '" role="img" aria-label="' + esc(state.repDataset) + '">'];
    rows.forEach(function (r, idx) {
      var y = mt2 + idx * (barH + gap);
      var w = Math.max(4, (r.value / maxV) * pw2);
      var lbl = ru ? r.name_ru : r.name_en;
      var share = sumRep > 0 ? (100 * r.value / sumRep) : 0;
      var fill = idx === 0 ? "#f04a3a" : (idx < 3 ? "#ffffff" : "#8f8f88");
      var tip = "<strong>" + lbl + "</strong><br>" + fmtNum(r.value, 1) + " " + unit + " (" + fmtNum(share, 1) + "% of USSR)";
      p2.push('<text x="' + (ml2 - 12) + '" y="' + (y + 15) + '" text-anchor="end" font-family="IBM Plex Sans,sans-serif" font-size="13" fill="#ffffff">' + esc(lbl) + '</text>');
      p2.push('<rect x="' + ml2 + '" y="' + y + '" width="' + w.toFixed(1) + '" height="' + barH + '" fill="' + fill + '" data-tip="' + esc(tip) + '"/>');
      p2.push('<text x="' + (ml2 + w + 8).toFixed(1) + '" y="' + (y + 15) + '" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#ffffff">' + esc(fmtNum(r.value, 1)) + ' (' + fmtNum(share, 0) + '%)</text>');
    });
    p2.push("</svg>");
    mountSvg("p2-stage", p2.join(""));
    document.getElementById("p2-note").textContent = "Source: Goskomstat USSR 1989/1990 yearbooks, via Svod v0.3.0 (ussr_republics).";
    rCodeMap.p2 = 'library(svod)\nsubset(ussr_republics, dataset_id == "' + state.repDataset + '" & entity_level == "republic" & period == "' + latestP + '")';
    document.getElementById("p2-code").textContent = rCodeMap.p2;
  }

  // PLATE III: POST-SOVIET TRANSITION (1990-2025) with niceScale(), collision-free end labels & vertical crosshair!
  var TRANS_INDS = [
    { key: "life_expectancy", en: "Life expectancy at birth (years)", ru: "Ожидаемая продолжительность жизни (лет)" },
    { key: "gdp_per_capita_maddison", en: "Real GDP per capita (Maddison, 2011 int-$)", ru: "Реальный ВВП на душу (Maddison, 2011 $)" },
    { key: "gdp_per_capita_wdi_const", en: "GDP per capita (WDI, const 2015 USD)", ru: "ВВП на душу населения (WDI, 2015 USD)" },
    { key: "fertility_rate", en: "Births per woman (total fertility)", ru: "Рождений на женщину (СКР)" },
    { key: "infant_mortality", en: "Infant deaths per 1,000 live births", ru: "Младенческая смертность (на 1000)" },
    { key: "urban_pct", en: "Urban population share (%)", ru: "Доля городского населения (%)" }
  ];

  function initTransitionControls() {
    var ru = state.lang === "ru";
    document.getElementById("sel-trans-ind").innerHTML = TRANS_INDS.map(function (x) {
      return '<option value="' + x.key + '"' + (x.key === state.transInd ? " selected" : "") + '>' + esc(ru ? x.ru : x.en) + '</option>';
    }).join("");
    var allCountries = Array.from(new Set(transition.map(function (r) { return r.iso3; }))).sort();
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
    var ru = state.lang === "ru";
    var indObj = TRANS_INDS.filter(function (x) { return x.key === state.transInd; })[0] || TRANS_INDS[0];
    document.getElementById("p3-chart-title").textContent = ru ? indObj.ru : indObj.en;
    document.getElementById("p3-unit").textContent = state.transIndex ? "INDEX 1990 = 100" : "1990–2025 · HOVER TO COMPARE";

    var seriesList = state.transCountries.map(function (iso, idx) {
      var rows = transition.filter(function (r) { return r.iso3 === iso && r[state.transInd] != null; })
        .sort(function (a, b) { return a.year - b.year; });
      var base90 = null;
      for (var i = 0; i < rows.length; i++) {
        if (rows[i].year === 1990 && rows[i][state.transInd]) { base90 = rows[i][state.transInd]; break; }
      }
      if (!base90 && rows.length) base90 = rows[0][state.transInd];
      var byYear = {};
      var pts = rows.map(function (r) {
        var raw = r[state.transInd];
        var val = state.transIndex && base90 ? (100 * raw / base90) : raw;
        var pt = { year: r.year, val: val, raw: raw, country: r.country };
        byYear[r.year] = pt;
        return pt;
      });
      return { iso: iso, color: SERIES_COLORS[idx % SERIES_COLORS.length], pts: pts, byYear: byYear };
    }).filter(function (s) { return s.pts.length > 0; });

    document.getElementById("p3-legend").innerHTML = seriesList.map(function (s) {
      return '<span><i class="swatch" style="background:' + s.color + '"></i>' + esc(s.iso) + '</span>';
    }).join("");

    var allPts = [];
    seriesList.forEach(function (s) { allPts = allPts.concat(s.pts); });
    var W = 820, H = 400, ml = 62, mr = 64, mt = 26, mb = 40;
    var pw = W - ml - mr, ph = H - mt - mb;
    var minX = Math.min.apply(null, allPts.map(function (p) { return p.year; }));
    var maxX = Math.max.apply(null, allPts.map(function (p) { return p.year; }));
    var yScale = niceScale(Math.min.apply(null, allPts.map(function (p) { return p.val; })),
                           Math.max.apply(null, allPts.map(function (p) { return p.val; })), 5);
    var sx = function (x) { return ml + ((x - minX) / Math.max(1, maxX - minX)) * pw; };
    var sy = function (y) { return mt + ph - ((y - yScale.min) / Math.max(1e-6, yScale.max - yScale.min)) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(indObj.en) + '">'];
    yScale.ticks.forEach(function (tv) {
      var gy = sy(tv);
      parts.push('<line x1="' + ml + '" y1="' + gy.toFixed(1) + '" x2="' + (W - mr) + '" y2="' + gy.toFixed(1) + '" stroke="#dcdcd6"/>');
      parts.push('<text x="' + (ml - 10) + '" y="' + (gy + 4).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#454542">' + esc(compactNum(tv)) + '</text>');
    });
    // Historical annotations
    if (1991 >= minX && 1991 <= maxX) {
      var x91 = sx(1991);
      parts.push('<line x1="' + x91.toFixed(1) + '" y1="' + mt + '" x2="' + x91.toFixed(1) + '" y2="' + (mt + ph) + '" stroke="#b8180e" stroke-opacity="0.5" stroke-width="1.5" stroke-dasharray="4,3"/>');
      parts.push('<text x="' + (x91 + 5).toFixed(1) + '" y="' + (mt + 12) + '" font-family="IBM Plex Mono,monospace" font-size="10.5" font-weight="600" fill="#b8180e">' + (ru ? "1991 распад" : "1991 USSR ends") + '</text>');
    }
    if (state.transInd === "life_expectancy" && 1994 >= minX && 1994 <= maxX && state.transCountries.indexOf("RUS") >= 0) {
      var x94 = sx(1994);
      parts.push('<line x1="' + x94.toFixed(1) + '" y1="' + (mt + 24) + '" x2="' + x94.toFixed(1) + '" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-opacity="0.25" stroke-dasharray="2,3"/>');
      parts.push('<text x="' + (x94 + 4).toFixed(1) + '" y="' + (mt + ph - 8) + '" font-family="IBM Plex Mono,monospace" font-size="10" fill="#454542">' + (ru ? "1994 пик смертности" : "1994 shock") + '</text>');
    }
    if (state.transIndex && yScale.min <= 100 && yScale.max >= 100) {
      parts.push('<line x1="' + ml + '" y1="' + sy(100).toFixed(1) + '" x2="' + (W - mr) + '" y2="' + sy(100).toFixed(1) + '" stroke="#0d0d0d" stroke-width="1.5" stroke-dasharray="5,4"/>');
    }
    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="2.5"/>');
    for (var yr = 1990; yr <= 2025; yr += 5) {
      if (yr >= minX && yr <= maxX) {
        parts.push('<text x="' + sx(yr).toFixed(1) + '" y="' + (mt + ph + 22) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#0d0d0d">' + yr + '</text>');
      }
    }

    // Compute collision-free end labels
    var endLabels = seriesList.map(function (s) {
      var last = s.pts[s.pts.length - 1];
      return { iso: s.iso, color: s.color, x: sx(last.year) + 7, y: sy(last.val) };
    }).sort(function (a, b) { return a.y - b.y; });
    for (var li = 1; li < endLabels.length; li++) {
      if (endLabels[li].y - endLabels[li - 1].y < 14) {
        endLabels[li].y = endLabels[li - 1].y + 14;
      }
    }

    seriesList.forEach(function (s) {
      var dPath = s.pts.map(function (p, i) { return (i ? "L" : "M") + sx(p.year).toFixed(1) + "," + sy(p.val).toFixed(1); }).join(" ");
      parts.push('<path d="' + dPath + '" fill="none" stroke="' + s.color + '" stroke-width="' + (s.iso === "RUS" ? "3.2" : "2.2") + '"/>');
    });
    endLabels.forEach(function (lb) {
      parts.push('<text x="' + lb.x.toFixed(1) + '" y="' + (lb.y + 4).toFixed(1) + '" font-family="Oswald,sans-serif" font-size="13" font-weight="700" fill="' + lb.color + '">' + esc(lb.iso) + '</text>');
    });

    // Crosshair indicator line + invisible interactive capture rect
    parts.push('<line id="p3-xhair" x1="0" y1="' + mt + '" x2="0" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="1.2" stroke-dasharray="3,2" visibility="hidden"/>');
    parts.push('<rect id="p3-hit" x="' + ml + '" y="' + mt + '" width="' + pw + '" height="' + ph + '" fill="transparent" style="cursor:crosshair"/>');
    parts.push("</svg>");

    var mounted = mountSvg("p3-stage", parts.join(""));
    if (mounted.svg) {
      var hit = mounted.svg.querySelector("#p3-hit");
      var xhair = mounted.svg.querySelector("#p3-xhair");
      hit.addEventListener("mousemove", function (e) {
        var sRect = mounted.svg.getBoundingClientRect();
        var svgX = ((e.clientX - sRect.left) / sRect.width) * W;
        var hoveredYear = Math.round(minX + ((svgX - ml) / pw) * (maxX - minX));
        hoveredYear = Math.max(minX, Math.min(maxX, hoveredYear));
        var cx = sx(hoveredYear);
        xhair.setAttribute("x1", cx.toFixed(1));
        xhair.setAttribute("x2", cx.toFixed(1));
        xhair.setAttribute("visibility", "visible");

        var rowsAtYr = seriesList.map(function (s) {
          return { iso: s.iso, color: s.color, pt: s.byYear[hoveredYear] };
        }).filter(function (x) { return x.pt; }).sort(function (a, b) { return b.pt.val - a.pt.val; });

        if (!rowsAtYr.length) return;
        var html = "<strong>" + hoveredYear + "</strong><br>" + rowsAtYr.map(function (x) {
          return '<span style="color:' + (x.color === "#0d0d0d" ? "#ffffff" : x.color) + '">■</span> ' +
            x.iso + ": " + fmtNum(x.pt.val, 1) + (state.transIndex ? " (" + fmtNum(x.pt.raw, 1) + ")" : "");
        }).join("<br>");
        var box = mounted.stage.getBoundingClientRect();
        mounted.tip.innerHTML = html;
        mounted.tip.hidden = false;
        var left = e.clientX - box.left + 16;
        if (left + 230 > box.width) left = Math.max(6, left - 245);
        mounted.tip.style.left = left + "px";
        mounted.tip.style.top = Math.max(6, e.clientY - box.top - 24) + "px";
      });
      hit.addEventListener("mouseleave", function () {
        xhair.setAttribute("visibility", "hidden");
        mounted.tip.hidden = true;
      });
    }

    document.getElementById("p3-note").textContent = "Source: World Bank WDI (CC BY 4.0) & Maddison Project Database 2023 (CC BY 4.0), via Svod v0.3.0 (post_soviet_transition).";
    rCodeMap.p3 = 'library(svod)\nsubset(post_soviet_transition, iso3 %in% c("' + state.transCountries.join('", "') + '"))[, c("iso3", "year", "' + state.transInd + '")]';
    document.getElementById("p3-code").textContent = rCodeMap.p3;
  }

  // PLATE IV: 85 DEDUPLICATED RUSSIAN REGIONS — Interactive Scatter Plot OR Top/Bottom 8
  function renderPlate4() {
    var ru = state.lang === "ru";
    var years = Array.from(new Set(regions.filter(function (r) { return r.grp_per_capita_rub != null || r.avg_monthly_wage_rub != null; }).map(function (r) { return r.year; }))).sort(function (a, b) { return b - a; });
    if (years.indexOf(state.regYear) < 0) state.regYear = years[0];
    document.getElementById("sel-reg-yr").innerHTML = years.map(function (y) {
      return '<option value="' + y + '"' + (y === state.regYear ? " selected" : "") + '>' + y + '</option>';
    }).join("");

    // Localize view options
    var viewSel = document.getElementById("sel-reg-view");
    var opts = [
      ["scatter_grp_le", ru ? "Богатство vs. Долголетие (ВРП/душу × годы)" : "Wealth vs. Life Expectancy (log GRP/cap × years)"],
      ["scatter_wage_pov", ru ? "Зарплаты vs. Бедность (руб/мес × % бедных)" : "Wages vs. Poverty (monthly RUB × poverty %)"],
      ["rank_grp", ru ? "Топ-8 и антитоп-8 по ВРП на душу" : "Richest 8 & Poorest 8 by GRP per Capita"],
      ["rank_wage", ru ? "Топ-8 и антитоп-8 по зарплате" : "Highest 8 & Lowest 8 by Monthly Wage"]
    ];
    viewSel.innerHTML = opts.map(function (o) {
      return '<option value="' + o[0] + '"' + (o[0] === state.regView ? " selected" : "") + '>' + esc(o[1]) + '</option>';
    }).join("");

    var yrRows = regions.filter(function (r) { return r.year === state.regYear; });
    var statEl = document.getElementById("p4-stat");
    var grpSum = yrRows.reduce(function (a, r) { return a + (r.grp_million_rub || 0); }, 0);

    if (state.regView === "scatter_grp_le" || state.regView === "scatter_wage_pov") {
      var isGrp = state.regView === "scatter_grp_le";
      var xKey = isGrp ? "grp_per_capita_rub" : "avg_monthly_wage_rub";
      var yKey = isGrp ? "life_expectancy_total" : "poverty_pct";
      var pts = yrRows.filter(function (r) { return r[xKey] != null && r[xKey] > 0 && r[yKey] != null; }).map(function (r) {
        var meta = regionMeta(r);
        return {
          r: r, name: ru ? meta.ru : meta.en, fd: meta.fd,
          x: r[xKey], y: r[yKey], pop: r.population_thousands || 500
        };
      });

      document.getElementById("p4-chart-title").textContent = (isGrp
        ? (ru ? "ВРП на душу (лог) vs. Продолжительность жизни" : "GRP per Capita (log scale) vs. Life Expectancy")
        : (ru ? "Средняя зарплата vs. Уровень бедности" : "Average Monthly Wage vs. Poverty Rate")) + " · " + state.regYear;
      document.getElementById("p4-unit").textContent = pts.length + " DEDUPED SUBJECTS · BUBBLE = POPULATION";
      document.getElementById("p4-legend").innerHTML =
        '<span><i class="swatch" style="background:#b8180e"></i>' + (ru ? "Москва / СПб / нефтегазовые округа" : "Moscow / St. Petersburg / Arctic oil & gas") + '</span>' +
        '<span><i class="swatch" style="background:#0d0d0d"></i>' + (ru ? "Остальные субъекты РФ" : "All other federal subjects") + '</span>';

      var sortedX = pts.slice().sort(function (a, b) { return b.x - a.x; });
      if (sortedX.length >= 2) {
        var ratio = sortedX[0].x / Math.max(1, sortedX[sortedX.length - 1].x);
        statEl.className = "plate-callout-stat alert";
        statEl.innerHTML = '<span class="big-num">' + fmtNum(ratio, 1) + '× GAP</span>' +
          '<span class="big-desc">' + esc(sortedX[0].name + " (" + compactNum(sortedX[0].x) + ") vs. " + sortedX[sortedX.length - 1].name + " (" + compactNum(sortedX[sortedX.length - 1].x) + ")") + '</span>';
      }

      var W = 820, H = 420, ml = 62, mr = 30, mt = 24, mb = 50;
      var pw = W - ml - mr, ph = H - mt - mb;
      var yScale = niceScale(Math.min.apply(null, pts.map(function (p) { return p.y; })),
                             Math.max.apply(null, pts.map(function (p) { return p.y; })), 5);
      var sy = function (y) { return mt + ph - ((y - yScale.min) / Math.max(1e-6, yScale.max - yScale.min)) * ph; };

      var sx, xTicks;
      if (isGrp) {
        var lxMin = Math.log10(Math.min.apply(null, pts.map(function (p) { return p.x; })) * 0.85);
        var lxMax = Math.log10(Math.max.apply(null, pts.map(function (p) { return p.x; })) * 1.15);
        sx = function (v) { return ml + ((Math.log10(v) - lxMin) / (lxMax - lxMin)) * pw; };
        xTicks = [50000, 100000, 200000, 500000, 1000000, 2000000, 5000000, 10000000].filter(function (v) {
          return Math.log10(v) >= lxMin && Math.log10(v) <= lxMax;
        });
      } else {
        var xSc = niceScale(0, Math.max.apply(null, pts.map(function (p) { return p.x; })) * 1.05, 5);
        sx = function (v) { return ml + ((v - xSc.min) / (xSc.max - xSc.min)) * pw; };
        xTicks = xSc.ticks;
      }

      var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian regions scatter plot">'];
      yScale.ticks.forEach(function (tv) {
        var gy = sy(tv).toFixed(1);
        parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#cfcfc9"/>');
        parts.push('<text x="' + (ml - 10) + '" y="' + (Number(gy) + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#454542">' + esc(fmtNum(tv, 0)) + (isGrp ? "" : "%") + '</text>');
      });
      xTicks.forEach(function (tv) {
        var gx = sx(tv).toFixed(1);
        parts.push('<line x1="' + gx + '" y1="' + mt + '" x2="' + gx + '" y2="' + (mt + ph) + '" stroke="#dcdcd6"/>');
        parts.push('<text x="' + gx + '" y="' + (mt + ph + 20) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11" font-weight="600" fill="#0d0d0d">' + esc(compactNum(tv)) + '</text>');
      });
      parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="2.5"/>');
      parts.push('<text x="' + (ml + pw / 2) + '" y="' + (H - 6) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#454542">' + (isGrp ? (ru ? "ВРП на душу населения, руб. (логарифм)" : "GRP per capita, RUB (log scale)") : (ru ? "Среднемесячная зарплата, руб." : "Average monthly nominal wage, RUB")) + '</text>');

      // Highlight key standouts
      var highlightOktmo = { "45000000": 1, "40000000": 1, "71900000": 1, "71800000": 1, "11800000": 1, "77000000": 1, "64000000": 1 };
      var labelTargets = { "45000000": 1, "40000000": 1, "71900000": 1, "71800000": 1, "11800000": 1, "77000000": 1, "26000000": 1, "93000000": 1, "64000000": 1, "92000000": 1 };

      // Draw smaller circles on top
      pts.sort(function (a, b) { return b.pop - a.pop; }).forEach(function (p) {
        var cx = sx(p.x), cy = sy(p.y);
        var rad = Math.max(4.5, Math.min(20, Math.sqrt(p.pop) * 0.19));
        var isHi = !!highlightOktmo[p.r.oktmo];
        var fill = isHi ? "#b8180e" : "#0d0d0d";
        var tip = "<strong>" + p.name + "</strong><br>" +
          (isGrp ? "GRP/cap: " + fmtNum(p.x, 0) + " RUB<br>Life exp: " + fmtNum(p.y, 1) + " yrs" : "Avg wage: " + fmtNum(p.x, 0) + " RUB<br>Poverty: " + fmtNum(p.y, 1) + "%") +
          "<br>Pop: " + fmtNum(p.pop, 0) + "k";
        parts.push('<circle cx="' + cx.toFixed(1) + '" cy="' + cy.toFixed(1) + '" r="' + rad.toFixed(1) + '" fill="' + fill + '" fill-opacity="' + (isHi ? "0.82" : "0.52") + '" stroke="#ffffff" stroke-width="1.2" data-tip="' + esc(tip) + '"/>');
      });

      // Annotate key outliers cleanly
      var placed = [];
      pts.forEach(function (p) {
        if (!labelTargets[p.r.oktmo]) return;
        var cx = sx(p.x), cy = sy(p.y);
        var rad = Math.max(4.5, Math.min(20, Math.sqrt(p.pop) * 0.19));
        var ly = cy - rad - 5;
        var lx = cx;
        var anchor = cx > W - 130 ? "end" : "middle";
        if (ly < mt + 14) {
          lx = cx - rad - 7;
          ly = cy + 4;
          anchor = "end";
        }
        if (placed.some(function (q) { return Math.abs(q.x - lx) < 62 && Math.abs(q.y - ly) < 13; })) return;
        placed.push({ x: lx, y: ly });
        var shortN = p.name.length > 16 ? p.name.slice(0, 15) + "…" : p.name;
        parts.push('<text x="' + lx.toFixed(1) + '" y="' + ly.toFixed(1) + '" text-anchor="' + anchor + '" font-family="IBM Plex Mono,monospace" font-size="10.5" font-weight="600" fill="' + (highlightOktmo[p.r.oktmo] ? "#b8180e" : "#0d0d0d") + '" pointer-events="none">' + esc(shortN) + '</text>');
      });
      parts.push("</svg>");
      mountSvg("p4-stage", parts.join(""));

      document.getElementById("p4-note").textContent =
        "Deduplicated 85-subject panel (national GRP sum in " + state.regYear + ": " + fmtNum(grpSum / 1e6, 1) + "T RUB). Source: Rosstat via To Be Precise (CC BY 4.0).";
      rCodeMap.p4 = 'library(svod)\nr <- subset(russia_regions_core, year == ' + state.regYear + ')\nplot(log10(r$' + xKey + '), r$' + yKey + ', xlab = "' + xKey + '", ylab = "' + yKey + '")';
      document.getElementById("p4-code").textContent = rCodeMap.p4;
      return;
    }

    // Ranked Top 8 & Bottom 8 Bar View
    var col = state.regView === "rank_grp" ? "grp_per_capita_rub" : "avg_monthly_wage_rub";
    var valid = yrRows.filter(function (r) { return r[col] != null; }).map(function (r) {
      var m = regionMeta(r);
      return { r: r, name: ru ? m.ru : m.en, val: r[col] };
    }).sort(function (a, b) { return b.val - a.val; });
    var top8 = valid.slice(0, 8), bot8 = valid.slice(-8);
    var combined = top8.concat([{ sep: true }]).concat(bot8);

    document.getElementById("p4-chart-title").textContent = (col === "grp_per_capita_rub"
      ? (ru ? "Топ-8 и антитоп-8 по ВРП на душу" : "Richest 8 & Poorest 8 Subjects by GRP per Capita")
      : (ru ? "Топ-8 и антитоп-8 по зарплате" : "Highest 8 & Lowest 8 Subjects by Monthly Wage")) + " · " + state.regYear;
    document.getElementById("p4-unit").textContent = "RUB · 85 DEDUPED SUBJECTS";
    document.getElementById("p4-legend").innerHTML =
      '<span><i class="swatch" style="background:#b8180e"></i>Top 8</span><span><i class="swatch" style="background:#0d0d0d"></i>Bottom 8</span>';
    statEl.className = "plate-callout-stat";
    statEl.innerHTML = '<span class="big-num">' + fmtNum(top8[0].val / Math.max(1, bot8[bot8.length - 1].val), 1) + '×</span>' +
      '<span class="big-desc">' + esc(top8[0].name + " vs. " + bot8[bot8.length - 1].name) + '</span>';

    var W2 = 820, barH = 20, gap = 6, ml2 = 210, mr2 = 94, mt2 = 8, mb2 = 14;
    var H2 = mt2 + mb2 + combined.length * (barH + gap);
    var maxV = top8[0].val || 1, pw2 = W2 - ml2 - mr2;
    var p4 = ['<svg viewBox="0 0 ' + W2 + ' ' + H2 + '" role="img" aria-label="Top and bottom Russian regions">'];
    combined.forEach(function (item, idx) {
      var y = mt2 + idx * (barH + gap);
      if (item.sep) {
        p4.push('<line x1="' + ml2 + '" y1="' + (y + 10) + '" x2="' + (W2 - mr2) + '" y2="' + (y + 10) + '" stroke="#0d0d0d" stroke-dasharray="4,4"/>');
        p4.push('<text x="' + (ml2 - 10) + '" y="' + (y + 14) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="10.5" fill="#454542">··· 69 regions ···</text>');
        return;
      }
      var isTop = idx < 8;
      var w = Math.max(3, (item.val / maxV) * pw2);
      var lbl = item.name.length > 28 ? item.name.slice(0, 27) + "…" : item.name;
      var fill = isTop ? "#b8180e" : "#0d0d0d";
      var tip = "<strong>" + item.name + "</strong><br>" + fmtNum(item.val, 0) + " RUB";
      p4.push('<text x="' + (ml2 - 10) + '" y="' + (y + 14) + '" text-anchor="end" font-family="IBM Plex Sans,sans-serif" font-size="12.5" fill="#0d0d0d">' + esc(lbl) + '</text>');
      p4.push('<rect x="' + ml2 + '" y="' + y + '" width="' + w.toFixed(1) + '" height="' + barH + '" fill="' + fill + '" data-tip="' + esc(tip) + '"/>');
      p4.push('<text x="' + (ml2 + w + 7).toFixed(1) + '" y="' + (y + 14) + '" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="' + fill + '">' + esc(fmtNum(item.val, 0)) + '</text>');
    });
    p4.push("</svg>");
    mountSvg("p4-stage", p4.join(""));
    document.getElementById("p4-note").textContent = "Source: Rosstat via To Be Precise (CC BY 4.0), already deduplicated in russia_regions_core.";
    rCodeMap.p4 = 'library(svod)\nr <- subset(russia_regions_core, year == ' + state.regYear + ')\nhead(r[order(-r$' + col + '), c("oktmo", "territory_ru", "' + col + '")], 8)';
    document.getElementById("p4-code").textContent = rCodeMap.p4;
  }

  // PLATE V: ELEVEN NATIONAL ELECTIONS — Grouped Bar (Winner %) + Turnout Line + DEG Callout
  function renderPlate5() {
    var ru = state.lang === "ru";
    var filtered = elections.filter(function (r) {
      if (state.elecType !== "all" && r.election_type !== state.elecType) return false;
      if (!state.elecOnline && r.voting_mode === "online_aggregate") return false;
      return true;
    });
    var groups = {};
    filtered.forEach(function (r) {
      var k = r.year + "|" + r.election_type + "|" + r.voting_mode;
      if (!groups[k]) {
        groups[k] = { year: r.year, type: r.election_type, mode: r.voting_mode, source: r.source_id, leaderName: r.leader_name, regions: 0, precincts: 0, reg: 0, cast: 0, leader: 0 };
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

    document.getElementById("p5-chart-title").textContent = ru ? "Доля победителя (столбцы) и явка на бумажных УИК (линия)" : "Winner Vote Share (Bars) vs. Paper Precinct Turnout (Line)";
    document.getElementById("p5-unit").textContent = rows.length + " SLICES";
    document.getElementById("p5-legend").innerHTML =
      '<span><i class="swatch" style="background:#f04a3a"></i>' + (ru ? "Президентские: лидер %" : "Presidential winner %") + '</span>' +
      '<span><i class="swatch" style="background:#d4941a"></i>' + (ru ? "Госдума: лидер %" : "Duma winner %") + '</span>' +
      '<span><i class="swatch" style="background:#ffffff"></i>' + (ru ? "Явка (УИК) %" : "Paper turnout %") + '</span>';

    var offRows = rows.filter(function (r) { return r.mode === "offline_precincts"; });
    var W = 820, H = 330, ml = 50, mr = 24, mt = 24, mb = 48;
    var pw = W - ml - mr, ph = H - mt - mb;
    var stepX = pw / Math.max(1, offRows.length);
    var cx = function (i) { return ml + stepX * (i + 0.5); };
    var sy = function (y) { return mt + ph - (y / 100) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian Federal Elections 2000 to 2024">'];
    [0, 25, 50, 75, 100].forEach(function (v) {
      var gy = sy(v);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#282825"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11" fill="#b8b8b2">' + v + '%</text>');
    });
    var barW = Math.min(34, stepX * 0.52);
    offRows.forEach(function (r, i) {
      var x = cx(i);
      var yTop = sy(r.leaderPct);
      var col = r.type === "presidential" ? "#f04a3a" : "#d4941a";
      var tip = "<strong>" + r.year + " " + r.type + " (" + r.source + ")</strong><br>Winner: " + esc(r.leaderName || "Leader") + " — " + fmtNum(r.leaderPct, 1) + "%<br>Paper turnout: " + fmtNum(r.turnout, 1) + "%<br>Ballots cast: " + fmtNum(r.cast, 0);
      parts.push('<rect x="' + (x - barW / 2).toFixed(1) + '" y="' + yTop.toFixed(1) + '" width="' + barW.toFixed(1) + '" height="' + (mt + ph - yTop).toFixed(1) + '" fill="' + col + '" fill-opacity="0.9" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph - 8).toFixed(1) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="10.5" font-weight="600" fill="#0d0d0d" pointer-events="none">' + fmtNum(r.leaderPct, 0) + '%</text>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 18) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#ffffff">' + r.year + '</text>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 33) + '" text-anchor="middle" font-family="Oswald,sans-serif" font-size="10.5" letter-spacing="0.06em" fill="#b8b8b2">' + (r.type === "presidential" ? "PRES" : "DUMA") + (r.source === "S19" ? " · S19" : "") + '</text>');
    });
    if (offRows.length > 1) {
      var pT = offRows.map(function (r, i) { return (i ? "L" : "M") + cx(i).toFixed(1) + "," + sy(r.turnout).toFixed(1); }).join(" ");
      parts.push('<path d="' + pT + '" fill="none" stroke="#ffffff" stroke-width="2.6"/>');
    }
    offRows.forEach(function (r, i) {
      var x = cx(i), y = sy(r.turnout);
      var tip = "<strong>" + r.year + " Paper Turnout</strong><br>" + fmtNum(r.turnout, 1) + "% (" + fmtNum(r.cast, 0) + " ballots)";
      parts.push('<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="4.5" fill="#0d0d0d" stroke="#ffffff" stroke-width="2.2" data-tip="' + esc(tip) + '"/>');
    });
    parts.push("</svg>");
    mountSvg("p5-stage", parts.join(""));

    document.getElementById("p5-table").innerHTML =
      '<table><thead><tr><th>Year</th><th>Race</th><th>Channel</th><th>Source</th><th class="num">Precincts</th><th class="num">Ballots Cast</th><th class="num">Turnout</th><th class="num">Leader</th></tr></thead><tbody>' +
      rows.map(function (r) {
        return '<tr><td class="mono"><strong>' + r.year + '</strong></td><td>' + esc(r.type) + '</td><td class="mono">' + esc(r.mode) + '</td>' +
          '<td class="mono">' + (r.source === "S19" ? '<span class="stamp">S19</span>' : esc(r.source)) + '</td>' +
          '<td class="num">' + fmtNum(r.precincts, 0) + '</td><td class="num">' + fmtNum(r.cast, 0) + '</td>' +
          '<td class="num">' + fmtNum(r.turnout, 1) + '%</td><td class="num">' + fmtNum(r.leaderPct, 1) + '%</td></tr>';
      }).join("") + '</tbody></table>';

    document.getElementById("p5-note").textContent = "Source: RED (S18, CC BY 4.0) + Kobak, Shpilkin & Pshenichnikov (S19, full 2004 & 2021 files).";
    rCodeMap.p5 = 'library(svod)\naggregate(cbind(registered_voters, ballots_cast) ~ year + election_type + voting_mode, data = russia_elections, sum)';
    document.getElementById("p5-code").textContent = rCodeMap.p5;
  }

  // ACT III: ERRATA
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
    document.getElementById("err-count").textContent = list.length + " / " + D.errata.length + " LOGGED";
    document.getElementById("err-table-wrap").innerHTML =
      '<table><thead><tr><th>ID</th><th>Dataset</th><th>Territory / Scope</th><th>Kind</th><th>What Printed</th><th>What Really Happened</th><th>Proof</th></tr></thead><tbody>' +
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
      document.getElementById("cat-count").textContent = list.length + " / " + D.catalog.length + " TABLES";
      var base = D.meta.release_base;
      document.getElementById("cat-table-wrap").innerHTML =
        '<table><thead><tr><th>Dataset ID</th><th>Title</th><th>Collection</th><th>Years</th><th class="num">Rows</th><th>License</th><th>Grab It</th></tr></thead><tbody>' +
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
        mlist.length + " / " + D.measures.length + " CODES MATCHED" + (mlist.length > 200 ? " (FIRST 200 SHOWN)" : "");
      document.getElementById("cat-table-wrap").innerHTML =
        '<table><thead><tr><th>Code</th><th>Table</th><th>Rosstat Indicator (RU)</th><th>Unit</th><th class="num">Obs</th><th>Latest</th><th>R</th></tr></thead><tbody>' +
        cap.map(function (m) {
          var cmd = 'svod_get("' + m[0] + '", indicator = "' + m[1] + '")';
          return '<tr><td class="mono"><strong>' + esc(m[1]) + '</strong></td><td class="mono">' + esc(m[0]) + '</td>' +
            '<td>' + esc(m[2]) + '</td><td class="mono">' + esc(m[3]) + '</td>' +
            '<td class="num">' + fmtNum(m[5], 0) + '</td><td class="mono">' + esc(m[6]) + '</td>' +
            '<td><button type="button" class="btn-flat" data-copy-raw="' + esc(cmd) + '">Copy</button></td></tr>';
        }).join("") + '</tbody></table>';
    }
  }

  // ACT V: BUNDLED DATASETS
  function renderBundled() {
    var bundled = [
      ["ussr_century", "1913–1987", century.length, "36 long-run Soviet macro indicators—realized output kept strictly separate from 1987 plan targets."],
      ["ussr_republics", "1979–1990", republics.length, "All 15 Soviet union republics plus union totals across censuses and economic accounts."],
      ["post_soviet_transition", "1990–2025", transition.length, "21 post-Soviet and Eastern European comparators from World Bank WDI & Maddison 2023."],
      ["russia_regions_core", "2001–2024", regions.length, "85 Russian federal subjects across 9 core metrics—already deduplicated out of the box."],
      ["russia_elections", "2000–2024", elections.length, "All 11 national contests from 1.045M precinct sheets, with online DEG kept separate."],
      ["svod_regions_dict", "1922–2025", geoDict.length, "109-row Cyrillic/English/OKTMO/OKATO/ISO/Soviet region crosswalk."]
    ];
    document.getElementById("bundled-table-wrap").innerHTML =
      '<table><thead><tr><th>Dataset</th><th>Years</th><th class="num">Rows</th><th>What\'s inside</th></tr></thead><tbody>' +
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
  document.getElementById("sel-reg-view").addEventListener("change", function (e) { state.regView = e.target.value; renderPlate4(); });
  document.getElementById("sel-reg-yr").addEventListener("change", function (e) { state.regYear = Number(e.target.value); renderPlate4(); });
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
