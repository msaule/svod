# Analysis 3: One Million Precincts — Online Voting (DEG), Regional Spread, and ERR-ELEC-03
# Run with svod >= 0.3.0 installed:
#   remotes::install_github("msaule/svod", subdir = "pkg/svod")
library(svod)

# 1. Cross-regional spread of paper turnout & winner share across 83 baseline regions (2000-2024)
off <- subset(russia_elections, voting_mode == "offline_precincts" & in_83_baseline_scope)
contests <- unique(off[, c("year", "election_type", "source_id")])
contests <- contests[order(contests$year), ]

spread_tbl <- do.call(rbind, lapply(seq_len(nrow(contests)), function(i) {
  yr <- contests$year[i]
  tp <- contests$election_type[i]
  d <- subset(off, year == yr & election_type == tp)
  nat_turn <- 100 * sum(d$ballots_cast, na.rm = TRUE) / sum(d$registered_voters, na.rm = TRUE)
  nat_lead <- 100 * sum(d$leader_votes, na.rm = TRUE) / sum(d$ballots_cast, na.rm = TRUE)
  data.frame(
    year = yr,
    election_type = tp,
    source_id = contests$source_id[i],
    regions = nrow(d),
    precincts = sum(d$precincts, na.rm = TRUE),
    national_turnout_pct = round(nat_turn, 1),
    turnout_iqr_pp = round(IQR(d$turnout_cast_pct, na.rm = TRUE), 1),
    turnout_min_pct = round(min(d$turnout_cast_pct, na.rm = TRUE), 1),
    turnout_max_pct = round(max(d$turnout_cast_pct, na.rm = TRUE), 1),
    national_leader_pct = round(nat_lead, 1),
    leader_iqr_pp = round(IQR(d$leader_share_cast_pct, na.rm = TRUE), 1),
    stringsAsFactors = FALSE
  )
}))
print(spread_tbl)

# 2. Direct comparison: Offline paper precincts vs Online remote voting (DEG) in 2021 & 2024
deg_compare <- do.call(rbind, lapply(c(2021L, 2024L), function(yr) {
  d_on <- subset(russia_elections, year == yr & voting_mode == "online_aggregate")
  d_off <- subset(russia_elections, year == yr & voting_mode == "offline_precincts" & in_83_baseline_scope)
  data.frame(
    year = yr,
    online_rows = nrow(d_on),
    online_ballots = sum(d_on$ballots_cast, na.rm = TRUE),
    online_turnout_pct = round(100 * sum(d_on$ballots_cast, na.rm = TRUE) / sum(d_on$registered_voters, na.rm = TRUE), 1),
    online_leader_pct = round(100 * sum(d_on$leader_votes, na.rm = TRUE) / sum(d_on$ballots_cast, na.rm = TRUE), 1),
    offline_ballots = sum(d_off$ballots_cast, na.rm = TRUE),
    offline_turnout_pct = round(100 * sum(d_off$ballots_cast, na.rm = TRUE) / sum(d_off$registered_voters, na.rm = TRUE), 1),
    offline_leader_pct = round(100 * sum(d_off$leader_votes, na.rm = TRUE) / sum(d_off$ballots_cast, na.rm = TRUE), 1),
    stringsAsFactors = FALSE
  )
}))
print(deg_compare)

# 3. Inspect documented electoral errata (including ERR-ELEC-03)
print(svod_errata("rus_elections_regional")[, c("erratum_id", "kind", "printed_or_raw")])
