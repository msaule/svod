(function () {
  "use strict";

  var A = window.SVOD_ANALYSES;
  if (!A) return;

  var state = { lang: "en" };

  var I18N = {
    en: {
      nav_home: "← Archive",
      nav_a4: "01. WWII Scar",
      nav_a5: "02. Rates & Ruble",
      nav_a6: "03. Trade Pivot",
      nav_a1: "04. 17T Ghost",
      nav_a2: "05. Municipalities",
      nav_a3: "06. Elections",
      hero_l1: "SIX REAL QUESTIONS,",
      hero_l2: "40 LINES OF R EACH",
      hero_lede: "WWII demographics, wartime central banking, COMECON-to-China trade, regional inequality, shrinking towns, and precinct elections. Every single chart and number below came straight from running the six R scripts in our repo with svod 0.3.0. Copy any script and reproduce it locally.",
      jump_4: "1. WWII Gender Scar",
      jump_5: "2. 21% Key Rate & Ruble",
      jump_6: "3. Cuba → China Trade",
      jump_1: "4. 17T RUB Ghost",
      jump_2: "5. 91.3% Shrinking",
      jump_3: "6. +41pp DEG Gap",
      copy_script: "Copy Full R Script",
      copied: "Copied",
      show_full_r: "Full runnable R script",
      a4_tag: "01 · Historical Demography",
      a4_title: "The Scar of WWII in Soviet Gender Ratios",
      a4_p1: "Pull one 160-row Goskomstat table and you can literally see the Eastern Front burned into Soviet demographics. In 1959, Estonia had 78.1 men per 100 women, Ukraine had 79.7 (4.72 million fewer men than women), and the RSFSR had 12.68 million fewer men than women.",
      a4_p2: "Meanwhile, far from the front lines in Central Asia, Tajikistan sat at 95.0 men per 100 women. Even 42 years after 1945, in 1987, the USSR still carried a 16.68-million male deficit.",
      a4_c1_h: "Men per 100 Women Across All 15 Republics: 1959 Scar → 1987 Recovery",
      a4_leg1: "1959 Census (14 yrs after WWII)",
      a4_leg2: "1987 Benchmark (42 yrs after WWII)",
      a4_t_h: "USSR-Wide Male Deficit Over Half a Century (1940–1987)",
      a5_tag: "02 · Macro & Central Banking",
      a5_title: "Every Russian Monetary Crisis on One Chart",
      a5_p1: "Join BIS policy rates and USD/RUB exchange rates in two lines of R and you get 263 consecutive months right through November 2026. Watch the Central Bank slam the brakes across five separate regimes: 13% in 2008, 17% in Dec 2014, emergency 20% in Feb 2022, and 21% in late 2024.",
      a5_p2: "Hover anywhere across the chart to read both the exact monthly CBR key rate and average RUB/USD exchange rate side by side.",
      a5_c1_h: "CBR Policy Rate (%) & Ruble Exchange Rate (RUB / USD), 2005–2026",
      a5_leg1: "CBR Policy Rate (% / yr, left axis)",
      a5_leg2: "USD/RUB Exchange Rate (right axis)",
      a5_t_h: "Five Monetary Shock Peaks (2008–2026)",
      a6_tag: "03 · International Trade",
      a6_title: "From East Germany & Cuba to China",
      a6_p1: "In 1989, the USSR's top six trade partners were East Germany (9.8%), Bulgaria (9.6%), Poland (9.4%), Czechoslovakia (9.1%), Hungary (6.4%), and Cuba (5.5%)—ahead of West Germany and Finland. China wasn't even in the top ten.",
      a6_p2: "Jump to rus_trade_partners (1996–2021): watch Ukraine collapse from a top partner to near zero after 2014 while China surges to $141.4 billion (18.0% of all Russian trade)—more than double Germany's share.",
      a6_c1_h: "Share of Total Russian Foreign Trade by Partner (1996–2021)",
      a6_t_h: "Side-by-Side: Top Trade Partners of USSR (1989) vs. Russia (2021)",
      a1_tag: "04 · Regional Economics",
      a1_title: "The 17-Trillion-Ruble Ghost & Quiet Revisions",
      a1_p1: "Sum raw Rosstat regional GRP without thinking and you'll accidentally invent 17.21 trillion rubles (+10.96%) of fake economy in 2023 alone—because Tyumen and Arkhangelsk appear twice, once with their Arctic oil okrugs and once without.",
      a1_p2: "Then run svod_compare_vintages() between Rosstat's 2000–2021 vintage and its newer 2001–2023 release: 84 regional cells quietly shifted by +602.9 billion rubles net (Moscow's 2020 GRP alone jumped +404 billion), while 60 ambiguous OKTMO keys silently blow up naive merges.",
      a1_c1_h: "Actual Russian GRP vs. Phantom Double-Counted GRP (2015–2023)",
      a1_leg1: "Real deduplicated GRP (85 subjects)",
      a1_leg2: "Phantom nested double-count (Tyumen + Arkhangelsk)",
      a1_t_h: "Biggest Quiet Rosstat Revisions Between V1 (2021) and V2 (2023)",
      a2_tag: "05 · Municipal Demography",
      a2_title: "From Soviet Boom to 91.3% Shrinking Towns",
      a2_p1: "Stitch three svod layers together and you watch a 45-year demographic inversion in real time. In the 1980s, Central Asia generated 37.9% of the entire USSR's population gain. After 1991, Russian life expectancy plunged 4.42 years and took 21 years—until 2011—just to get back to 1990.",
      a2_p2: "Drop down to Russia's 2,263 individual municipalities with svod_municipal_panel(2018:2023): 81.9% were already losing people naturally before COVID. In 2021, municipal deaths surged to 2.39 million against 1.37 million births—a 1.02-million single-year natural loss across 91.3% of all municipalities.",
      a2_c1_h: "Russian Municipal Births vs. Deaths & Share Shrinking (2018–2023)",
      a2_leg1: "Live births (millions)",
      a2_leg2: "Deaths (millions)",
      a2_t_h: "How Long It Took to Recover to 1990 Life Expectancy",
      a3_tag: "06 · Electoral Forensics",
      a3_title: "Quadrupled Spread & The +41-Point Online Gap",
      a3_p1: "In the 2000 presidential race, Russia's 83 baseline regions clustered tightly: the interquartile range of regional turnout was just 4.3 percentage points. By 2021 that spread had quadrupled to 17.2 points, with regions stretching from 37.0% to 94.4%.",
      a3_p2: "Keeping remote electronic voting (DEG) separate exposes why mixing channels ruins comparisons: in 2021 Duma races, online turnout hit 92.4% versus 51.4% on paper (+41.0 pp); in 2024, 8.06 million online ballots logged 95.5% turnout versus 75.0% in physical precincts.",
      a3_c1_h: "Cross-Regional Turnout Spread (Min–Max Range, IQR & National Rate, 2000–2024)",
      a3_leg1: "Min–Max regional range & IQR width",
      a3_leg2: "National paper turnout %",
      a3_t_h: "Paper Precincts vs. Online Remote Voting (DEG)"
    },
    ru: {
      nav_home: "← Архив",
      nav_a4: "01. Шрам войны",
      nav_a5: "02. Ставка и рубль",
      nav_a6: "03. Торговля",
      nav_a1: "04. 17 трлн ВРП",
      nav_a2: "05. Муниципалитеты",
      nav_a3: "06. Выборы",
      hero_l1: "ШЕСТЬ РЕАЛЬНЫХ ТЕМ,",
      hero_l2: "ПО 40 СТРОК НА R",
      hero_lede: "След Великой Отечественной в половой структуре СССР, все кризисы ЦБ РФ и рубля до 2026 года, разворот торговли от СЭВ к Китаю, 17 трлн двойного счёта ВРП, 2 263 муниципалитета и миллион избирательных участков. Каждый график построен живым запуском скриптов из репозитория.",
      jump_4: "1. Шрам 1945 года",
      jump_5: "2. Ставка 21% и рубль",
      jump_6: "3. От ГДР и Кубы к Китаю",
      jump_1: "4. +17 трлн ВРП",
      jump_2: "5. 91,3% убыли",
      jump_3: "6. Разрыв ДЭГ +41 п.п.",
      copy_script: "Копировать R-скрипт",
      copied: "Готово",
      show_full_r: "Полный воспроизводимый R-скрипт",
      a4_tag: "01 · Историческая демография",
      a4_title: "Шрам войны в половом составе СССР",
      a4_p1: "Одна таблица Госкомстата на 160 строк — и линия Восточного фронта буквально проступает в цифрах. В 1959 году в Эстонии было 78,1 мужчин на 100 женщин, на Украине — 79,7 (минус 4,72 млн мужчин), а в РСФСР — минус 12,68 млн мужчин.",
      a4_p2: "Тем временем в Таджикистане в тот же год соотношение составляло 95,0 мужчин на 100 женщин. Даже спустя 42 года после войны, в 1987-м, дефицит мужчин в СССР всё ещё составлял 16,68 млн человек.",
      a4_c1_h: "Мужчин на 100 женщин по 15 республикам: 1959 → 1987",
      a4_leg1: "Перепись 1959 (14 лет после войны)",
      a4_leg2: "1987 год (42 года после войны)",
      a4_t_h: "Дефицит мужчин в СССР за полвека (1940–1987)",
      a5_tag: "02 · Макроэкономика и ЦБ",
      a5_title: "Все валютные и процентные кризисы России на одном графике",
      a5_p1: "Соедините ключевую ставку и курс доллара BIS за две строки в R — и получите 263 месяца подряд вплоть до ноября 2026 года: 13% в 2008-м, 17% в декабре 2014-го, экстренные 20% в феврале 2022-го и 21% осенью 2024-го.",
      a5_p2: "Ведите курсором по графику, чтобы увидеть точную ставку ЦБ и средний курс рубля в каждом месяце.",
      a5_c1_h: "Ключевая ставка ЦБ (%) и курс рубля (RUB / USD), 2005–2026",
      a5_leg1: "Ключевая ставка (% годовых, левая ось)",
      a5_leg2: "Курс USD/RUB (правая ось)",
      a5_t_h: "Пять пиков монетарных кризисов (2008–2026)",
      a6_tag: "03 · Внешняя торговля",
      a6_title: "От ГДР и Кубы к Китаю",
      a6_p1: "В 1989 году шестёркой главных торговых партнёров СССР были ГДР (9,8%), Болгария (9,6%), Польша (9,4%), Чехословакия (9,1%), Венгрия (6,4%) и Куба (5,5%) — впереди ФРГ и Финляндии. Китая не было даже в десятке.",
      a6_p2: "Переключаемся на rus_trade_partners (1996–2021): Украина уходит почти в ноль после 2014 года, а Китай вырастает до $141,4 млрд (18,0% всего российского товарооборота) — вдвое больше Германии.",
      a6_c1_h: "Доля крупнейших партнёров в товарообороте России (1996–2021)",
      a6_t_h: "Сравнение: главные партнёры СССР (1989) vs. России (2021)",
      a1_tag: "04 · Региональная экономика",
      a1_title: "17 триллионов призрачного ВРП и пересмотры Росстата",
      a1_p1: "Сложите сырой региональный ВРП Росстата без чистки — и в одном только 2023 году нарисуете себе 17,21 трлн рублей (+10,96%) несуществующей экономики из-за двойного учёта Тюмени и Архангельска.",
      a1_p2: "Прогоните svod_compare_vintages() между винтажом 2000–2021 и свежим 2001–2023: 84 ячейки тихо сдвинулись на +602,9 млрд руб. нетто (Москва за 2020 год — на +404 млрд), а 60 конфликтующих ОКТМО ломают обычный merge().",
      a1_c1_h: "Реальный ВРП России vs. фантомный двойной счёт (2015–2023)",
      a1_leg1: "Очищенный ВРП (85 субъектов)",
      a1_leg2: "Двойной счёт «матрёшек» (Тюмень + Архангельск)",
      a1_t_h: "Крупнейшие пересмотры ВРП между винтажами Росстата V1 и V2",
      a2_tag: "05 · Муниципальная демография",
      a2_title: "От советского бума к 91,3% убывающих муниципалитетов",
      a2_p1: "Склейте три слоя svod: в 1980-е Центральная Азия дала 37,9% всего прироста населения СССР; после 1991 года продолжительность жизни в России упала на 4,42 года и возвращалась к уровню 1990 года 21 год (до 2011-го).",
      a2_p2: "Спуститесь до 2 263 муниципалитетов одной строкой svod_municipal_panel(2018:2023): в 2021 году смертность достигла 2,39 млн против 1,37 млн рождений — естественная убыль охватила 91,3% всех муниципалитетов.",
      a2_c1_h: "Рождения и смерти по муниципалитетам России и доля убывающих (2018–2023)",
      a2_leg1: "Рождения (млн)",
      a2_leg2: "Смерти (млн)",
      a2_t_h: "Сколько лет ушло на возврат к продолжительности жизни 1990 года",
      a3_tag: "06 · Электоральная статистика",
      a3_title: "Разброс вырос вчетверо и +41 п.п. разрыва на ДЭГ",
      a3_p1: "В 2000 году 83 базовых региона России голосовали кучно: межквартильный размах (IQR) явки был всего 4,3 п.п. К 2021 году он вырос вчетверо — до 17,2 п.п. (вилка от 37,0% до 94,4%).",
      a3_p2: "Отдельный учёт ДЭГ показывает разрыв: на думских выборах 2021 года онлайн-явка составила 92,4% против 51,4% на бумаге (+41,0 п.п.); в 2024-м 8,06 млн онлайн-голосов дали 95,5% против 75,0% на участках.",
      a3_c1_h: "Межрегиональный разброс бумажной явки (Min–Max, IQR и итог по стране, 2000–2024)",
      a3_leg1: "Вилка Min–Max и размах IQR",
      a3_leg2: "Общероссийская бумажная явка %",
      a3_t_h: "Бумажные участки vs. дистанционное голосование (ДЭГ)"
    }
  };

  function t(k) { return (I18N[state.lang] && I18N[state.lang][k]) || I18N.en[k] || k; }
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function fmtNum(n, d) {
    if (n == null || isNaN(n)) return "\u2014";
    return Number(n).toLocaleString(state.lang === "ru" ? "ru-RU" : "en-US", {
      maximumFractionDigits: d == null ? 1 : d
    });
  }

  function copyText(txt, btn) {
    var done = function () {
      if (!btn) return;
      var orig = btn.textContent;
      btn.textContent = t("copied");
      btn.classList.add("copied");
      setTimeout(function () { btn.textContent = orig; btn.classList.remove("copied"); }, 1300);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(done, function () { fallbackCopy(txt); done(); });
    } else { fallbackCopy(txt); done(); }
  }
  function fallbackCopy(txt) {
    var ta = document.createElement("textarea");
    ta.value = txt; ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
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
        if (left + 260 > box.width) left = Math.max(6, left - 275);
        tip.style.left = left + "px";
        tip.style.top = Math.max(4, e.clientY - box.top - 14) + "px";
      });
      el.addEventListener("mouseleave", function () { tip.hidden = true; });
    });
    return { stage: stage, svg: svg, tip: tip };
  }

  // ANALYSIS 01 (a4): WWII GENDER SCAR DUMBBELL CHART (1959 -> 1987)
  function renderA4() {
    var ru = state.lang === "ru";
    var reps = A.a4.rep_scar;
    var u59 = A.a4.ussr_sex.filter(function (r) { return r.year === 1959; })[0];
    var u87 = A.a4.ussr_sex.filter(function (r) { return r.year === 1987; })[0];
    document.getElementById("a4-stat").innerHTML =
      '<span class="big-num">−' + fmtNum(u59.male_deficit_k / 1000, 1) + 'M MEN (1959)</span>' +
      '<span class="big-desc">USSR-wide: ' + fmtNum(u59.men_per_100_women, 1) + ' men per 100 women in 1959 · still −' +
      fmtNum(u87.male_deficit_k / 1000, 1) + 'M (' + fmtNum(u87.men_per_100_women, 1) + '/100) in 1987</span>';

    var W = 820, rowH = 26, ml = 165, mr = 82, mt = 18, mb = 34;
    var H = mt + mb + reps.length * rowH;
    var minX = 75, maxX = 105, pw = W - ml - mr;
    var sx = function (v) { return ml + ((v - minX) / (maxX - minX)) * pw; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Men per 100 women across 15 USSR republics 1959 to 1987">'];
    [75, 80, 85, 90, 95, 100].forEach(function (tv) {
      var gx = sx(tv).toFixed(1);
      var is100 = tv === 100;
      parts.push('<line x1="' + gx + '" y1="' + mt + '" x2="' + gx + '" y2="' + (H - mb) + '" stroke="' + (is100 ? "#0d0d0d" : "#dcdcd6") + '" stroke-width="' + (is100 ? "1.8" : "1") + '"' + (is100 ? ' stroke-dasharray="4,3"' : '') + '/>');
      parts.push('<text x="' + gx + '" y="' + (H - 10) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11" font-weight="' + (is100 ? "700" : "500") + '" fill="#0d0d0d">' + tv + '</text>');
    });
    parts.push('<text x="' + (sx(100) - 4).toFixed(1) + '" y="' + (mt - 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="10" fill="#454542">PARITY (100)</text>');

    reps.forEach(function (r, i) {
      var y = mt + 14 + i * rowH;
      var x59 = sx(r.men_per_100_women_1959), x87 = sx(r.men_per_100_women_1987);
      var lbl = ru ? r.territory : r.name_en;
      var tip = "<strong>" + lbl + "</strong><br>1959: " + fmtNum(r.men_per_100_women_1959, 1) + " men/100 women (deficit −" + fmtNum(r.male_deficit_k_1959, 0) + "k)<br>1987: " + fmtNum(r.men_per_100_women_1987, 1) + " men/100 women";
      parts.push('<text x="' + (ml - 10) + '" y="' + (y + 4) + '" text-anchor="end" font-family="IBM Plex Sans,sans-serif" font-size="12.5" font-weight="' + (r.men_per_100_women_1959 < 81 ? "600" : "400") + '" fill="#0d0d0d">' + esc(lbl) + '</text>');
      parts.push('<line x1="' + x59.toFixed(1) + '" y1="' + y + '" x2="' + x87.toFixed(1) + '" y2="' + y + '" stroke="#0d0d0d" stroke-width="2.2" data-tip="' + esc(tip) + '"/>');
      parts.push('<circle cx="' + x59.toFixed(1) + '" cy="' + y + '" r="5" fill="#b8180e" stroke="#ffffff" stroke-width="1.2" data-tip="' + esc(tip) + '"/>');
      parts.push('<rect x="' + (x87 - 4).toFixed(1) + '" y="' + (y - 4) + '" width="8" height="8" fill="#0d0d0d" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + (x87 + 9).toFixed(1) + '" y="' + (y + 4) + '" font-family="IBM Plex Mono,monospace" font-size="10.5" fill="#454542">' + fmtNum(r.men_per_100_women_1959, 1) + '→' + fmtNum(r.men_per_100_women_1987, 1) + '</text>');
    });
    parts.push("</svg>");
    mountSvg("a4-svg-stage", parts.join(""));

    document.getElementById("a4-ussr-table").innerHTML =
      '<table><thead><tr><th>Year</th><th class="num">Men (k)</th><th class="num">Women (k)</th><th class="num">Male Deficit (k)</th><th class="num">Men / 100 Women</th><th class="num">Female %</th></tr></thead><tbody>' +
      A.a4.ussr_sex.map(function (r) {
        return '<tr><td class="mono"><strong>' + r.year + '</strong></td>' +
          '<td class="num">' + fmtNum(r.value_male, 0) + '</td><td class="num">' + fmtNum(r.value_female, 0) + '</td>' +
          '<td class="num" style="color:#b8180e"><strong>−' + fmtNum(r.male_deficit_k, 0) + '</strong></td>' +
          '<td class="num">' + fmtNum(r.men_per_100_women, 1) + '</td><td class="num">' + fmtNum(r.female_pct, 2) + '%</td></tr>';
      }).join("") + '</tbody></table>';
    document.getElementById("a4-code").textContent = A.a4.code;
  }

  // ANALYSIS 02 (a5): DUAL-AXIS RUSSIAN MONETARY CRISES (2005-2026) WITH CROSSHAIR
  function renderA5() {
    var rows = A.a5.macro_monthly;
    var latest = rows[rows.length - 1];
    document.getElementById("a5-stat").innerHTML =
      '<span class="big-num">21.0% · 104 RUB</span>' +
      '<span class="big-desc">Peak CBR rate (Oct 2024) &amp; peak USD/RUB (Mar 2022) · Latest (' + latest.period + '): ' +
      fmtNum(latest.policy_rate_pct, 1) + '% rate, ' + fmtNum(latest.rub_per_usd, 2) + ' RUB/USD</span>';

    var W = 820, H = 370, ml = 50, mr = 54, mt = 26, mb = 38;
    var pw = W - ml - mr, ph = H - mt - mb;
    var sx = function (i) { return ml + (i / Math.max(1, rows.length - 1)) * pw; };
    var syRate = function (v) { return mt + ph - (v / 25) * ph; };
    var syFx = function (v) { return mt + ph - (v / 120) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian CBR key rate and RUB/USD exchange rate 2005 to 2026">'];
    [0, 5, 10, 15, 20, 25].forEach(function (rv) {
      var gy = syRate(rv).toFixed(1);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#282825"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (Number(gy) + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11" fill="#f04a3a">' + rv + '%</text>');
    });
    [0, 30, 60, 90, 120].forEach(function (fv) {
      var gy = syFx(fv).toFixed(1);
      parts.push('<text x="' + (W - mr + 8) + '" y="' + (Number(gy) + 4) + '" text-anchor="start" font-family="IBM Plex Mono,monospace" font-size="11" fill="#b8b8b2">' + fv + '₽</text>');
    });

    // Crisis markers
    var marks = [
      { p: "2014-12", lbl: "2014: 17%" },
      { p: "2022-02", lbl: "2022: 20%" },
      { p: "2024-10", lbl: "2024: 21%" }
    ];
    marks.forEach(function (mk) {
      var idx = rows.findIndex(function (r) { return r.period === mk.p; });
      if (idx >= 0) {
        var x = sx(idx).toFixed(1);
        parts.push('<line x1="' + x + '" y1="' + mt + '" x2="' + x + '" y2="' + (mt + ph) + '" stroke="#f04a3a" stroke-opacity="0.4" stroke-dasharray="3,3"/>');
        parts.push('<text x="' + (Number(x) + 4) + '" y="' + (mt + 11) + '" font-family="IBM Plex Mono,monospace" font-size="10" fill="#f04a3a">' + mk.lbl + '</text>');
      }
    });

    // Year ticks
    for (var yr = 2005; yr <= 2026; yr += 3) {
      var yi = rows.findIndex(function (r) { return r.period === yr + "-01"; });
      if (yi >= 0) {
        parts.push('<text x="' + sx(yi).toFixed(1) + '" y="' + (mt + ph + 20) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11" font-weight="600" fill="#ffffff">' + yr + '</text>');
      }
    }

    var fxPath = "", ratePath = "", startedFx = false, startedRate = false;
    rows.forEach(function (r, i) {
      var x = sx(i).toFixed(1);
      if (r.rub_per_usd != null) {
        fxPath += (startedFx ? " L" : "M") + x + "," + syFx(r.rub_per_usd).toFixed(1);
        startedFx = true;
      }
      if (r.policy_rate_pct != null) {
        ratePath += (startedRate ? " L" : "M") + x + "," + syRate(r.policy_rate_pct).toFixed(1);
        startedRate = true;
      }
    });
    parts.push('<path d="' + fxPath + '" fill="none" stroke="#ffffff" stroke-width="2"/>');
    parts.push('<path d="' + ratePath + '" fill="none" stroke="#f04a3a" stroke-width="2.6"/>');
    parts.push('<line id="a5-xhair" x1="0" y1="' + mt + '" x2="0" y2="' + (mt + ph) + '" stroke="#ffffff" stroke-width="1" stroke-dasharray="3,2" visibility="hidden"/>');
    parts.push('<rect id="a5-hit" x="' + ml + '" y="' + mt + '" width="' + pw + '" height="' + ph + '" fill="transparent" style="cursor:crosshair"/>');
    parts.push("</svg>");

    var m = mountSvg("a5-svg-stage", parts.join(""));
    if (m.svg) {
      var hit = m.svg.querySelector("#a5-hit"), xh = m.svg.querySelector("#a5-xhair");
      hit.addEventListener("mousemove", function (e) {
        var r = m.svg.getBoundingClientRect();
        var svgX = ((e.clientX - r.left) / r.width) * W;
        var idx = Math.max(0, Math.min(rows.length - 1, Math.round(((svgX - ml) / pw) * (rows.length - 1))));
        var row = rows[idx];
        var cx = sx(idx).toFixed(1);
        xh.setAttribute("x1", cx); xh.setAttribute("x2", cx); xh.setAttribute("visibility", "visible");
        m.tip.innerHTML = "<strong>" + row.period + "</strong><br>CBR key rate: <strong style='color:#f04a3a'>" + fmtNum(row.policy_rate_pct, 2) + "%</strong><br>USD/RUB: <strong>" + fmtNum(row.rub_per_usd, 2) + " ₽</strong>";
        m.tip.hidden = false;
        var box = m.stage.getBoundingClientRect();
        var left = e.clientX - box.left + 14;
        if (left + 210 > box.width) left = Math.max(6, left - 225);
        m.tip.style.left = left + "px";
        m.tip.style.top = Math.max(6, e.clientY - box.top - 18) + "px";
      });
      hit.addEventListener("mouseleave", function () { xh.setAttribute("visibility", "hidden"); m.tip.hidden = true; });
    }

    document.getElementById("a5-shock-table").innerHTML =
      '<table><thead><tr><th>Episode</th><th>Peak Rate Month</th><th class="num">Peak Key Rate</th><th>Peak FX Month</th><th class="num">Peak RUB / USD</th></tr></thead><tbody>' +
      A.a5.shocks.map(function (r) {
        return '<tr><td><strong>' + esc(r.episode) + '</strong></td><td class="mono">' + esc(r.peak_rate_period) + '</td>' +
          '<td class="num" style="color:#f04a3a"><strong>' + fmtNum(r.peak_rate_pct, 2) + '%</strong></td>' +
          '<td class="mono">' + esc(r.peak_fx_period) + '</td><td class="num">' + fmtNum(r.peak_rub_per_usd, 2) + ' ₽</td></tr>';
      }).join("") + '</tbody></table>';
    document.getElementById("a5-code").textContent = A.a5.code;
  }

  // ANALYSIS 03 (a6): SOVIET (1989) -> RUSSIA (1996-2021) TRADE REALIGNMENT
  function renderA6() {
    var ts = A.a6.pivot_ts;
    var partners = [
      { name: "China", col: "#b8180e" },
      { name: "Germany", col: "#0d0d0d" },
      { name: "Ukraine", col: "#0e6b6b" },
      { name: "Netherlands", col: "#b57600" },
      { name: "Belarus", col: "#5c347a" },
      { name: "USA", col: "#2c5282" }
    ];
    document.getElementById("a6-stat").innerHTML =
      '<span class="big-num">18.0% CHINA</span>' +
      '<span class="big-desc">$141.4B turnover in 2021 (more than 2× Germany) · In 1989 USSR, East Germany (9.8%) &amp; Cuba (5.5%) beat China</span>';

    document.getElementById("a6-legend").innerHTML = partners.map(function (p) {
      return '<span><i class="swatch" style="background:' + p.col + '"></i>' + esc(p.name) + '</span>';
    }).join("");

    var W = 820, H = 360, ml = 50, mr = 82, mt = 20, mb = 38;
    var pw = W - ml - mr, ph = H - mt - mb;
    var sx = function (yr) { return ml + ((yr - 1996) / (2021 - 1996)) * pw; };
    var sy = function (v) { return mt + ph - (v / 20) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Share of Russian trade by partner 1996 to 2021">'];
    [0, 5, 10, 15, 20].forEach(function (tv) {
      var gy = sy(tv).toFixed(1);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#cfcfc9"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (Number(gy) + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11" fill="#454542">' + tv + '%</text>');
    });
    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="2.5"/>');
    [1996, 2000, 2005, 2010, 2014, 2021].forEach(function (yr) {
      parts.push('<text x="' + sx(yr).toFixed(1) + '" y="' + (mt + ph + 20) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#0d0d0d">' + yr + '</text>');
    });
    var x14 = sx(2014).toFixed(1);
    parts.push('<line x1="' + x14 + '" y1="' + mt + '" x2="' + x14 + '" y2="' + (mt + ph) + '" stroke="#b8180e" stroke-opacity="0.35" stroke-dasharray="3,3"/>');

    var seriesMap = {};
    var endLabels = [];
    partners.forEach(function (p) {
      var s = ts.filter(function (r) { return r.category === p.name; }).sort(function (a, b) { return a.year - b.year; });
      if (!s.length) return;
      seriesMap[p.name] = {};
      s.forEach(function (r) { seriesMap[p.name][r.year] = r; });
      var path = s.map(function (r, i) { return (i ? "L" : "M") + sx(r.year).toFixed(1) + "," + sy(r.share_pct).toFixed(1); }).join(" ");
      parts.push('<path d="' + path + '" fill="none" stroke="' + p.col + '" stroke-width="' + (p.name === "China" ? "3.4" : "2.1") + '"/>');
      var last = s[s.length - 1];
      endLabels.push({ name: p.name, col: p.col, x: sx(last.year) + 7, y: sy(last.share_pct) });
    });
    endLabels.sort(function (a, b) { return a.y - b.y; });
    for (var li = 1; li < endLabels.length; li++) {
      if (endLabels[li].y - endLabels[li - 1].y < 14) endLabels[li].y = endLabels[li - 1].y + 14;
    }
    endLabels.forEach(function (lb) {
      parts.push('<text x="' + lb.x.toFixed(1) + '" y="' + (lb.y + 4).toFixed(1) + '" font-family="Oswald,sans-serif" font-size="12.5" font-weight="700" fill="' + lb.col + '">' + esc(lb.name.toUpperCase()) + '</text>');
    });
    parts.push('<line id="a6-xhair" x1="0" y1="' + mt + '" x2="0" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="1.2" stroke-dasharray="3,2" visibility="hidden"/>');
    parts.push('<rect id="a6-hit" x="' + ml + '" y="' + mt + '" width="' + pw + '" height="' + ph + '" fill="transparent" style="cursor:crosshair"/>');
    parts.push("</svg>");

    var m6 = mountSvg("a6-svg-stage", parts.join(""));
    if (m6.svg) {
      var hit6 = m6.svg.querySelector("#a6-hit"), xh6 = m6.svg.querySelector("#a6-xhair");
      hit6.addEventListener("mousemove", function (e) {
        var r = m6.svg.getBoundingClientRect();
        var svgX = ((e.clientX - r.left) / r.width) * W;
        var yr = Math.max(1996, Math.min(2021, Math.round(1996 + ((svgX - ml) / pw) * (2021 - 1996))));
        var cx = sx(yr).toFixed(1);
        xh6.setAttribute("x1", cx); xh6.setAttribute("x2", cx); xh6.setAttribute("visibility", "visible");
        var list = partners.map(function (p) { return { name: p.name, col: p.col, row: seriesMap[p.name] && seriesMap[p.name][yr] }; })
          .filter(function (x) { return x.row; }).sort(function (a, b) { return b.row.share_pct - a.row.share_pct; });
        if (!list.length) return;
        m6.tip.innerHTML = "<strong>" + yr + "</strong><br>" + list.map(function (x) {
          return x.name + ": " + fmtNum(x.row.share_pct, 1) + "% ($" + fmtNum(x.row.turnover_bn_usd, 1) + "B)";
        }).join("<br>");
        m6.tip.hidden = false;
        var box = m6.stage.getBoundingClientRect();
        var left = e.clientX - box.left + 14;
        if (left + 230 > box.width) left = Math.max(6, left - 245);
        m6.tip.style.left = left + "px";
        m6.tip.style.top = Math.max(6, e.clientY - box.top - 18) + "px";
      });
      hit6.addEventListener("mouseleave", function () { xh6.setAttribute("visibility", "hidden"); m6.tip.hidden = true; });
    }

    // Side-by-side Top 8 USSR 1989 vs Russia 2021 table
    var ussrEn = {
      "Германская Демократическая Республика": "East Germany (GDR)",
      "Болгария": "Bulgaria",
      "Польша": "Poland",
      "Чехословакия": "Czechoslovakia",
      "Венгрия": "Hungary",
      "Куба": "Cuba",
      "Федеративная Республика Германия": "West Germany (FRG)",
      "Румыния": "Romania",
      "Югославия": "Yugoslavia",
      "Финляндия": "Finland"
    };
    var u89 = A.a6.top_ussr_89.slice(0, 8), r21 = A.a6.top_rus_21.slice(0, 8);
    var tRows = [];
    for (var k = 0; k < 8; k++) {
      var u = u89[k], rv = r21[k];
      var uName = state.lang === "ru" ? u.category : (ussrEn[u.category] || u.category);
      tRows.push('<tr><td class="mono">#' + (k + 1) + '</td><td><strong>' + esc(uName) + '</strong></td>' +
        '<td class="num">' + fmtNum(u.share_pct, 1) + '%</td><td><strong>' + esc(rv.category) + '</strong></td>' +
        '<td class="num" style="color:' + (k === 0 ? "#b8180e" : "#0d0d0d") + '"><strong>' + fmtNum(rv.share_pct, 1) + '% ($' + fmtNum(rv.turnover_bn_usd, 1) + 'B)</strong></td></tr>');
    }
    document.getElementById("a6-compare-table").innerHTML =
      '<table><thead><tr><th>Rank</th><th>USSR Top Partner (1989)</th><th class="num">1989 Share</th><th>Russia Top Partner (2021)</th><th class="num">2021 Share &amp; Volume</th></tr></thead><tbody>' +
      tRows.join("") + '</tbody></table>';
    document.getElementById("a6-code").textContent = A.a6.code;
  }

  // ANALYSIS 04 (a1): Stacked Bar Chart (Real GRP + Phantom Double-Count) + Revisions Table
  function renderA1() {
    var rows = A.a1.double_count;
    var last = rows[rows.length - 1];
    document.getElementById("a1-stat").innerHTML =
      '<span class="big-num">+' + fmtNum(last.phantom_trillion_rub, 2) + 'T RUB</span>' +
      '<span class="big-desc">+' + fmtNum(last.overstatement_pct, 2) + '% phantom GRP in ' + last.year + ' · ' +
      fmtNum(A.a1.vintage_summary.revised, 0) + ' revised cells (+' + fmtNum(A.a1.vintage_summary.net_revision / 1000, 1) + 'B RUB net)</span>';

    var W = 820, H = 330, ml = 54, mr = 24, mt = 24, mb = 38;
    var pw = W - ml - mr, ph = H - mt - mb;
    var maxY = 200;
    var sy = function (v) { return mt + ph - (v / maxY) * ph; };
    var step = pw / rows.length, bw = Math.min(46, step * 0.56);

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Real vs phantom Russian GRP 2015 to 2023">'];
    [0, 50, 100, 150, 200].forEach(function (tv) {
      var gy = sy(tv);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#dcdcd6"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11.5" fill="#454542">' + tv + 'T</text>');
    });
    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="2.5"/>');
    rows.forEach(function (r, i) {
      var cx = ml + step * (i + 0.5);
      var yClean = sy(r.clean_trillion_rub), yRaw = sy(r.raw_trillion_rub);
      var tip = "<strong>" + r.year + "</strong><br>Clean (85 subjects): " + fmtNum(r.clean_trillion_rub, 2) + "T RUB<br>Raw (87 rows): " + fmtNum(r.raw_trillion_rub, 2) + "T RUB<br>Phantom: +" + fmtNum(r.phantom_trillion_rub, 2) + "T (+" + fmtNum(r.overstatement_pct, 1) + "%)";
      parts.push('<rect x="' + (cx - bw / 2).toFixed(1) + '" y="' + yClean.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + (mt + ph - yClean).toFixed(1) + '" fill="#0d0d0d" data-tip="' + esc(tip) + '"/>');
      parts.push('<rect x="' + (cx - bw / 2).toFixed(1) + '" y="' + yRaw.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + (yClean - yRaw).toFixed(1) + '" fill="#b8180e" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + cx.toFixed(1) + '" y="' + (yRaw - 6).toFixed(1) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="10.5" font-weight="600" fill="#b8180e">+' + fmtNum(r.phantom_trillion_rub, 1) + 'T</text>');
      parts.push('<text x="' + cx.toFixed(1) + '" y="' + (mt + ph + 20) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="12" font-weight="600" fill="#0d0d0d">' + r.year + '</text>');
    });
    parts.push("</svg>");
    mountSvg("a1-svg-stage", parts.join(""));

    document.getElementById("a1-rev-table").innerHTML =
      '<table><thead><tr><th>OKTMO</th><th>Region</th><th>Year</th><th class="num">V1 (M RUB)</th><th class="num">V2 (M RUB)</th><th class="num">Revision</th><th class="num">%</th></tr></thead><tbody>' +
      A.a1.top_revisions.map(function (r) {
        return '<tr><td class="mono">' + esc(r.oktmo) + '</td><td><strong>' + esc(r.region_en) + '</strong></td><td class="mono">' + r.year + '</td>' +
          '<td class="num">' + fmtNum(r.v1_value, 0) + '</td><td class="num">' + fmtNum(r.v2_value, 0) + '</td>' +
          '<td class="num" style="color:' + (r.diff >= 0 ? "#0d0d0d" : "#b8180e") + '">' + (r.diff >= 0 ? "+" : "") + fmtNum(r.diff, 1) + '</td>' +
          '<td class="num">' + (r.pct_diff >= 0 ? "+" : "") + fmtNum(r.pct_diff, 2) + '%</td></tr>';
      }).join("") + '</tbody></table>';
    document.getElementById("a1-code").textContent = A.a1.code;
  }

  // ANALYSIS 05 (a2): Municipal Births vs Deaths + Life Expectancy Recovery Table
  function renderA2() {
    var rows = A.a2.municipal;
    var peak = rows.filter(function (r) { return r.year === 2021; })[0] || rows[0];
    document.getElementById("a2-stat").innerHTML =
      '<span class="big-num">91.3% SHRINKING</span>' +
      '<span class="big-desc">2021 COVID peak: ' + fmtNum(peak.total_deaths / 1e6, 2) + 'M deaths vs ' + fmtNum(peak.total_births / 1e6, 2) + 'M births (' + fmtNum(peak.natural_balance / 1e6, 2) + 'M natural balance)</span>';

    var W = 820, H = 330, ml = 56, mr = 24, mt = 28, mb = 44;
    var pw = W - ml - mr, ph = H - mt - mb;
    var maxY = 2.6;
    var sy = function (v) { return mt + ph - (v / maxY) * ph; };
    var step = pw / rows.length, bw = Math.min(34, step * 0.30);

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Russian municipal births vs deaths 2018 to 2023">'];
    [0, 0.5, 1.0, 1.5, 2.0, 2.5].forEach(function (tv) {
      var gy = sy(tv);
      parts.push('<line x1="' + ml + '" y1="' + gy.toFixed(1) + '" x2="' + (W - mr) + '" y2="' + gy.toFixed(1) + '" stroke="#282825"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11" fill="#b8b8b2">' + tv.toFixed(1) + 'M</text>');
    });
    rows.forEach(function (r, i) {
      var cx = ml + step * (i + 0.5);
      var bM = r.total_births / 1e6, dM = r.total_deaths / 1e6;
      var tip = "<strong>" + r.year + " (" + fmtNum(r.municipalities, 0) + " municipalities)</strong><br>Births: " + fmtNum(r.total_births, 0) + "<br>Deaths: " + fmtNum(r.total_deaths, 0) + "<br>Natural balance: " + fmtNum(r.natural_balance, 0) + "<br>Shrinking: " + fmtNum(r.shrinking_mun_pct, 1) + "%";
      parts.push('<rect x="' + (cx - bw - 2).toFixed(1) + '" y="' + sy(bM).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + (mt + ph - sy(bM)).toFixed(1) + '" fill="#ffffff" data-tip="' + esc(tip) + '"/>');
      parts.push('<rect x="' + (cx + 2).toFixed(1) + '" y="' + sy(dM).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + (mt + ph - sy(dM)).toFixed(1) + '" fill="#f04a3a" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + cx.toFixed(1) + '" y="' + (sy(dM) - 8).toFixed(1) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="10.5" font-weight="600" fill="#f04a3a">' + fmtNum(r.shrinking_mun_pct, 1) + '% ↓</text>');
      parts.push('<text x="' + cx.toFixed(1) + '" y="' + (mt + ph + 19) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="12" font-weight="600" fill="#ffffff">' + r.year + '</text>');
      parts.push('<text x="' + cx.toFixed(1) + '" y="' + (mt + ph + 35) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="10" fill="#b8b8b2">' + fmtNum(r.natural_balance / 1e3, 0) + 'k</text>');
    });
    parts.push("</svg>");
    mountSvg("a2-svg-stage", parts.join(""));

    document.getElementById("a2-shock-table").innerHTML =
      '<table><thead><tr><th>Country</th><th class="num">1990</th><th class="num">Trough</th><th class="num">Drop (yrs)</th><th class="num">Recovered</th><th class="num">2024</th></tr></thead><tbody>' +
      A.a2.life_shock.map(function (r) {
        return '<tr><td><strong>' + esc(r.country) + '</strong> <span class="mono">(' + r.iso3 + ')</span></td>' +
          '<td class="num">' + fmtNum(r.le_1990, 2) + '</td>' +
          '<td class="num">' + fmtNum(r.le_trough, 2) + ' (' + r.trough_year + ')</td>' +
          '<td class="num" style="color:#f04a3a">' + fmtNum(r.drop_years, 2) + '</td>' +
          '<td class="num"><strong>' + esc(r.recovered_year) + '</strong></td>' +
          '<td class="num">' + fmtNum(r.le_latest, 2) + '</td></tr>';
      }).join("") + '</tbody></table>';
    document.getElementById("a2-code").textContent = A.a2.code;
  }

  // ANALYSIS 06 (a3): Regional Turnout Spread + Paper vs DEG Table
  function renderA3() {
    var rows = A.a3.spread;
    var deg24 = A.a3.deg_compare[1];
    document.getElementById("a3-stat").innerHTML =
      '<span class="big-num">4.3 → 17.2 PP</span>' +
      '<span class="big-desc">Regional turnout IQR quadrupled (2000 → 2021) · Online DEG hit ' + fmtNum(deg24.online_turnout_pct, 1) + '% in 2024 (' + fmtNum(deg24.online_ballots / 1e6, 2) + 'M ballots)</span>';

    var W = 820, H = 330, ml = 50, mr = 24, mt = 24, mb = 48;
    var pw = W - ml - mr, ph = H - mt - mb;
    var step = pw / rows.length;
    var cx = function (i) { return ml + step * (i + 0.5); };
    var sy = function (v) { return mt + ph - (v / 100) * ph; };

    var parts = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Cross-regional turnout spread 2000 to 2024">'];
    [0, 25, 50, 75, 100].forEach(function (tv) {
      var gy = sy(tv);
      parts.push('<line x1="' + ml + '" y1="' + gy + '" x2="' + (W - mr) + '" y2="' + gy + '" stroke="#dcdcd6"/>');
      parts.push('<text x="' + (ml - 8) + '" y="' + (gy + 4) + '" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="11" fill="#454542">' + tv + '%</text>');
    });
    parts.push('<line x1="' + ml + '" y1="' + (mt + ph) + '" x2="' + (W - mr) + '" y2="' + (mt + ph) + '" stroke="#0d0d0d" stroke-width="2.5"/>');
    rows.forEach(function (r, i) {
      var x = cx(i);
      var yMin = sy(r.turnout_min_pct), yMax = sy(r.turnout_max_pct), yNat = sy(r.national_turnout_pct);
      var tip = "<strong>" + r.year + " " + r.election_type + " (" + r.source_id + ")</strong><br>National paper turnout: " + fmtNum(r.national_turnout_pct, 1) + "%<br>Regional min–max: " + fmtNum(r.turnout_min_pct, 1) + "% – " + fmtNum(r.turnout_max_pct, 1) + "%<br>Regional IQR: " + fmtNum(r.turnout_iqr_pp, 1) + " pp<br>Precincts: " + fmtNum(r.precincts, 0);
      parts.push('<line x1="' + x.toFixed(1) + '" y1="' + yMax.toFixed(1) + '" x2="' + x.toFixed(1) + '" y2="' + yMin.toFixed(1) + '" stroke="#0d0d0d" stroke-width="2.5" data-tip="' + esc(tip) + '"/>');
      parts.push('<line x1="' + (x - 7).toFixed(1) + '" y1="' + yMax.toFixed(1) + '" x2="' + (x + 7).toFixed(1) + '" y2="' + yMax.toFixed(1) + '" stroke="#0d0d0d" stroke-width="2"/>');
      parts.push('<line x1="' + (x - 7).toFixed(1) + '" y1="' + yMin.toFixed(1) + '" x2="' + (x + 7).toFixed(1) + '" y2="' + yMin.toFixed(1) + '" stroke="#0d0d0d" stroke-width="2"/>');
      var halfIqr = (r.turnout_iqr_pp / 200) * ph;
      parts.push('<rect x="' + (x - 9).toFixed(1) + '" y="' + (yNat - halfIqr).toFixed(1) + '" width="18" height="' + (halfIqr * 2).toFixed(1) + '" fill="#0d0d0d" fill-opacity="0.16" data-tip="' + esc(tip) + '"/>');
      parts.push('<circle cx="' + x.toFixed(1) + '" cy="' + yNat.toFixed(1) + '" r="5.5" fill="#b8180e" stroke="#ffffff" stroke-width="1.5" data-tip="' + esc(tip) + '"/>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 18) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="11.5" font-weight="600" fill="#0d0d0d">' + r.year + '</text>');
      parts.push('<text x="' + x.toFixed(1) + '" y="' + (mt + ph + 33) + '" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="10" fill="#454542">IQR ' + fmtNum(r.turnout_iqr_pp, 0) + '</text>');
    });
    parts.push("</svg>");
    mountSvg("a3-svg-stage", parts.join(""));

    document.getElementById("a3-deg-table").innerHTML =
      '<table><thead><tr><th>Year</th><th class="num">DEG Rows</th><th class="num">DEG Ballots</th><th class="num">DEG Turnout</th><th class="num">Paper</th><th class="num">Gap</th><th class="num">Leader (DEG vs Paper)</th></tr></thead><tbody>' +
      A.a3.deg_compare.map(function (r) {
        var gap = r.online_turnout_pct - r.offline_turnout_pct;
        return '<tr><td class="mono" style="white-space:nowrap"><strong>' + r.year + '</strong></td>' +
          '<td class="num">' + r.online_rows + '</td>' +
          '<td class="num">' + fmtNum(r.online_ballots, 0) + '</td>' +
          '<td class="num" style="color:#b8180e"><strong>' + fmtNum(r.online_turnout_pct, 1) + '%</strong></td>' +
          '<td class="num">' + fmtNum(r.offline_turnout_pct, 1) + '%</td>' +
          '<td class="num"><strong>+' + fmtNum(gap, 1) + ' pp</strong></td>' +
          '<td class="num">' + fmtNum(r.online_leader_pct, 1) + '% vs ' + fmtNum(r.offline_leader_pct, 1) + '%</td></tr>';
      }).join("") + '</tbody></table>';
    document.getElementById("a3-code").textContent = A.a3.code;
  }

  function applyLang() {
    document.documentElement.lang = state.lang;
    document.getElementById("lang-toggle").textContent = state.lang === "en" ? "RU" : "EN";
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    renderA4();
    renderA5();
    renderA6();
    renderA1();
    renderA2();
    renderA3();
  }

  document.getElementById("lang-toggle").addEventListener("click", function () {
    state.lang = state.lang === "en" ? "ru" : "en";
    applyLang();
  });
  document.getElementById("a4-copy-btn").addEventListener("click", function (e) { copyText(A.a4.code, e.currentTarget); });
  document.getElementById("a5-copy-btn").addEventListener("click", function (e) { copyText(A.a5.code, e.currentTarget); });
  document.getElementById("a6-copy-btn").addEventListener("click", function (e) { copyText(A.a6.code, e.currentTarget); });
  document.getElementById("a1-copy-btn").addEventListener("click", function (e) { copyText(A.a1.code, e.currentTarget); });
  document.getElementById("a2-copy-btn").addEventListener("click", function (e) { copyText(A.a2.code, e.currentTarget); });
  document.getElementById("a3-copy-btn").addEventListener("click", function (e) { copyText(A.a3.code, e.currentTarget); });

  applyLang();
})();
