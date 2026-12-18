# Standalone client lane. Dependency provisioning is separate.
stopifnot(file.exists("pkg/svod/DESCRIPTION"))
print(sessionInfo())
version <- read.dcf("pkg/svod/DESCRIPTION")[1L,"Version"]
exe <- file.path(R.home("bin"),if (.Platform$OS.type=="windows") "R.exe" else "R")
run <- function(cmd) {
  status <- system2(exe,c("CMD",cmd))
  if (status!=0L) stop("Failed R CMD ",cmd[1L])
}
run(c("build","pkg/svod"))
tarball <- paste0("svod_",version,".tar.gz")
stopifnot(file.size(tarball)<2*1024^2)
print(openssl::sha256(file(tarball,"rb")))
run(c("check","--as-cran","--no-manual",tarball))
log <- readLines("svod.Rcheck/00check.log")
summary <- grep("^Status:",log,value=TRUE)
stopifnot(length(summary)==1L)
# Only the guide-required data citation location is an accepted local NOTE.
if (!identical(summary,"Status: OK")) {
  stopifnot(identical(summary,"Status: 1 NOTE"),
    any(grepl("inst/extdata/example/CITATION.bib",log,fixed=TRUE)))
}
checks <- readLines("svod.Rcheck/tests/testthat.Rout")
stopifnot(any(grepl("FAIL 0 .*WARN 0 .*SKIP 0 .*PASS [1-9]",checks)))
cat("Offline client lane passed. Review session, checks and note before release.\n")
