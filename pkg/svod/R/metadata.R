# Schema-to-codebook agreement is a separate check from CSV parsing.
check_dictionary <- function(book,fields,m) {
  fail_book <- function() fail("schema","Align the codebook with the primary schema.",m,"codebook")
  if (!all(c("field_name","ordinal","logical_type","nullable","definition_en",
             "label_original","unit","missing_policy","notes") %in% names(book)) ||
      nrow(book)!=length(fields)) fail_book()
  book <- book[order(book$ordinal),,drop=FALSE]
  for (i in seq_along(fields)) {
    f <- fields[[i]]
    unit <- if (is.null(f[["unit"]])) NA_character_ else f[["unit"]]
    if (!identical(book$field_name[i],f$name) ||
        !identical(book$logical_type[i],f$logical_type) ||
        !identical(book$nullable[i],f$nullable) ||
        !identical(book$definition_en[i],f$definition_en) ||
        !identical(book$unit[i],unit)) fail_book()
  }
}

check_validation <- function(v,m) {
  bad <- function() fail("schema","Inspect the release validation record.",m,"validation")
  if (!identical(v[["dataset_id"]],m$dataset_id) || !identical(v[["version"]],m$version) ||
      !all(c("input_digests","checks","review_state","exclusions") %in% names(v)) ||
      !is.list(v$input_digests) || !length(v$input_digests) ||
      !all(vapply(v$input_digests,hex,logical(1))) || !scalar(v$review_state) ||
      !is.list(v$checks) || !length(v$checks)) bad()
  for (item in v$checks) {
    if (!all(c("check_id","layer","expected","observed","outcome","evidence_locator") %in% names(item)) ||
        !scalar(item$outcome) || !item$outcome %in% c("pass","skipped","review") ||
        (m$release_status=="published" && item$outcome!="pass")) bad()
  }
}

check_relations <- function(t,m) {
  bad <- function() fail("schema","Check source, lineage and coverage keys.",m)
  require_cols <- function(x,k) if (!all(k %in% names(x))) bad()
  require_cols(t$sources,c("edition_id","source_id","title_original","title_en",
    "publisher","publication_year","locator","citation","rights_summary","accessed_date"))
  require_cols(t$coverage,c("unit_id","period_id","status","reason"))
  require_cols(t$lineage,c("obs_id","input_id","input_kind","edition_id",
    "source_locator","operation_id","role"))
  if (anyNA(t$coverage$status) ||
      any(t$coverage$status!="complete" & is.na(t$coverage$reason)) ||
      !all(t$lineage$edition_id %in% t$sources$edition_id)) bad()
  if ("lookup" %in% names(t)) {
    require_cols(t$lookup,c("obs_id","cell_id"))
    rows <- t$lineage$input_kind=="cell"
    if (anyNA(rows)) bad()
    idx <- match(t$lineage$obs_id[rows],t$lookup$obs_id)
    if (anyNA(idx) || !identical(t$lineage$input_id[rows],t$lookup$cell_id[idx])) bad()
  }
}
