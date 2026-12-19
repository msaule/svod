# Analysis 5: Every Russian Monetary Crisis on One Timeline (2005-2026)
# Run with svod >= 0.3.0 installed:
#   remotes::install_github("msaule/svod", subdir = "pkg/svod")
library(svod)

# 1. Fetch monthly Russian Central Bank policy rate & USD/RUB exchange rate from BIS
pol <- svod_get("bis_policy", area = "RU", years = 2005:2026, quiet = TRUE)
fx  <- svod_get("bis_dollar", area = "RU", years = 2005:2026, quiet = TRUE)
fx  <- fx[grepl("Average", fx$measure), , drop = FALSE]

pol_sub <- pol[, c("period", "year", "value")]
names(pol_sub)[3L] <- "policy_rate_pct"
fx_sub  <- fx[, c("period", "value")]
names(fx_sub)[2L] <- "rub_per_usd"

macro_ru <- merge(pol_sub, fx_sub, by = "period", all = TRUE)
macro_ru <- macro_ru[order(macro_ru$period), ]
macro_ru$policy_rate_pct <- round(macro_ru$policy_rate_pct, 2)
macro_ru$rub_per_usd <- round(macro_ru$rub_per_usd, 2)
rownames(macro_ru) <- NULL

# Key monetary shock peaks across modern Russian history
pick_peak <- function(label, start_p, end_p) {
  s <- subset(macro_ru, period >= start_p & period <= end_p)
  p_idx <- which.max(s$policy_rate_pct)
  f_idx <- which.max(s$rub_per_usd)
  data.frame(
    episode = label,
    peak_rate_period = s$period[p_idx],
    peak_rate_pct = s$policy_rate_pct[p_idx],
    peak_fx_period = s$period[f_idx],
    peak_rub_per_usd = s$rub_per_usd[f_idx],
    stringsAsFactors = FALSE
  )
}

shock_tbl <- rbind(
  pick_peak("2008-2009 Global Financial Crisis", "2008-07", "2009-12"),
  pick_peak("2014-2016 Oil & Sanctions Shock",   "2014-01", "2016-06"),
  pick_peak("2020 COVID Oil Crash",              "2020-01", "2020-12"),
  pick_peak("2022 Emergency Wartime Hike",       "2022-01", "2022-12"),
  pick_peak("2023-2026 Inflation & 21% Rate Era","2023-07", "2026-12")
)
print(shock_tbl)
print(tail(macro_ru, 12))
