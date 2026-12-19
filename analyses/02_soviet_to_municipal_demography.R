# Analysis 2: From Late-Soviet Boom to Post-1991 Shock & Municipal Decline (1979-2024)
# Run with svod >= 0.3.0 installed:
#   remotes::install_github("msaule/svod", subdir = "pkg/svod")
library(svod)

# 1. Late-Soviet demographic split (1979 vs 1989 All-Union Censuses)
pop <- subset(ussr_republics, dataset_id == "ussr_population" & entity_level == "republic")
p79 <- subset(pop, period == "1979-01-17")[, c("name_en", "name_ru", "value")]
p89 <- subset(pop, period == "1989-01-12")[, c("name_en", "name_ru", "value")]
cens <- merge(p79, p89, by = c("name_en", "name_ru"), suffixes = c("_1979", "_1989"))
cens$added_k <- cens$value_1989 - cens$value_1979
cens$growth_pct <- round(100 * cens$added_k / cens$value_1979, 1)
cens$share_of_ussr_gain_pct <- round(100 * cens$added_k / sum(cens$added_k), 1)
cens <- cens[order(-cens$growth_pct), ]
print(cens[, c("name_en", "value_1979", "value_1989", "added_k", "growth_pct", "share_of_ussr_gain_pct")])

# 2. Post-1991 life expectancy collapse & years to recover to 1990 baseline
focus_iso <- c("RUS", "EST", "LVA", "LTU", "POL", "UKR", "BLR", "KAZ", "UZB", "GEO")
le_shock <- do.call(rbind, lapply(focus_iso, function(code) {
  d <- subset(post_soviet_transition, iso3 == code & !is.na(life_expectancy))
  d <- d[order(d$year), ]
  le90 <- d$life_expectancy[d$year == 1990L][1L]
  pre2005 <- subset(d, year >= 1990L & year <= 2005L)
  trough_idx <- which.min(pre2005$life_expectancy)
  trough_yr <- pre2005$year[trough_idx]
  trough_val <- pre2005$life_expectancy[trough_idx]
  after_trough <- subset(d, year > trough_yr & life_expectancy >= le90)
  recov_yr <- if (nrow(after_trough)) after_trough$year[1L] else NA_integer_
  latest <- d[nrow(d), ]
  data.frame(
    iso3 = code,
    country = d$country[1L],
    le_1990 = round(le90, 2),
    trough_year = trough_yr,
    le_trough = round(trough_val, 2),
    drop_years = round(trough_val - le90, 2),
    recovered_year = recov_yr,
    le_latest = round(latest$life_expectancy, 2),
    latest_year = latest$year,
    stringsAsFactors = FALSE
  )
}))
le_shock <- le_shock[order(le_shock$drop_years), ]
print(le_shock)

# 3. Russian municipal demography (2018-2023): one-line 8-table join via svod_municipal_panel()
mp <- svod_municipal_panel(years = 2018:2023, check_balance = FALSE, quiet = TRUE)
mun_summary <- do.call(rbind, lapply(2018:2023, function(y) {
  d <- subset(mp, year == y & !is.na(births) & !is.na(deaths))
  nat <- d$births - d$deaths
  data.frame(
    year = y,
    municipalities = nrow(d),
    total_births = round(sum(d$births, na.rm = TRUE), 0),
    total_deaths = round(sum(d$deaths, na.rm = TRUE), 0),
    natural_balance = round(sum(nat, na.rm = TRUE), 0),
    shrinking_mun_pct = round(100 * mean(nat < 0), 1),
    stringsAsFactors = FALSE
  )
}))
print(mun_summary)
