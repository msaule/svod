test_that("ussr_century cleanly separates reported observations from 1987 plan figures", {
  expect_true(is.data.frame(ussr_century))
  expect_equal(nrow(ussr_century), 292L)
  expect_equal(sum(ussr_century$basis == "reported" & !is.na(ussr_century$value)), 263L)
  expect_equal(sum(ussr_century$basis == "plan" & !is.na(ussr_century$value)), 22L)
  expect_equal(sum(is.na(ussr_century$value)), 7L)
  # 1913 social structure shares and missingness are preserved faithfully
  w13 <- subset(ussr_century, measure_en == "Workers and employees share" & year == 1913L)
  expect_equal(w13$value, 17.0)
  expect_equal(w13$basis, "reported")
  k13 <- subset(ussr_century, measure_en == "Collective farm peasantry share" & year == 1913L)
  expect_true(is.na(k13$value))
})

test_that("russia_elections spans all 11 national contests with offline/online separation", {
  expect_true(is.data.frame(russia_elections))
  expect_equal(nrow(russia_elections), 991L)
  expect_equal(nrow(unique(russia_elections[, c("year", "election_type")])), 11L)
  # 2004 and 2021 use untruncated S19 source (ERR-ELEC-03)
  expect_true(all(russia_elections$source_id[russia_elections$year == 2004L] == "S19"))
  expect_true(all(russia_elections$source_id[russia_elections$year == 2021L] == "S19"))
  # Online voting is tagged separately and never mixed into precinct rows
  expect_true(any(russia_elections$voting_mode == "online_aggregate"))
  expect_true(all(russia_elections$voting_mode[russia_elections$year <= 2018L] == "offline_precincts"))
  # Archival errata ERR-ELEC-01..03 are registered
  e <- svod_errata("rus_elections_regional")
  expect_equal(nrow(e), 3L)
  expect_true("ERR-ELEC-03" %in% e$erratum_id)
})

test_that("svod_regions_dict and svod_match_regions resolve names, codes, and ambiguity", {
  expect_true(is.data.frame(svod_regions_dict))
  expect_equal(nrow(svod_regions_dict), 109L)

  # Exact English, Cyrillic, OKTMO, ISO, and Soviet republic matching
  inputs <- c("Moscow", "\u0422\u0430\u0442\u0430\u0440\u0441\u0442\u0430\u043d",
              "01000000", "RU-SPE", "RSFSR", "\u0433. \u041c\u043e\u0441\u043a\u0432\u0430")
  res <- svod_match_regions(inputs, to = "name_en")
  expect_equal(res[1L], "Moscow")
  expect_equal(res[2L], "Republic of Tatarstan")
  expect_equal(res[3L], "Altai Krai")
  expect_equal(res[4L], "Saint Petersburg")
  expect_equal(res[5L], "RSFSR")
  expect_equal(res[6L], "Moscow")

  # Ambiguous nested OKTMO (11000000 = Arkhangelsk incl. & excl. Nenets) and unknown input
  rep <- svod_match_regions(c("11000000", "Atlantis"), to = "name_en", report = TRUE)
  expect_equal(unname(rep$summary["ambiguous"]), 1L)
  expect_equal(unname(rep$summary["unmatched"]), 1L)
  expect_equal(rep$unmatched, "Atlantis")
  expect_true(is.na(rep$matched[1L]))
  expect_true(is.na(rep$matched[2L]))

  # Full table output preserves row order and attaches match_status
  df_out <- svod_match_regions(c("Moscow", "Atlantis"), to = "all")
  expect_equal(nrow(df_out), 2L)
  expect_equal(df_out$match_status, c("exact", "unmatched"))
})

test_that("svod_compare_vintages detects exact, revised, missing, and ambiguous keys", {
  a <- subset(russia_regions_core, year == 2020L & !is_nested_parent)[1:5, ]
  b <- a
  b$grp_million_rub[1L] <- b$grp_million_rub[1L] + 250
  b$grp_million_rub[2L] <- NA_real_
  # Add a duplicate key row to test ambiguity isolation
  b_dup <- rbind(b, b[5L, ])

  cmp <- svod_compare_vintages(a, b_dup, by = c("oktmo", "year"), value_col = "grp_million_rub")
  expect_equal(unname(cmp$summary["exact"]), 2L)
  expect_equal(unname(cmp$summary["revised"]), 1L)
  expect_equal(unname(cmp$summary["one_missing"]), 1L)
  expect_equal(unname(cmp$summary["ambiguous_keys"]), 1L)
  expect_equal(unname(cmp$summary["net_revision"]), 250)
})
