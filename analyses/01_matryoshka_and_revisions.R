# Analysis 1: The 17-Trillion-Ruble Ghost & Rosstat's Quiet Revisions
# Run with svod >= 0.3.0 installed:
#   remotes::install_github("msaule/svod", subdir = "pkg/svod")
library(svod)

# 1. Pull raw Rosstat V2 regional GRP (ru26_01, indicator Y477110005)
raw_v2 <- svod_get("ru26_01", years = 2015:2023, indicator = "Y477110005", quiet = TRUE)
raw_v2_reg <- subset(raw_v2, tolower(level) == "\u0440\u0435\u0433\u0438\u043e\u043d")
clean_v2_reg <- svod_dedupe_regions(raw_v2_reg, nested = "exclude_parents")

# Compare raw vs deduplicated national GRP sum each year (trillion RUB)
yrs <- sort(unique(raw_v2_reg$year))
double_count_tbl <- do.call(rbind, lapply(yrs, function(y) {
  r_raw <- subset(raw_v2_reg, year == y)
  r_cln <- subset(clean_v2_reg, year == y)
  s_raw <- sum(r_raw$value, na.rm = TRUE) / 1e6
  s_cln <- sum(r_cln$value, na.rm = TRUE) / 1e6
  data.frame(
    year = y,
    raw_rows = nrow(r_raw),
    clean_rows = nrow(r_cln),
    raw_trillion_rub = round(s_raw, 2),
    clean_trillion_rub = round(s_cln, 2),
    phantom_trillion_rub = round(s_raw - s_cln, 2),
    overstatement_pct = round(100 * (s_raw - s_cln) / s_cln, 2),
    stringsAsFactors = FALSE
  )
}))
print(double_count_tbl)

# 2. Compare Rosstat V1 (rus_regions_08, 08010000) vs V2 (ru26_01, Y477110005) over 2001-2020
raw_v1 <- svod_get("rus_regions_08", years = 2001:2020, indicator = "08010000", quiet = TRUE)
raw_v1_reg <- subset(raw_v1, tolower(level) == "\u0440\u0435\u0433\u0438\u043e\u043d")
v2_overlap <- svod_get("ru26_01", years = 2001:2020, indicator = "Y477110005", quiet = TRUE)
v2_overlap_reg <- subset(v2_overlap, tolower(level) == "\u0440\u0435\u0433\u0438\u043e\u043d")

cmp <- svod_compare_vintages(raw_v1_reg, v2_overlap_reg, by = c("oktmo", "year"), value_col = "value")
print(cmp$summary)

# Top 8 largest individual regional GRP revisions (million RUB)
revs <- cmp$revisions[!is.na(cmp$revisions$diff), , drop = FALSE]
revs <- revs[order(-abs(revs$diff)), , drop = FALSE]
revs$region_en <- svod_match_regions(revs$oktmo, to = "name_en")
top_revs <- head(revs[, c("oktmo", "region_en", "year", "v1_value", "v2_value", "diff", "pct_diff")], 8)
print(top_revs)

# 3. Regional GRP per capita inequality across deduplicated russia_regions_core (2001-2023)
ineq_yrs <- sort(unique(russia_regions_core$year[!is.na(russia_regions_core$grp_per_capita_rub)]))
ineq_tbl <- do.call(rbind, lapply(ineq_yrs, function(y) {
  d <- subset(russia_regions_core, year == y & !is.na(grp_per_capita_rub) & grp_per_capita_rub > 0)
  v <- sort(d$grp_per_capita_rub)
  n <- length(v)
  gini <- sum((2 * seq_len(n) - n - 1) * v) / (n * sum(v))
  p90 <- as.numeric(quantile(v, 0.90, names = FALSE))
  p10 <- as.numeric(quantile(v, 0.10, names = FALSE))
  data.frame(
    year = y,
    subjects = n,
    median_grp_pc = round(median(v), 0),
    p90_p10_ratio = round(p90 / p10, 2),
    max_min_ratio = round(max(v) / min(v), 1),
    gini = round(gini, 3),
    stringsAsFactors = FALSE
  )
}))
print(tail(ineq_tbl, 10))
