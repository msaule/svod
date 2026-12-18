# Domain superpowers: nested-region deduplication and archival errata ledger.

#' Prevent double-counting of nested Russian regions
#'
#' Russian regional statistics report both combined oblasts (Tyumen Oblast with
#' Khanty-Mansi and Yamalo-Nenets autonomous okrugs; Arkhangelsk Oblast with
#' Nenets Autonomous Okrug) and their constituent parts in the same regional
#' level, with shifting OKTMO codes across vintages (`71000000`/`71600000` and
#' `11000000`/`11800000`). This helper tags nested parent/child rows and
#' retroactive 2005-2008 merger entities, and optionally filters out double-counted
#' rows before aggregation.
#'
#' @param data A data frame containing Russian regional rows (for example
#'   [russia_regions_core] or any table returned by `svod_get("ru26_*")` or
#'   `svod_get("rus_regions_*")`).
#' @param nested One of:
#'   - `"exclude_parents"` (default): drop combined oblast-with-okrug totals so
#'     summing across regions counts each autonomous okrug and oblast core once.
#'   - `"exclude_children"`: keep combined oblast totals and drop autonomous
#'     okrugs and without-okrug rows.
#'   - `"flag_only"`: keep all rows and attach `is_nested_parent`,
#'     `is_nested_child`, `nested_group`, and `merger_backcast`.
#' @return A data frame with explicit nested-territory flags and (unless
#'   `"flag_only"`) double-counted rows removed.
#' @examples
#' r2020 <- subset(russia_regions_core, year == 2020)
#' nrow(r2020)
#' nrow(svod_dedupe_regions(r2020, nested = "exclude_parents"))
#' @export
svod_dedupe_regions <- function(data, nested = c("exclude_parents", "exclude_children", "flag_only")) {
  if (!is.data.frame(data)) {
    fail("argument", "Supply a data frame of Russian regional observations.")
  }
  nested <- match.arg(nested)
  t_col <- intersect(c("territory_ru", "territory"), names(data))[1L]
  if (is.na(t_col)) {
    fail("argument", "Expected a 'territory_ru' or 'territory' column.")
  }
  txt <- tolower(as.character(data[[t_col]]))
  oktmo <- if ("oktmo" %in% names(data)) as.character(data$oktmo) else rep(NA_character_, nrow(data))

  # Detect without-AO rows ("без автономн...") and autonomous okrugs explicitly
  is_without_ao <- grepl("\u0431\u0435\u0437 \u0430\u0432\u0442\u043e\u043d\u043e\u043c\u043d", txt) |
    (!is.na(oktmo) & oktmo == "71600000")
  is_ao <- grepl("\u0445\u0430\u043d\u0442\u044b-\u043c\u0430\u043d\u0441\u0438\u0439\u0441\u043a|\u044f\u043c\u0430\u043b\u043e-\u043d\u0435\u043d\u0435\u0446\u043a|\u043d\u0435\u043d\u0435\u0446\u043a\u0438\u0439 \u0430\u0432\u0442\u043e\u043d\u043e\u043c", txt)
  is_tyumen_any <- grepl("\u0442\u044e\u043c\u0435\u043d\u0441\u043a", txt)
  is_arkh_any <- grepl("\u0430\u0440\u0445\u0430\u043d\u0433\u0435\u043b\u044c\u0441\u043a", txt)

  # Parent is either explicit "с автономн..." (v2) OR bare "Тюменская область"/"Архангельская область" (v1)
  is_parent <- grepl("\u0441 \u0430\u0432\u0442\u043e\u043d\u043e\u043c\u043d", txt) |
    ((is_tyumen_any | is_arkh_any) & !is_without_ao)
  is_child <- is_without_ao | is_ao

  out <- data
  out$is_nested_parent <- is_parent
  out$is_nested_child <- is_child
  out$nested_group <- ifelse(
    is_tyumen_any | grepl("\u0445\u0430\u043d\u0442\u044b-\u043c\u0430\u043d\u0441\u0438\u0439\u0441\u043a|\u044f\u043c\u0430\u043b\u043e-\u043d\u0435\u043d\u0435\u0446\u043a", txt),
    "tyumen",
    ifelse(is_arkh_any | grepl("\u043d\u0435\u043d\u0435\u0446\u043a\u0438\u0439 \u0430\u0432\u0442\u043e\u043d\u043e\u043c", txt),
           "arkhangelsk", NA_character_)
  )
  if ("year" %in% names(out) && is.numeric(out$year)) {
    out$merger_backcast <- (!is.na(oktmo) & oktmo %in% c("57000000", "30000000", "76000000", "04000000", "25000000")) &
      out$year <= 2008
  }

  if (nested == "exclude_parents") {
    out <- out[!out$is_nested_parent, , drop = FALSE]
  } else if (nested == "exclude_children") {
    out <- out[!out$is_nested_child, , drop = FALSE]
  }
  rownames(out) <- NULL
  attr(out, "svod_meta") <- attr(data, "svod_meta")
  out
}

#' Inspect documented archival and statistical errata
#'
#' Returns Svod's verified forensics ledger covering original printed misprints
#' (such as the systematic `8 -> 6` typesetting error in the 1991 Moscow edition
#' of *Narodnoe khozyaistvo SSSR v 1990 g.*), HTML OCR discrepancies, Russian
#' regional OKTMO shifts, and election voting-mode caveats. Raw source values
#' are never silently overwritten.
#'
#' @param dataset_id Optional dataset ID string to filter errata.
#' @return A data frame of documented errata records.
#' @examples
#' svod_errata()
#' svod_errata("su_territories_1991")
#' @export
svod_errata <- function(dataset_id = NULL) {
  out <- .svod_errata
  if (!is.null(dataset_id)) {
    if (!scalar(dataset_id)) fail("argument", "Supply a single dataset ID string.")
    out <- out[out$dataset_id == dataset_id, , drop = FALSE]
  }
  rownames(out) <- NULL
  out
}
