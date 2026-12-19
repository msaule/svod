# Soviet & Russian geography crosswalk, vintage comparison, and municipal panel helpers.

norm_geo <- function(x) {
  s <- tolower(trimws(as.character(x)))
  # Normalize Cyrillic yo -> ye, typographic dashes, extra whitespace
  s <- gsub("\u0451", "\u0435", s, fixed = TRUE)
  s <- gsub("[\u2013\u2014\u2212]", "-", s)
  s <- gsub("\\s*-\\s*", "-", s)
  s <- gsub("\\s+", " ", s)
  s
}

build_geo_index <- function() {
  d <- svod::svod_regions_dict
  keys <- list()
  add_key <- function(k, idx) {
    k <- norm_geo(k)
    if (!nzchar(k)) return(invisible(NULL))
    cur <- keys[[k]]
    if (is.null(cur)) {
      keys[[k]] <<- idx
    } else if (!idx %in% cur) {
      keys[[k]] <<- c(cur, idx)
    }
  }
  for (i in seq_len(nrow(d))) {
    add_key(d$entity_id[i], i)
    add_key(d$name_ru[i], i)
    add_key(d$name_en[i], i)
    if (nzchar(d$oktmo[i])) add_key(d$oktmo[i], i)
    if (nzchar(d$okato[i])) add_key(d$okato[i], i)
    if (nzchar(d$iso_code[i])) add_key(d$iso_code[i], i)
    if (nzchar(d$aliases[i])) {
      parts <- strsplit(d$aliases[i], "|", fixed = TRUE)[[1L]]
      for (p in parts) add_key(p, i)
    }
  }
  keys
}

#' Match Soviet and Russian territory names or codes cleanly
#'
#' Resolves Russian federal subject names, Cyrillic abbreviations (such as
#' KhMAO, YaNAO, Tatarstan, Moscow, St. Petersburg), OKTMO/OKATO codes with
#' leading zeros, ISO 3166-2 codes, 2005-2008 pre-merger autonomous okrugs,
#' and Soviet union republics against [svod_regions_dict]. Never performs
#' unattended fuzzy matching; ambiguous codes (such as `11000000` or
#' `71000000` shared by nested oblasts) and unmatched labels are reported
#' explicitly.
#'
#' @param x Character vector of territory names or codes.
#' @param to Target output field: `"oktmo"`, `"name_en"`, `"name_ru"`,
#'   `"iso_code"`, `"federal_district"`, `"entity_id"`, or `"all"` (returns
#'   a matched data frame).
#' @param report Logical; if `TRUE`, return a list with `matched`,
#'   `unmatched`, `ambiguous`, and `summary` diagnostics.
#' @return A character vector (when `to != "all"` and `report = FALSE`), a
#'   data frame (`to == "all"`), or a diagnostic list (`report = TRUE`).
#' @examples
#' svod_match_regions(c("Moscow", "01000000", "Tatarstan", "RSFSR"), to = "name_en")
#' svod_match_regions(c("11000000", "Unknown Place"), to = "name_en", report = TRUE)$summary
#' @export
svod_match_regions <- function(
    x,
    to = c("oktmo", "name_en", "name_ru", "iso_code", "federal_district", "entity_id", "all"),
    report = FALSE) {
  if (!is.character(x) && !is.factor(x) && !is.numeric(x)) {
    fail("argument", "Supply a vector of territory names or codes.")
  }
  to <- match.arg(to)
  raw <- as.character(x)
  normed <- norm_geo(raw)
  idx_map <- build_geo_index()
  d <- svod::svod_regions_dict

  matched_row <- integer(length(raw))
  matched_row[] <- NA_integer_
  status <- rep("unmatched", length(raw))
  amb_candidates <- character(length(raw))

  for (i in seq_along(raw)) {
    if (is.na(raw[i]) || !nzchar(normed[i])) next
    hits <- idx_map[[normed[i]]]
    if (is.null(hits)) {
      # Try stripping common Russian prefix "g." / "gorod "
      stripped <- sub("^(\u0433\\.|\\b\u0433\u043e\u0440\u043e\u0434)\\s+", "", normed[i])
      if (stripped != normed[i]) hits <- idx_map[[stripped]]
    }
    if (is.null(hits)) {
      status[i] <- "unmatched"
    } else if (length(hits) == 1L) {
      matched_row[i] <- hits
      status[i] <- "exact"
    } else {
      # Prefer current subject over historical predecessor when sharing successor OKTMO
      cur <- hits[d$entity_type[hits] == "ru_subject"]
      if (length(cur) == 1L) {
        matched_row[i] <- cur
        status[i] <- "exact"
      } else {
        status[i] <- "ambiguous"
        amb_candidates[i] <- paste(d$entity_id[hits], collapse = "; ")
      }
    }
  }

  if (to == "all") {
    res <- d[matched_row, c("entity_id", "entity_type", "oktmo", "okato", "iso_code",
                            "name_ru", "name_en", "federal_district",
                            "is_nested_parent", "is_nested_child", "nested_group", "merger_note"),
             drop = FALSE]
    res$input <- raw
    res$match_status <- status
    rownames(res) <- NULL
  } else {
    res <- ifelse(is.na(matched_row), NA_character_, as.character(d[[to]][matched_row]))
  }

  if (!isTRUE(report)) return(res)

  list(
    matched = res,
    unmatched = unique(raw[status == "unmatched" & !is.na(raw)]),
    ambiguous = data.frame(
      input = raw[status == "ambiguous"],
      candidates = amb_candidates[status == "ambiguous"],
      stringsAsFactors = FALSE
    ),
    summary = c(
      total = length(raw),
      exact = sum(status == "exact"),
      ambiguous = sum(status == "ambiguous"),
      unmatched = sum(status == "unmatched")
    )
  )
}

#' Compare two statistical vintages on shared keys
#'
#' Computes matched exact, matched revised, one-missing, both-missing,
#' ambiguous, and unmatched counts across two vintages of a panel (for
#' example Rosstat 2000-2021 vs 2001-2025 or two Soviet yearbook editions).
#'
#' @param v1 Data frame for the earlier vintage.
#' @param v2 Data frame for the later vintage.
#' @param by Character vector of key column names present in both tables.
#' @param value_col Single numeric value column name present in both tables.
#' @param tol Numeric tolerance for equality (default `1e-9`).
#' @return A list with `summary`, `revisions`, `ambiguous`, `unmatched_v1`,
#'   and `unmatched_v2`.
#' @examples
#' a <- subset(russia_regions_core, year == 2020 & !is_nested_parent)
#' b <- a
#' b$grp_million_rub[1] <- b$grp_million_rub[1] + 100
#' svod_compare_vintages(a, b, by = c("oktmo", "year"), value_col = "grp_million_rub")$summary
#' @export
svod_compare_vintages <- function(v1, v2, by = c("oktmo", "year"), value_col = "value", tol = 1e-9) {
  if (!is.data.frame(v1) || !is.data.frame(v2)) {
    fail("argument", "v1 and v2 must be data frames.")
  }
  if (!is.character(by) || !length(by) || !all(by %in% names(v1)) || !all(by %in% names(v2))) {
    fail("argument", "All key columns in 'by' must exist in both v1 and v2.")
  }
  if (!scalar(value_col) || !value_col %in% names(v1) || !value_col %in% names(v2)) {
    fail("argument", "value_col must exist in both v1 and v2.")
  }
  k1 <- do.call(paste, c(v1[by], sep = "\x1f"))
  k2 <- do.call(paste, c(v2[by], sep = "\x1f"))
  dup1 <- unique(k1[duplicated(k1)])
  dup2 <- unique(k2[duplicated(k2)])
  amb_keys <- sort(unique(c(dup1, dup2)))

  u1 <- v1[!k1 %in% amb_keys, c(by, value_col), drop = FALSE]
  u2 <- v2[!k2 %in% amb_keys, c(by, value_col), drop = FALSE]
  m <- merge(u1, u2, by = by, all = TRUE, suffixes = c("_v1", "_v2"))

  val1 <- suppressWarnings(as.numeric(m[[paste0(value_col, "_v1")]]))
  val2 <- suppressWarnings(as.numeric(m[[paste0(value_col, "_v2")]]))
  in1 <- do.call(paste, c(m[by], sep = "\x1f")) %in% k1
  in2 <- do.call(paste, c(m[by], sep = "\x1f")) %in% k2

  only1 <- m[in1 & !in2, by, drop = FALSE]
  only2 <- m[!in1 & in2, by, drop = FALSE]
  both <- in1 & in2

  both_fin <- both & !is.na(val1) & !is.na(val2)
  exact <- both_fin & abs(val2 - val1) <= tol
  revised <- both_fin & abs(val2 - val1) > tol
  one_miss <- both & xor(is.na(val1), is.na(val2))
  both_miss <- both & is.na(val1) & is.na(val2)

  rev_df <- m[revised | one_miss, by, drop = FALSE]
  rev_df$v1_value <- val1[revised | one_miss]
  rev_df$v2_value <- val2[revised | one_miss]
  rev_df$diff <- rev_df$v2_value - rev_df$v1_value
  rev_df$pct_diff <- ifelse(!is.na(rev_df$v1_value) & rev_df$v1_value != 0,
                            100 * rev_df$diff / rev_df$v1_value, NA_real_)
  rownames(rev_df) <- NULL
  rownames(only1) <- NULL
  rownames(only2) <- NULL

  list(
    summary = c(
      exact = sum(exact),
      revised = sum(revised),
      one_missing = sum(one_miss),
      both_missing = sum(both_miss),
      ambiguous_keys = length(amb_keys),
      unmatched_v1 = nrow(only1),
      unmatched_v2 = nrow(only2),
      v1_matched_sum = sum(val1[both_fin]),
      v2_matched_sum = sum(val2[both_fin]),
      net_revision = sum(val2[both_fin]) - sum(val1[both_fin])
    ),
    revisions = rev_df,
    ambiguous_keys = amb_keys,
    unmatched_v1 = only1,
    unmatched_v2 = only2
  )
}

#' Assemble a joined Russian municipal demography panel in one line
#'
#' Retrieves and joins the eight municipal demography tables (`mun_population`,
#' `mun_average_population`, `mun_births`, `mun_deaths`, `mun_migration`,
#' `mun_birth_rate`, `mun_mortality_rate`, `mun_migration_rate`) by municipality
#' and year, and optionally computes the demographic accounting identity
#' `Pop(t+1) - (Pop(t) + Births - Deaths + Migration)`.
#'
#' @param years Optional integer vector of years to keep.
#' @param check_balance Logical; if `TRUE` (default), add `pop_next_expected`
#'   and `balance_gap` columns across consecutive years.
#' @param cache_dir Cache directory passed to [svod_get()].
#' @param mirror Optional mirror override passed to [svod_get()].
#' @param quiet Logical; suppress download messages.
#' @return A tidy municipal-year data frame with all eight measures.
#' @examples
#' if (interactive()) {
#'   mp <- svod_municipal_panel(years = 2020:2024)
#'   head(mp)
#' }
#' @export
svod_municipal_panel <- function(years = NULL, check_balance = TRUE,
                                 cache_dir = svod_cache_dir(), mirror = NULL, quiet = FALSE) {
  tables <- c(
    population_jan1 = "mun_population",
    population_avg = "mun_average_population",
    births = "mun_births",
    deaths = "mun_deaths",
    net_migration = "mun_migration",
    birth_rate = "mun_birth_rate",
    death_rate = "mun_mortality_rate",
    migration_rate = "mun_migration_rate"
  )
  parts <- lapply(names(tables), function(col) {
    d <- svod_get(tables[[col]], years = years, cache_dir = cache_dir, mirror = mirror, quiet = quiet)
    keep <- intersect(c("oktmo", "municipality", "region", "year", "value"), names(d))
    d <- d[, keep, drop = FALSE]
    names(d)[names(d) == "value"] <- col
    d
  })
  by_cols <- intersect(c("oktmo", "municipality", "region", "year"), names(parts[[1L]]))
  panel <- Reduce(function(a, b) merge(a, b, by = by_cols, all = TRUE), parts)
  panel <- panel[order(panel$oktmo, panel$year), , drop = FALSE]
  panel$jan1_stock_only_2024 <- (panel$year == 2024L)

  if (isTRUE(check_balance) && all(c("oktmo", "year", "population_jan1", "births", "deaths", "net_migration") %in% names(panel))) {
    nxt <- panel[, c("oktmo", "year", "population_jan1"), drop = FALSE]
    nxt$year <- nxt$year - 1L
    names(nxt)[3L] <- "population_next_jan1"
    panel <- merge(panel, nxt, by = c("oktmo", "year"), all.x = TRUE)
    panel$pop_next_expected <- panel$population_jan1 + panel$births - panel$deaths + panel$net_migration
    panel$balance_gap <- panel$population_next_jan1 - panel$pop_next_expected
    panel <- panel[order(panel$oktmo, panel$year), , drop = FALSE]
  }
  rownames(panel) <- NULL
  panel
}
