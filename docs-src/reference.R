# Build locally with the installed package on R_LIBS. No public domain is configured.
stopifnot(packageVersion("svod")==package_version("0.1.2"))
cfg <- list(destination="../../docs-src/site/reference",
  template=list(bootstrap=5),
  navbar=list(structure=list(left=c("intro","reference","articles"),right=c("lightswitch"))))
pkgdown::build_site("pkg/svod",override=cfg,preview=FALSE,new_process=FALSE,install=FALSE,quiet=TRUE)
