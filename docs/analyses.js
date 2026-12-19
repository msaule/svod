(function () {
  "use strict";

  var A = window.SVOD_ANALYSES;
  if (!A) return;

  var state = { lang: "en" };

  var I18N = {
    en: {
      nav_home: "← Archive",
      nav_a1: "01. Matryoshka & Revisions",
      nav_a2: "02. Demography (1979–2024)",
      nav_a3: "03. Elections & DEG",
      hero_l1: "WHAT YOU CAN BUILD",
      hero_l2: "IN 40 LINES OF R",
      hero_lede: "Three real empirical notebooks generated straight from svod 0.3.0. Every chart and table below comes directly from running the runnable R scripts in our repository—copy any script, run it locally, and get the exact same numbers.",
      jump_1: "1. 17T RUB Ghost",
      jump_2: "2. 91.3% Shrinking",
      jump_3: "3. +41pp DEG Gap",
      copy_script: "Copy Full R Script",
      copied: "Copied",
      show_full_r: "Full runnable R script",
      a1_tag: "Analysis 01 · Regional Economics",
      a1_title: "The 17-Trillion-Ruble Ghost & Quiet Revisions",
      a1_p1: "Sum raw Rosstat regional GRP without thinking and you'll accidentally invent 17.21 trillion rubles (+10.96%) of fake economy in 2023 alone—because Tyumen and Arkhangelsk appear twice, once with their Arctic oil okrugs and once without.",
      a1_p2: "Then run svod_compare_vintages() between Rosstat's 2000–2021 vintage and its newer 2001–2023 release: 84 regional cells quietly shifted by +602.9 billion rubles net (Moscow's 2020 GRP alone jumped +404 billion), while 60 ambiguous OKTMO keys silently blow up naive merges.",
      a1_c1_h: "Actual Russian GRP vs. Phantom Double-Counted GRP (2015–2023)",
      a1_leg1: "Real deduplicated GRP (85 subjects)",
      a1_leg2: "Phantom nested double-count (Tyumen + Arkhangelsk)",
      a1_t_h: "Biggest Quiet Rosstat Revisions Between V1 (2021) and V2 (2023)",
      a2_tag: "Analysis 02 · Demography",
      a2_title: "From Soviet Boom to 91.3% Shrinking Towns",
      a2_p1: "Stitch three svod layers together and you watch a 45-year demographic inversion in real time. In the 1980s, Central Asia generated 37.9% of the entire USSR's population gain. After 1991, Russian life expectancy plunged 4.42 years and took 21 years—until 2011—just to get back to 1990.",
      a2_p2: "Drop down to Russia's 2,263 individual municipalities with svod_municipal_panel(2018:2023): 81.9% were already losing people naturally before COVID. In 2021, municipal deaths surged to 2.39 million against 1.37 million births—a 1.02-million single-year natural loss across 91.3% of all municipalities.",
      a2_c1_h: "Russian Municipal Births vs. Deaths & Share Shrinking (2018–2023)",
      a2_leg1: "Live births (millions)",
      a2_leg2: "Deaths (millions)",
      a2_t_h: "How Long It Took to Recover to 1990 Life Expectancy",
      a3_tag: "Analysis 03 · Elections",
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
      nav_a1: "01. Матрёшки и пересмотры",
      nav_a2: "02. Демография (1979–2024)",
      nav_a3: "03. Выборы и ДЭГ",
      hero_l1: "ЧТО МОЖНО ПОСЧИТАТЬ",
      hero_l2: "ЗА 40 СТРОК НА R",
      hero_lede: "Три живых исследования, прогнанных напрямую через пакет svod 0.3.0. Каждый график и таблица ниже получены запуском скриптов из репозитория — скопируйте любой код и получите те же цифры у себя.",
      jump_1: "1. +17 трлн фантомного ВРП",
      jump_2: "2. 91,3% вымирающих районов",
      jump_3: "3. Разрыв ДЭГ +41 п.п.",
      copy_script: "Копировать R-скрипт",
      copied: "Готово",
      show_full_r: "Полный воспроизводимый R-скрипт",
      a1_tag: "Разбор 01 · Региональная экономика",
      a1_title: "17 триллионов призрачного ВРП и тихие пересмотры Росстата",
      a1_p1: "Сложите сырой региональный ВРП Росстата без чистки — и в одном только 2023 году вы нарисуете себе 17,21 трлн рублей (+10,96%) несуществующей экономики, потому что Тюменская и Архангельская области учтены дважды: с округами и без них.",
      a1_p2: "Дальше прогоните svod_compare_vintages() между винтажом Росстата 2000–2021 и свежим 2001–2023: 84 региональные ячейки тихо сдвинулись на +602,9 млрд руб. нетто (одна Москва за 2020 год выросла на +404 млрд), а 60 конфликтующих кодов ОКТМО молча ломают обычный merge().",
      a1_c1_h: "Реальный ВРП России vs. фантомный двойной счёт (2015–2023)",
      a1_leg1: "Очищенный ВРП (85 субъектов)",
      a1_leg2: "Двойной счёт «матрёшек» (Тюмень + Архангельск)",
      a1_t_h: "Крупнейшие пересмотры ВРП между винтажами Росстата V1 и V2",
      a2_tag: "Разбор 02 · Демография",
      a2_title: "От советского бума к 91,3% убывающих муниципалитетов",
      a2_p1: "Склейте три слоя svod — и перед глазами разворачивается 45-летний демографический переворот. В 1980-е Центральная Азия дала 37,9% всего прироста населения СССР. После 1991 года продолжительность жизни в России рухнула на 4,42 года и возвращалась к уровню 1990 года целых 21 год — до 2011-го.",
      a2_p2: "Спуститесь на уровень 2 263 муниципалитетов одной строкой svod_municipal_panel(2018:2023): 81,9% районов естественно убывали ещё до ковида. В 2021 году смертность подскочила до 2,39 млн против 1,37 млн рождений — естественная убыль превысила миллион человек и охватила 91,3% муниципалитетов.",
      a2_c1_h: "Рождения и смерти по муниципалитетам России и доля убывающих (2018–2023)",
      a2_leg1: "Рождения (млн)",
      a2_leg2: "Смерти (млн)",
      a2_t_h: "Сколько лет ушло на возврат к продолжительности жизни 1990 года",
      a3_tag: "Разбор 03 · Выборы",
      a3_title: "Разброс вырос вчетверо и +41 п.п. разрыва на ДЭГ",
      a3_p1: "В 2000 году 83 базовых региона России голосовали кучно: межквартильный размах (IQR) явки был всего 4,3 процентных пункта. К 2021 году разброс вырос вчетверо — до 17,2 п.п., с вилкой от 37,0% до 94,4%.",
      a3_p2: "Отдельный учёт ДЭГ сразу показывает, почему смешивать каналы нельзя: на думских выборах 2021 года онлайн-явка составила 92,4% против 51,4% на бумаге (+41,0 п.п.), а в 2024 году 8,06 млн онлайн-бюллетеней дали явку 95,5% против 75,0% на обычных участках.",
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
    if (!svg) return;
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
  }

  // ANALYSIS 1: Stacked Bar Chart (Real GRP + Phantom Double-Count) + Revisions Table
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
      var yClean = sy(r.clean_trillion_rub);
      var yRaw = sy(r.raw_trillion_rub);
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

  // ANALYSIS 2: Municipal Births vs Deaths (2018-2023) + Life Expectancy Recovery Table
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

  // ANALYSIS 3: Regional Turnout Spread Range Plot + Paper vs DEG Table
  function renderA3() {
    var rows = A.a3.spread;
    var deg21 = A.a3.deg_compare[0], deg24 = A.a3.deg_compare[1];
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
      // Min-max vertical range line + caps
      parts.push('<line x1="' + x.toFixed(1) + '" y1="' + yMax.toFixed(1) + '" x2="' + x.toFixed(1) + '" y2="' + yMin.toFixed(1) + '" stroke="#0d0d0d" stroke-width="2.5" data-tip="' + esc(tip) + '"/>');
      parts.push('<line x1="' + (x - 7).toFixed(1) + '" y1="' + yMax.toFixed(1) + '" x2="' + (x + 7).toFixed(1) + '" y2="' + yMax.toFixed(1) + '" stroke="#0d0d0d" stroke-width="2"/>');
      parts.push('<line x1="' + (x - 7).toFixed(1) + '" y1="' + yMin.toFixed(1) + '" x2="' + (x + 7).toFixed(1) + '" y2="' + yMin.toFixed(1) + '" stroke="#0d0d0d" stroke-width="2"/>');
      // IQR band centered on national rate (visual width cue)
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
    renderA1();
    renderA2();
    renderA3();
  }

  document.getElementById("lang-toggle").addEventListener("click", function () {
    state.lang = state.lang === "en" ? "ru" : "en";
    applyLang();
  });
  document.getElementById("a1-copy-btn").addEventListener("click", function (e) { copyText(A.a1.code, e.currentTarget); });
  document.getElementById("a2-copy-btn").addEventListener("click", function (e) { copyText(A.a2.code, e.currentTarget); });
  document.getElementById("a3-copy-btn").addEventListener("click", function (e) { copyText(A.a3.code, e.currentTarget); });

  applyLang();
})();
