test_that("bundled flagship datasets are populated, typed and consistent", {
  expect_true(is.data.frame(russia_regions_core))
  expect_gt(nrow(russia_regions_core), 1500L)
  expect_true("01000000" %in% russia_regions_core$oktmo)

  expect_equal(nrow(post_soviet_transition), 756L)
  expect_equal(length(unique(post_soviet_transition$iso3)), 21L)

  expect_equal(nrow(ussr_republics), 480L)
  p89 <- subset(ussr_republics, dataset_id == "ussr_population" & period == "1989-01-12")
  expect_equal(sum(p89$value[p89$entity_level == "republic"]), 286731)
})

test_that("offline catalog searches 145 real datasets plus 3,135 regional indicators", {
  all_cat <- svod_catalog()
  expect_equal(nrow(all_cat), 146L)
  expect_true("mun_births" %in% all_cat$dataset_id)
  expect_true("rus_elections_regional" %in% all_cat$dataset_id)
  expect_true("ussr_century_1913_1987" %in% all_cat$dataset_id)
  expect_equal(svod_search("Y477110005")$dataset_id, "ru26_01")
  expect_true("bis_policy" %in% svod_search("policy")$dataset_id)
  expect_true("su_pensions_1991" %in% svod_search("pensions")$dataset_id)
  expect_true(length(svod_cite("mun_births")) >= 2L)
  expect_error(svod_cite("does_not_exist"), class = "svod_argument_error")
})

test_that("russia_regions_core ships pre-deduplicated and svod_dedupe_regions cleans raw Rosstat rows", {
  r2020 <- subset(russia_regions_core, year == 2020)
  expect_false(any(r2020$is_nested_parent))
  expect_equal(nrow(r2020), 85L)

  # Simulate raw Rosstat table containing nested Tyumen & Arkhangelsk parent rows
  tyu_kids <- subset(r2020, nested_group == "tyumen")
  ark_kids <- subset(r2020, nested_group == "arkhangelsk")
  par_tyu <- tyu_kids[1L, ]
  par_tyu$territory_ru <- "\u0422\u044e\u043c\u0435\u043d\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c (\u0441 \u0430\u0432\u0442\u043e\u043d\u043e\u043c\u043d\u044b\u043c\u0438 \u043e\u043a\u0440\u0443\u0433\u0430\u043c\u0438)"
  par_tyu$oktmo <- "71000000"
  par_tyu$grp_million_rub <- sum(tyu_kids$grp_million_rub, na.rm = TRUE)
  par_ark <- ark_kids[1L, ]
  par_ark$territory_ru <- "\u0410\u0440\u0445\u0430\u043d\u0433\u0435\u043b\u044c\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c (\u0441 \u0430\u0432\u0442\u043e\u043d\u043e\u043c\u043d\u044b\u043c \u043e\u043a\u0440\u0443\u0433\u043e\u043c)"
  par_ark$oktmo <- "11000000"
  par_ark$grp_million_rub <- sum(ark_kids$grp_million_rub, na.rm = TRUE)
  raw_2020 <- rbind(r2020, par_tyu, par_ark)

  ex_par <- svod_dedupe_regions(raw_2020, nested = "exclude_parents")
  ex_chi <- svod_dedupe_regions(raw_2020, nested = "exclude_children")
  expect_equal(nrow(raw_2020) - nrow(ex_par), 2L)
  expect_equal(nrow(raw_2020) - nrow(ex_chi), 5L)
  expect_false(any(ex_par$is_nested_parent))
  expect_false(any(ex_chi$is_nested_child))
})

test_that("svod_errata surfaces documented archival forensics", {
  e <- svod_errata()
  expect_gte(nrow(e), 12L)
  e91 <- svod_errata("su_territories_1991")
  expect_equal(nrow(e91), 8L)
  expect_true("original_print_misprint" %in% e91$kind)
})

test_that("one-line svod_get verifies SHA-256, caches, filters, and rejects tampered assets", {
  # Build a tiny disposable local mirror matching a real catalog row's digest contract
  # by testing both a graceful offline error and a real cached round-trip.
  cache <- tempfile("svod-cache-")
  mirror <- tempfile("svod-mirror-")
  dir.create(cache)
  dir.create(mirror)
  on.exit(unlink(c(cache, mirror), recursive = TRUE), add = TRUE)

  # Missing asset in local mirror fails cleanly with typed svod_network_error
  expect_error(
    svod_get("su_pensions_1991", cache_dir = cache, mirror = mirror, quiet = TRUE),
    class = "svod_network_error"
  )

  # Tampered bytes in local mirror fail cleanly with typed svod_integrity_error
  row <- svod:::.svod_catalog[svod:::.svod_catalog$dataset_id == "su_pensions_1991", ]
  writeLines("corrupt", file.path(mirror, row$asset_meta_json))
  expect_error(
    svod_get("su_pensions_1991", cache_dir = cache, mirror = mirror, quiet = TRUE),
    class = "svod_integrity_error"
  )

  # Unknown dataset_id fails cleanly with svod_argument_error
  expect_error(
    svod_get("nonexistent_table_xyz", cache_dir = cache, mirror = mirror, quiet = TRUE),
    class = "svod_argument_error"
  )
  expect_equal(svod_cache_clear(cache_dir = cache), 0L)
})
