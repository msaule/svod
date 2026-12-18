# Run in the new regional library. Use source("LATEST.R", chdir=TRUE).
source("START.R")
find_measure <- function(text) {
  stopifnot(is.character(text),length(text)==1L,nzchar(text))
  measures[Reduce("|",lapply(measures[c("indicator","measure_ru","subsection_ru","section_ru")],
    function(x) grepl(text,x,fixed=TRUE))),]
}
region_series <- function(id,series_id) {
  h <- open_local(id)
  dictionary <- svod::svod_get(h,"series")
  editions <- svod::svod_get(h,"editions")
  stopifnot(length(series_id)==1,series_id %in% dictionary$series)
  x <- svod::svod_get(h)
  x <- x[x$series==series_id,]
  meta <- dictionary[match(x$series,dictionary$series),]
  x$measure_ru <- meta$measure_ru
  x$breakdown_ru <- meta$subsection_ru
  x$unit_ru <- meta$unit_ru
  x$source_ru <- editions$source_ru[match(x$edition,editions$edition)]
  if(any(!is.na(x$note_id))) {
    notes <- svod::svod_get(h,"notes")
    x$note <- notes$note[match(x$note_id,notes$note_id)]
  }
  x
}
# Return every matching row, retaining any repeat across publication years.
recent <- subset(measures,last_reported==2025 & unit_ru!="ND")
stopifnot(nrow(recent)>0)
example <- region_series(recent$dataset_id[1],recent$series[1])
print(head(subset(example,year==2025,select=c(territory,level,year,value,unit_ru,measure_ru,source_ru)),3))
print(table(example$status,example$year))
