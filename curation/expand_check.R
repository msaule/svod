# Run from svod-project with the installed reader on R_LIBS.
library(svod)
stopifnot(packageVersion("svod") >= "0.1.2")
root <- file.path("..", "svod-private", "expansion", commandArgs(TRUE)[1L])
index <- read.csv(file.path(root, "catalog.csv"), fileEncoding="UTF-8", check.names=FALSE)
stopifnot(nrow(index) == 38, !anyDuplicated(index$dataset_id))
for (i in seq_len(nrow(index))) {
  meta <- index[i, ]
  folder <- file.path(root, meta$dataset_id)
  cat(meta$dataset_id, " ")
  handle <- svod_open(folder, meta$sha256)
  x <- svod_get(handle)
  stopifnot(nrow(x) == meta$rows, nrow(svod_codebook(handle)) == ncol(x),
            nrow(svod_sources(handle)) > 0, length(svod_cite(handle)) > 0)
  ref <- read.csv(file.path(folder,"data","observations.csv"), fileEncoding="UTF-8",
                  colClasses="character", na.strings="", check.names=FALSE)
  keys <- if (meta$dataset_id == "ussr_population") c("entity_id","reference_date") else "obs_id"
  stopifnot(identical(c(keys,setdiff(names(ref),keys)),names(x)))
  for (n in names(ref)) {
    want <- ref[[n]]
    actual <- x[[n]]
    if (inherits(actual,"Date")) actual <- as.character(actual)
    if (is.numeric(actual)) {
      stopifnot(identical(as.numeric(actual),as.numeric(want)))
    } else stopifnot(identical(actual,want))
  }
  if ("value" %in% names(x)) {
    stopifnot(sum(is.na(x$value))==meta$missing,all(is.na(x$value)==(x$status=="missing")))
    stopifnot(identical(svod_get(handle,columns="value")$value, x$value))
  }
  cat(nrow(x), "OK\n")
}
cat("PASS installed svod",as.character(packageVersion("svod")),R.version.string,"all fields and missingness\n")

