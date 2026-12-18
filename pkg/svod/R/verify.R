scalar <- function(s) is.character(s) && length(s)==1L && !is.na(s) && nzchar(s)
strings <- function(x) is.list(x) && is.null(names(x)) && all(vapply(x,scalar,logical(1)))
count <- function(x) is.numeric(x) && length(x)==1L && is.finite(x) && x>=0 && x==floor(x)
valid_id <- function(x) scalar(x) && grepl("^[a-z][a-z0-9_]{0,63}$",x)
hex <- function(x) scalar(x) && grepl("^[0-9a-f]{64}$",x)
sha <- function(bytes) paste0(openssl::sha256(bytes),collapse="")

fail <- function(kind, msg, m=NULL, resource=NULL) {
  stop(errorCondition(msg, class=c(paste0("svod_",kind,"_error"),"svod_error"),
    dataset_id=m[["dataset_id"]],version=m[["version"]],resource=resource,call=NULL))
}

# Reject duplicate object members before any simplification.
decode <- function(bytes, kind="manifest", m=NULL, resource=NULL) {
  bad <- function() fail(kind,"Check JSON structure, UTF-8 and duplicate keys.",m,resource)
  check <- function(x, depth=0L) {
    if (depth>40L || anyDuplicated(names(x)) || any(names(x)=="")) bad()
    if (is.list(x)) for (value in x) check(value, depth+1L)
  }
  x <- tryCatch({
    txt <- rawToChar(bytes)
    if (!validUTF8(txt) || !jsonlite::validate(txt)) bad()
    Encoding(txt) <- "UTF-8"
    jsonlite::parse_json(txt,simplifyVector=FALSE)
  },error=function(e) bad())
  check(x)
  if (is.null(names(x))) bad()
  x
}

safe_name <- function(path) {
  scalar(path) && grepl("^[a-zA-Z0-9_-]+(/[a-zA-Z0-9_-]+)*(\\.[a-zA-Z0-9_-]+)+$",path)
}
# Inspect each directory before descending. Never follow a directory link.
inventory <- function(dir,depth=0L) {
  if (depth>16L) fail("manifest","Reduce directory depth.")
  entries <- list.files(dir, all.files=TRUE, no..=TRUE)
  if (!length(entries)) fail("manifest","Remove empty directories or restore missing files.")
  paths <- file.path(dir,entries)
  links <- Sys.readlink(paths)
  if (any(!is.na(links) & nzchar(links)) ||
      any(!grepl("^[A-Za-z0-9_.-]+$",entries)))
    fail("manifest","Remove links or unsafe names.")
  sub <- dir.exists(paths)
  files <- entries[!sub]
  for (i in which(sub)) files <- c(files,paste0(entries[i],"/",inventory(paths[i],depth+1L)))
  files
}

verify_release <- function(path, pin) {
  if (!dir.exists(path)) fail("manifest","Select an extracted release directory.")
  root <- normalizePath(path,winslash="/",mustWork=TRUE)
  files <- inventory(root)
  if (anyDuplicated(tolower(files)) || !all(vapply(files,safe_name,logical(1))) ||
      !all(c("manifest.json","checksums.sha256") %in% files))
    fail("manifest","Restore the manifest, checksum list and unique safe paths.")
  sizes <- file.size(file.path(root,files))
  names(sizes) <- files
  if (anyNA(sizes)) fail("manifest","Check file permissions.")
  limit <- 1024^2
  if (sizes["manifest.json"]>limit || sum(sizes)>100*limit)
    fail("capacity","Use a smaller release or an external partition-aware reader.")
  get_bytes <- function(key) readBin(file.path(root,key),"raw",sizes[[key]]+1L)
  checks <- get_bytes("checksums.sha256")
  digest <- sha(checks)
  if (!is.null(pin) && !identical(pin,digest))
    fail("integrity","Checksum list changed. Verify the external pin before reopening.")
  lines <- strsplit(rawToChar(checks),"\n",fixed=TRUE)[[1L]]
  required <- sort(setdiff(files,"checksums.sha256"),method="radix")
  if (!length(checks) || as.integer(tail_byte(checks))!=10L ||
      !all(grepl("^[a-f0-9]{64}  ",lines)) || !identical(substring(lines,67L),required))
    fail("manifest","Restore the exact sorted list of release files.")
  hashes <- setNamesLocal(substr(lines,1L,64L),required)
  m <- NULL
  fetch <- function(key) {
    bytes <- get_bytes(key)
    if (length(bytes)!=sizes[[key]] || sha(bytes)!=hashes[[key]])
      fail("integrity","File changed. Restore verified bytes.",m,key)
    bytes
  }
  m <- decode(fetch("manifest.json"))
  resources <- validate_manifest(m)
  paths <- vapply(resources,function(r) r[["path"]],character(1))
  if (any(paths %in% c("manifest.json","checksums.sha256")) || anyDuplicated(paths) || !identical(sort(unname(paths),method="radix"),setdiff(required,"manifest.json")))
    fail("manifest","Remove undeclared files and check resource paths.",m)
  tables <- list()
  for (r in resources) {
    key <- r[["path"]]
    if (r[["bytes"]]!=sizes[[key]] || r[["sha256"]]!=hashes[[key]])
      fail("integrity","Reconcile manifest sizes and digests.",m,r[["resource_id"]])
    bytes <- fetch(key)
    if (r[["media_type"]]=="text/csv") tables[[r[["resource_id"]]]] <- bytes
  }
  for (key in names(tables)) {
    r <- resources[[key]]
    sp <- r[["schema_path"]]
    if (!scalar(sp) || !sp %in% paths || resources[[match(sp,paths)]][["role"]]!="schema")
      fail("schema","Restore a declared schema for the table.",m,key)
    spec <- decode(fetch(sp),"schema",m,key)
    if (key=="observations") primary_fields <- spec[["fields"]]
    tables[[key]] <- parse_table(tables[[key]],spec,r,m)
  }
  check_companions(tables,m)
  check_dictionary(tables$codebook,primary_fields,m)
  check_relations(tables,m)
  check_validation(decode(fetch(m$validation_path),"schema",m,"validation"),m)
  list(root=root,manifest=m,checksum=digest,tables=tables)
}

tail_byte <- function(x) x[length(x)]
setNamesLocal <- function(x,n) { names(x) <- n; x }

validate_manifest <- function(m) {
  bad <- function() fail("manifest","Check required manifest fields and resource definitions.",m)
  mandatory <- c("dataset_id","version","min_reader_version","schema_version","title_en",
    "summary_en","collection","grain","scope","release_status","methodology","citation_text",
    "license_id","rights_summary","change_summary","environment_digest","validation_path")
  nullable <- c("publication_utc","persistent_id","landing_url","build_commit")
  if (!all(vapply(mandatory,function(k) scalar(m[[k]]),logical(1))) ||
      !all(nullable %in% names(m)) || !valid_id(m$dataset_id) ||
      !m$release_status %in% c("candidate","published") ||
      !all(vapply(nullable,function(k) scalar(m[[k]]) ||
        (is.null(m[[k]]) && m$release_status=="candidate"),logical(1))) ||
      !strings(m[["edition_ids"]]) || !length(m$edition_ids) ||
      !strings(m[["upstream_citations"]]) || !is.list(m[["coverage"]]) ||
      !scalar(m$coverage[["period_label"]]) || !scalar(m$coverage[["geography_label"]]) ||
      !strings(m$coverage[["exclusions"]]) || !is.list(m[["resources"]]) ||
      !is.null(names(m$resources))) bad()
  versions <- c(m$version,m$schema_version,m$min_reader_version)
  if (!all(grepl("^[0-9]+\\.[0-9]+\\.[0-9]+$",versions))) bad()
  if (!startsWith(m$schema_version,"1.") || numeric_version(m$min_reader_version)>utils::packageVersion("svod") ||
      length(m[["required_features"]]))
    fail("schema","Use a compatible reader and schema major 1.",m)
  if (length(m[["partitions"]])) fail("capacity","Use a partition-aware reader.",m)
  roles <- c("primary","schema","codebook","source","lineage","coverage","validation",
    "documentation","attribution","license","citation","environment","lookup")
  out <- list()
  for (r in m$resources) {
    if (!is.list(r) || !valid_id(r[["resource_id"]]) || !safe_name(r[["path"]]) ||
        !scalar(r[["role"]]) || !r$role %in% roles || !hex(r[["sha256"]]) ||
        !count(r[["bytes"]]) || !scalar(r[["media_type"]]) || r$resource_id %in% names(out)) bad()
    if (length(r[["partition_id"]]) || length(r[["partitions"]]))
      fail("capacity","Use a partition-aware reader.",m)
    out[[r$resource_id]] <- r
  }
  rr <- vapply(out,function(r) r$role,character(1))
  if (!all(setdiff(roles,"lookup") %in% rr) || sum(rr=="primary")!=1L ||
      !identical(out[["observations"]]$role,"primary") ||
      !identical(out[["environment"]]$sha256,m$environment_digest) ||
      !identical(out[["validation"]]$path,m$validation_path)) bad()
  out
}

