# One-line verified remote/local-mirror dataset retrieval and caching.

default_mirror_url <- function() {
  "https://github.com/msaule/svod/releases/download/data-v0.3.0"
}

#' Manage the local Svod data cache
#'
#' Uses [tools::R_user_dir()] by default (overridable via
#' `options(svod.cache_dir = ...)` or the `SVOD_CACHE_DIR` environment variable).
#'
#' @param dataset_id Optional dataset ID to remove from the cache. When `NULL`,
#'   clears all cached files inside `cache_dir`.
#' @param cache_dir Cache directory path. Defaults to `svod_cache_dir()`.
#' @return `svod_cache_dir()` returns a single directory path string.
#'   `svod_cache_clear()` invisibly returns the number of removed files.
#' @examples
#' svod_cache_dir()
#' @export
svod_cache_dir <- function() {
  opt <- getOption("svod.cache_dir")
  if (scalar(opt)) return(opt)
  env <- Sys.getenv("SVOD_CACHE_DIR", unset = "")
  if (nzchar(env)) return(env)
  tools::R_user_dir("svod", "cache")
}

#' @rdname svod_cache_dir
#' @export
svod_cache_clear <- function(dataset_id = NULL, cache_dir = svod_cache_dir()) {
  if (!dir.exists(cache_dir)) return(invisible(0L))
  files <- list.files(cache_dir, full.names = TRUE)
  if (!is.null(dataset_id)) {
    if (!scalar(dataset_id)) fail("argument", "Supply a single dataset ID string.")
    files <- files[startsWith(basename(files), paste0(dataset_id, "-"))]
  }
  if (!length(files)) return(invisible(0L))
  ok <- unlink(files) == 0L
  invisible(sum(ok))
}

resolve_mirror <- function(mirror = NULL) {
  if (scalar(mirror)) return(mirror)
  opt <- getOption("svod.mirror")
  if (scalar(opt)) return(opt)
  env <- Sys.getenv("SVOD_MIRROR", unset = "")
  if (nzchar(env)) return(env)
  default_mirror_url()
}

sha256_file <- function(path) {
  con <- file(path, "rb")
  on.exit(close(con), add = TRUE)
  paste0(openssl::sha256(con), collapse = "")
}

fetch_verified_asset <- function(dataset_id, asset_name, expected_sha, cache_dir, mirror, quiet = FALSE) {
  if (!dir.exists(cache_dir)) {
    dir.create(cache_dir, recursive = TRUE, showWarnings = FALSE)
  }
  tag <- substr(expected_sha, 1L, 12L)
  dest <- file.path(cache_dir, paste0(dataset_id, "-", tag, "-", asset_name))

  if (file.exists(dest)) {
    got <- sha256_file(dest)
    if (!identical(got, expected_sha)) {
      fail("integrity",
           paste0("Cached asset checksum mismatch for '", dataset_id,
                  "'. Run svod_cache_clear('", dataset_id, "') and retry."),
           list(dataset_id = dataset_id), asset_name)
    }
    return(dest)
  }

  base <- resolve_mirror(mirror)
  tmp <- tempfile("svod-dl-", tmpdir = cache_dir)
  on.exit(if (file.exists(tmp)) unlink(tmp), add = TRUE)

  is_remote <- grepl("^https?://", base, ignore.case = TRUE)
  if (!is_remote) {
    src <- file.path(base, asset_name)
    if (!file.exists(src)) {
      fail("network",
           paste0("Asset '", asset_name, "' not found in local mirror '", base, "'."),
           list(dataset_id = dataset_id), asset_name)
    }
    ok <- file.copy(src, tmp, overwrite = TRUE)
    if (!isTRUE(ok)) {
      fail("network", paste0("Could not copy asset '", asset_name, "' from local mirror."),
           list(dataset_id = dataset_id), asset_name)
    }
  } else {
    url <- paste0(sub("/+$", "", base), "/", asset_name)
    if (!isTRUE(quiet)) {
      message("Fetching ", dataset_id, " (", asset_name, ") ...")
    }
    download_once <- function() {
      user_method <- getOption("download.file.method")
      if (is.null(user_method) && nzchar(Sys.which("curl"))) {
        ok_curl <- tryCatch({
          status <- utils::download.file(
            url, destfile = tmp, method = "curl",
            extra = c("-L", "--fail", "--connect-timeout", "20", "--max-time", "180"),
            mode = "wb", quiet = TRUE
          )
          identical(as.integer(status), 0L) && file.exists(tmp) && file.info(tmp)$size > 0
        }, error = function(e) FALSE, warning = function(w) FALSE)
        if (isTRUE(ok_curl)) return(TRUE)
        if (file.exists(tmp)) unlink(tmp)
      }
      tryCatch({
        status <- utils::download.file(url, destfile = tmp, mode = "wb", quiet = TRUE)
        identical(as.integer(status), 0L) && file.exists(tmp) && file.info(tmp)$size > 0
      }, error = function(e) FALSE, warning = function(w) FALSE)
    }
    dl_ok <- download_once()
    if (!isTRUE(dl_ok)) {
      fail("network",
           paste0("Could not retrieve '", asset_name, "' from ", base,
                  ". Check internet access or set options(svod.mirror = '<local-dir>')."),
           list(dataset_id = dataset_id), asset_name)
    }
  }

  got <- sha256_file(tmp)
  if (!identical(got, expected_sha)) {
    fail("integrity",
         paste0("SHA-256 verification failed for '", asset_name,
                "' (expected ", substr(expected_sha, 1L, 12L),
                ", got ", substr(got, 1L, 12L), "). Refusing untrusted bytes."),
         list(dataset_id = dataset_id), asset_name)
  }
  if (!file.rename(tmp, dest)) {
    file.copy(tmp, dest, overwrite = TRUE)
    unlink(tmp)
  }
  dest
}

parse_typed_gz_csv <- function(gz_path, fields, dataset_id) {
  con <- gzfile(gz_path, open = "rt", encoding = "UTF-8")
  on.exit(close(con), add = TRUE)
  x <- utils::read.csv(
    con,
    check.names = FALSE,
    na.strings = "",
    strip.white = FALSE,
    row.names = NULL,
    colClasses = "character",
    fill = FALSE,
    blank.lines.skip = FALSE,
    comment.char = "",
    stringsAsFactors = FALSE
  )
  for (f in fields) {
    nm <- f$name
    if (!nm %in% names(x)) next
    z <- x[[nm]]
    x[[nm]] <- switch(
      f$logical_type,
      string = z,
      boolean = ifelse(is.na(z), NA, z == "true"),
      integer = suppressWarnings(as.integer(z)),
      number = suppressWarnings(as.numeric(z)),
      date = as.Date(z, format = "%Y-%m-%d"),
      z
    )
  }
  x
}

resolve_meta <- function(x, cache_dir = svod_cache_dir(), mirror = NULL) {
  m <- attr(x, "svod_meta")
  if (!is.null(m)) return(m)
  if (!scalar(x)) {
    fail("argument", "Supply a svod_release, a data frame from svod_get(), or a dataset ID string.")
  }
  idx <- match(x, .svod_catalog$dataset_id)
  if (is.na(idx)) {
    fail("argument", paste0("Unknown dataset_id '", x, "'. Run svod_search() to list available datasets."))
  }
  row <- .svod_catalog[idx, , drop = FALSE]
  meta_path <- fetch_verified_asset(
    x, row$asset_meta_json, row$meta_json_sha256,
    cache_dir = cache_dir, mirror = mirror, quiet = TRUE
  )
  jsonlite::read_json(meta_path, simplifyVector = FALSE)
}

records_to_df <- function(records) {
  if (!length(records)) return(data.frame())
  cols <- unique(unlist(lapply(records, names), use.names = FALSE))
  out <- lapply(cols, function(col) {
    vapply(records, function(r) {
      v <- r[[col]]
      if (is.null(v)) NA_character_ else as.character(v)[1L]
    }, character(1L))
  })
  names(out) <- cols
  as.data.frame(out, stringsAsFactors = FALSE, check.names = FALSE)
}

fetch_dataset <- function(dataset_id, columns = NULL, years = NULL, filters = list(),
                          cache_dir = svod_cache_dir(), mirror = NULL, quiet = FALSE) {
  idx <- match(dataset_id, .svod_catalog$dataset_id)
  if (is.na(idx)) {
    fail("argument", paste0("Unknown dataset_id '", dataset_id, "'. Run svod_search() to list available datasets."))
  }
  row <- .svod_catalog[idx, , drop = FALSE]
  meta_path <- fetch_verified_asset(
    dataset_id, row$asset_meta_json, row$meta_json_sha256,
    cache_dir = cache_dir, mirror = mirror, quiet = quiet
  )
  meta <- jsonlite::read_json(meta_path, simplifyVector = FALSE)
  gz_path <- fetch_verified_asset(
    dataset_id, row$asset_csv_gz, row$csv_gz_sha256,
    cache_dir = cache_dir, mirror = mirror, quiet = quiet
  )
  df <- parse_typed_gz_csv(gz_path, meta$fields, dataset_id)

  if (!is.null(years)) {
    if (!is.numeric(years) || any(!is.finite(years)) || any(years != floor(years))) {
      fail("argument", "years must be a finite integer vector.", meta)
    }
    if (!"year" %in% names(df)) {
      fail("argument", "This dataset has no 'year' column; filter on its original period/date column instead.", meta)
    }
    df <- df[df$year %in% as.integer(years), , drop = FALSE]
  }
  if (length(filters)) {
    fn <- names(filters)
    if (is.null(fn) || any(!nzchar(fn)) || anyDuplicated(fn) || !all(fn %in% names(df))) {
      fail("argument", "All filter arguments must match unique column names in the dataset.", meta)
    }
    for (k in fn) {
      df <- df[df[[k]] %in% filters[[k]], , drop = FALSE]
    }
  }
  if (!is.null(columns)) {
    if (!is.character(columns) || anyNA(columns) || anyDuplicated(columns) || !all(columns %in% names(df))) {
      fail("argument", "Select unique known columns.", meta)
    }
    df <- df[, columns, drop = FALSE]
  }
  rownames(df) <- NULL
  attr(df, "svod_meta") <- meta
  df
}
