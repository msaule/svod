#' Search and inspect the Svod dataset catalog
#'
#' Searches all 145 versioned Soviet, Russian regional, municipal, electoral,
#' monetary, and comparative datasets (plus 3,135 Russian regional indicator
#' definitions and the synthetic training fixture) completely offline.
#'
#' @param collection Optional single collection/library filter (for example
#'   `"core"`, `"regional"`, `"municipal"`, `"yearbooks"`, or `"examples"`).
#' @param query Optional literal substring search in English or Russian
#'   (matches dataset IDs, titles, domains, and regional indicator codes/labels).
#'   ASCII letters ignore case.
#' @param domain Optional single domain filter (for example `"demography"`,
#'   `"economy"`, `"regional"`, `"trade"`).
#' @return A data frame with one row per matching dataset version.
#' @examples
#' svod_search("pensions")
#' svod_search("Y477110005")
#' svod_catalog("examples", "population")
#' @export
svod_catalog <- function(collection = NULL, query = NULL, domain = NULL) {
  if ((!is.null(collection) && !scalar(collection)) ||
      (!is.null(query) && !scalar(query)) ||
      (!is.null(domain) && !scalar(domain))) {
    fail("argument", "Use one nonempty search string per filter.")
  }
  base_cat <- .svod_catalog
  ex <- data.frame(
    dataset_id = "example_population",
    library = "examples",
    version = "0.1.1",
    domain = "examples",
    title = "Example population",
    period = "2000 and 2010",
    rows = 6L,
    reported = 6L,
    missing = 0L,
    license_bucket = "synthetic_example",
    asset_csv_gz = NA_character_,
    csv_gz_sha256 = NA_character_,
    csv_gz_bytes = NA_real_,
    asset_meta_json = NA_character_,
    meta_json_sha256 = NA_character_,
    citation_text = "Synthetic example population 0.1.1",
    upstream_citation = "",
    stringsAsFactors = FALSE
  )
  full <- rbind(base_cat, ex)
  full$title_en <- full$title
  full$collection <- full$library
  full$catalog_date <- as.Date("2026-12-18")
  full$access <- ifelse(full$library == "examples", "bundled synthetic example", "github_releases_verified")

  fold <- function(s) chartr("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", s)

  haystack_low <- c(
    .svod_search_text,
    "example_population example population examples \u0418\u0442\u043e\u0433\u043e \u0421\u0435\u0432\u0435\u0440 \u042e\u0433"
  )

  keep <- rep(TRUE, nrow(full))
  if (!is.null(collection)) {
    keep <- keep & (full$library == collection)
  }
  if (!is.null(domain)) {
    keep <- keep & (fold(full$domain) == fold(domain))
  }
  if (!is.null(query)) {
    q_trim <- trimws(query)
    if (nzchar(q_trim)) {
      words <- strsplit(fold(q_trim), "[[:space:]]+")[[1L]]
      for (w in words) {
        keep <- keep & grepl(w, haystack_low, fixed = TRUE)
      }
    }
  }
  cols <- c(
    "dataset_id", "version", "title_en", "collection", "domain", "period",
    "rows", "reported", "missing", "license_bucket", "access", "catalog_date"
  )
  out <- full[keep, cols, drop = FALSE]
  rownames(out) <- NULL
  out
}

#' @rdname svod_catalog
#' @export
svod_search <- function(query = "", collection = NULL, domain = NULL) {
  if (!is.character(query) || length(query) != 1L || is.na(query)) {
    fail("argument", "Supply a single character string for query.")
  }
  q <- if (nzchar(trimws(query))) query else NULL
  svod_catalog(collection = collection, query = q, domain = domain)
}

#' Verify a small extracted Svod release directory
#'
#' Checksums alone detect corruption. A trusted external checksum pin is
#' needed to establish that a particular version was received. This reader
#' supports schema major one and single CSV tables up to 100 MiB in total.
#'
#' @param path Local directory containing `manifest.json` and `checksums.sha256`.
#' @param expected_sha256 Optional lowercase SHA-256 of `checksums.sha256`.
#' @return A `svod_release` descriptor with root, manifest, checksum and
#'   verification status.
#' @examples
#' path <- system.file("extdata", "example", package = "svod")
#' svod_open(path)$verification
#' @export
svod_open <- function(path, expected_sha256 = NULL) {
  if (!scalar(path) || (!is.null(expected_sha256) && !hex(expected_sha256))) {
    fail("argument", "Supply one path and an optional lowercase SHA-256 pin.")
  }
  obj <- verified(path, expected_sha256)
  obj$tables <- NULL
  obj$verification <- if (is.null(expected_sha256)) "integrity_only" else "pinned"
  structure(obj, class = "svod_release")
}

verified <- function(path, pin) {
  tryCatch(verify_release(path, pin), error = function(e) {
    if (inherits(e, "svod_error")) stop(e)
    fail("manifest", "Cannot read local release. Check paths and metadata.")
  })
}

reopen <- function(release) {
  if (!inherits(release, "svod_release") || !is.list(release) ||
      !scalar(release$root) || !hex(release$checksum)) {
    fail("argument", "Use the descriptor returned by svod_open().")
  }
  verified(release$root, release$checksum)
}

#' Retrieve a Svod dataset in one line or read an opened local release
#'
#' Pass a dataset ID string (for example `"mun_births"`, `"ru26_01"`,
#' `"rus_elections_regional"`, or `"bis_policy"`) to fetch, SHA-256-verify,
#' cache, and read any of the 145 cataloged releases in one line. Alternatively,
#' pass a `svod_release` descriptor from [svod_open()] to read a verified local
#' release directory.
#'
#' @param release Either a dataset ID string from [svod_search()] or a
#'   `svod_release` descriptor returned by [svod_open()].
#' @param resource Table identifier when reading a `svod_release`
#'   (default `"observations"`).
#' @param columns Optional unique column names. When reading a `svod_release`,
#'   primary key fields always come first.
#' @param years Optional integer vector of years to filter on (requires a
#'   `year` column).
#' @param ... Optional named column filters (for example `area = "RU"`,
#'   `indicator = "Y477110005"`).
#' @param cache_dir Directory for cached downloaded assets. Defaults to
#'   [svod_cache_dir()].
#' @param mirror Optional base URL or local directory path overriding the
#'   default GitHub Releases endpoint (also configurable via
#'   `options(svod.mirror = ...)` or the `SVOD_MIRROR` environment variable).
#' @param quiet Logical; suppress download progress messages.
#' @return A plain `data.frame`. Remote/cached datasets carry metadata in
#'   `attr(x, "svod_meta")` so [svod_cite()], [svod_sources()], and
#'   [svod_codebook()] work directly on the returned data frame.
#' @examples
#' x <- svod_open(system.file("extdata", "example", package = "svod"))
#' svod_get(x, columns = "population_thousands")
#' svod_sources(x)
#' svod_codebook(x)
#' svod_cite(x)
#' @export
svod_get <- function(release, resource = "observations", columns = NULL,
                     years = NULL, ..., cache_dir = svod_cache_dir(),
                     mirror = NULL, quiet = FALSE) {
  if (inherits(release, "svod_release")) {
    obj <- reopen(release)
    if (!scalar(resource) || !resource %in% names(obj$tables)) {
      fail("argument", "Select an available table.", obj$manifest)
    }
    x <- obj$tables[[resource]]
    keys <- attr(x, "primary_key")
    if (is.null(columns)) columns <- names(x)
    if (!is.character(columns) || anyNA(columns) || anyDuplicated(columns) ||
        !all(columns %in% names(x))) {
      fail("argument", "Select unique known columns.", obj$manifest, resource)
    }
    return(x[c(keys, setdiff(columns, keys))])
  }
  if (!scalar(release)) {
    fail("argument", "Supply a dataset ID string from svod_search() or a svod_release descriptor.")
  }
  fetch_dataset(
    dataset_id = release,
    columns = columns,
    years = years,
    filters = list(...),
    cache_dir = cache_dir,
    mirror = mirror,
    quiet = quiet
  )
}

#' @rdname svod_get
#' @export
svod_sources <- function(release, cache_dir = svod_cache_dir(), mirror = NULL) {
  if (inherits(release, "svod_release")) {
    return(svod_get(release, "sources"))
  }
  meta <- resolve_meta(release, cache_dir = cache_dir, mirror = mirror)
  records_to_df(meta$sources)
}

#' @rdname svod_get
#' @export
svod_codebook <- function(release, cache_dir = svod_cache_dir(), mirror = NULL) {
  if (inherits(release, "svod_release")) {
    return(svod_get(release, "codebook"))
  }
  meta <- resolve_meta(release, cache_dir = cache_dir, mirror = mirror)
  records_to_df(meta$codebook)
}

#' @rdname svod_get
#' @export
svod_cite <- function(release) {
  if (inherits(release, "svod_release")) {
    m <- reopen(release)$manifest
    out <- c(release = m$citation_text)
    for (i in seq_along(m$upstream_citations)) {
      out[paste0("upstream_", i)] <- m$upstream_citations[[i]]
    }
    return(out)
  }
  meta <- attr(release, "svod_meta")
  if (!is.null(meta)) {
    out <- c(release = meta$citation_text)
    for (i in seq_along(meta$upstream_citations)) {
      out[paste0("upstream_", i)] <- meta$upstream_citations[[i]]
    }
    return(out)
  }
  if (scalar(release)) {
    idx <- match(release, .svod_catalog$dataset_id)
    if (is.na(idx)) {
      fail("argument", paste0("Unknown dataset_id '", release, "'. Run svod_search() to list available datasets."))
    }
    row <- .svod_catalog[idx, , drop = FALSE]
    out <- c(release = row$citation_text)
    if (nzchar(row$upstream_citation)) {
      out["upstream_1"] <- row$upstream_citation
    }
    return(out)
  }
  fail("argument", "Supply a svod_release, a data frame from svod_get(), or a dataset ID string.")
}

#' Get the fictional six-row population training fixture
#'
#' T00 is the total of T01 and T02. Counts are in thousands.
#' These invented records describe no real people or places. For real data,
#' see [ussr_century], [ussr_republics], [russia_regions_core],
#' [russia_elections], [post_soviet_transition], [svod_regions_dict], and
#' [svod_get()].
#'
#' @return A six-row data frame tagged with synthetic origin and version.
#' @examples
#' svod_example()
#' @export
svod_example <- function() {
  x <- svod_get(svod_open(system.file("extdata", "example", package = "svod")))
  attr(x, "synthetic") <- TRUE
  attr(x, "dataset_id") <- "example_population"
  attr(x, "version") <- "0.1.1"
  x
}
