# Run from the library directory. Each open checks the pinned release.
source("START.R")
print(table(catalog$collection))
# Get the two published versions of the 1989 census total.
pilot <- get_local("ussr_population")
later <- get_local("ussr_population_1990")
a <- subset(pilot, level == "union" & reference_date == "1989-01-12")
b <- subset(later, period == "1989")
stopifnot(nrow(b)==16, sum(b$value,na.rm=TRUE)==a$population_thousands,
          sum(is.na(b$value))==1, b$raw_value[is.na(b$value)]=="266731")
print(b[is.na(b$value),])
# Compare editions without replacing earlier estimates.
rev_table <- read.csv("rsfsr_revisions.csv")
print(subset(rev_table, year >= 1961))
# Decode a regional series using its dictionary, including the source units.
regional <- function(id, series_id) {
  h <- open_local(id)
  x <- svod::svod_get(h)
  dict <- svod::svod_get(h,"series")
  stopifnot(length(series_id)==1L,series_id %in% dict$series,!anyDuplicated(dict$series))
  d <- x[x$series==series_id,]
  code <- match(d$series,dict$series)
  d$measure_ru <- dict$measure_ru[code]
  d$unit_ru <- dict$unit_ru[code]
  if(any(!is.na(d$note_id))) {
    notes <- svod::svod_get(h,"notes")
    stopifnot(!anyDuplicated(notes$note_id),all(na.omit(d$note_id) %in% notes$note_id))
    d$note <- notes$note[match(d$note_id,notes$note_id)]
  }
  d
}
d <- regional("rus_regions_01","s006747dccf04")
stopifnot(nrow(d)==2112L, sum(is.na(d$value))==36L)
print(head(d[c("territory","level","year","value","measure_ru","unit_ru")],2))
# Tabulate right censoring at the end of each window.
study <- read.csv("transition_results.csv")
stopifnot(nrow(study)==336,all(study$balanced_pair))
print(xtabs(~baseline+years_required+stop_year,subset(study,measure=="gdp_pc" & status=="censored")))
