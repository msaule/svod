source("curation/validate.R",encoding="UTF-8")
ref <- read_text("../svod-private/page36.csv")
dates <- c("1979-01-17","1989-01-12","1990-01-01")
ids <- sprintf("SU%02d",0:15)
stopifnot(identical(names(ref),c("name_ru",substr(dates,1,4))),nrow(ref)==16L)
expected <- setNames(as.integer(unlist(ref[-1],use.names=FALSE)),
                     paste(rep(ids,3),rep(dates,each=16)))
x <- validate_panel("../soviet_population.csv",expected)
x <- x[order(x$entity_id,x$reference_date,method="radix"),]
stopifnot(all(x$name_ru==ref$name_ru[match(x$entity_id,ids)]),
          all(x$source_page==36L),all(x$basis==rep(c("census","census","start_of_year"),16)),
          all(x$population_thousands[1:3]==c(262436,286731,288624)),
          all(x$population_thousands[4:5]==c(137551,147400)),
          all(x$population_thousands[37:38]==c(3801,5109)))
m <- matrix(x$population_thousands,ncol=3,byrow=TRUE)
stopifnot(sum(m[-1,2]-m[-1,1])==24295,
          all(round(100*(m[c(1,13),2]/m[c(1,13),1]-1),1)==c(9.3,34.4)))
lookup <- data.frame(x[c("entity_id","reference_date")],
  obs_id=paste("S01-1990",x$entity_id,x$reference_date,sep="-"),
  cell_id=paste("p36",x$name_ru,substr(x$reference_date,1,4),sep="/"))
stopifnot(!anyDuplicated(lookup$obs_id), !anyDuplicated(lookup$cell_id),
          lookup$obs_id[match("p36/РСФСР/1989",lookup$cell_id)]=="S01-1990-SU01-1989-01-12",
          lookup$cell_id[match("S01-1990-SU01-1989-01-12",lookup$obs_id)]=="p36/РСФСР/1989")
write.csv(lookup,"../svod-private/lookup.csv",row.names=FALSE,fileEncoding="UTF-8")
cat("Passed 48 comparisons to prior extraction, labels, dates, basis, totals, changes, bidirectional lookup.\nIndependent verification pending. No rights approval.\n")
