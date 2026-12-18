out <- commandArgs(TRUE)
stopifnot(length(out)==1L,grepl("^[a-z0-9_-]+$",out))
Sys.setenv(SVOD_OUT=file.path("release-staging",out))
targets::tar_make(script="curation/_targets.R",store=file.path("_targets",out),reporter="balanced")
