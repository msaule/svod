# Run from the municipal library with svod 0.1.2 installed.
source("START.R")
municipal_panel <- function() {
  panel <- NULL
  for(i in seq_len(nrow(catalog))) {
    id <- catalog$dataset_id[i]
    h <- open_local(id)
    x <- svod::svod_get(h)
    stopifnot(nrow(x)==33896L, sum(is.na(x$value))==catalog$missing[i],
              identical(svod::svod_get(h,"lineage")$obs_id,x$obs_id),
              !anyDuplicated(x[c("oktmo","year")]),all(nchar(x$oktmo)==8L))
    common <- x[c("obs_id","oktmo","region","territory","level","not_zato","year")]
    if(is.null(panel))panel <- common
    stopifnot(identical(panel[names(common)],common))
    panel[[sub("^mun_","",id)]] <- x$value
    message(id," verified")
  }
  panel
}
municipal <- municipal_panel()
stopifnot(length(unique(municipal$oktmo))==2266L,length(unique(municipal$region))==80L)
complete <- subset(municipal,!is.na(average_population))
next_january <- municipal$population[match(paste(complete$oktmo,complete$year+1),paste(municipal$oktmo,municipal$year))]
stopifnot(nrow(complete)==30149L,
  all(next_january==with(complete,population+births-deaths+migration)),
  all(complete$average_population==(complete$population+next_january)/2))
for(k in c(mortality_rate="deaths",birth_rate="births",migration_rate="migration")) {
 rate <- switch(k,deaths="mortality_rate",births="birth_rate",migration="migration_rate")
 err <- abs(complete[[k]]/complete$average_population-complete[[rate]])
 stopifnot(max(err)<=5.00001e-7)
}
print(table(complete$year))
# Within-unit analysis only. Avoid interpreting crude rates as age-standardized rates.
example <- subset(complete,oktmo==complete$oktmo[1] & year>=2011)
print(head(example[c("oktmo","territory","year","births","deaths","migration")]))
