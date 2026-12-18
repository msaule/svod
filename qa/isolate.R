# Rehydrate the exact locked versions from already installed packages, without network access.
out <- commandArgs(TRUE)
stopifnot(length(out)==1L, dir.create(out))
lock <- jsonlite::read_json("curation/renv.lock")
stopifnot(as.character(getRversion())==lock$R$Version)
for (nm in names(lock$Packages)) {
  pkg <- lock$Packages[[nm]]
  src <- find.package(nm)
  if (packageDescription(nm)$Version != pkg$Version) stop("Version mismatch for ",nm)
  if (dirname(src)!=.Library) stopifnot(file.copy(src,out,recursive=TRUE))
}
cat("Verified",length(lock$Packages),"locked dependency versions on",R.version.string,"\n")
