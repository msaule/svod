args <- commandArgs(TRUE)
for (root in args) {
  x <- read.csv(file.path(root,"data","observations.csv"),encoding="UTF-8",colClasses="character")
  stopifnot(identical(as.integer(x$population_thousands),c(100L,110L,60L,63L,40L,47L)),
    identical(x$name_ru,rep(c("\u0418\u0442\u043e\u0433\u043e","\u0421\u0435\u0432\u0435\u0440","\u042e\u0433"),each=2)),
    identical(x$entity_id,rep(sprintf("T%02d",0:2),each=2)),
    identical(x$reference_date,rep(c("2000-01-01","2010-01-01"),3)))
  cat(root, "fresh R verification passed\n")
}
