library(svod)
p <- system.file("extdata","example",package="svod",mustWork=TRUE)
r <- svod_open(p)
x <- svod_get(r)
stopifnot(nrow(x)==6,identical(x$population_thousands,c(100L,110L,60L,63L,40L,47L)),
          inherits(x$reference_date,"Date"),identical(x$name_ru[5],"\u042e\u0433"),
          nrow(svod_sources(r))==1,nrow(svod_codebook(r))==8,
          identical(names(svod_cite(r)),"release"),isTRUE(attr(svod_example(),"synthetic")))
print(svod_cite(r))
print(x)
