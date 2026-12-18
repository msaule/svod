setwd("../svod-private/current")
source("START.R")
stopifnot(nrow(catalog)==82L,!anyDuplicated(catalog$dataset_id))
for(i in seq_len(nrow(catalog))) {
 id <- catalog$dataset_id[i]
 h <- open_local(id)
 d <- svod::svod_get(h)
 v <- if(id=="ussr_population") d$population_thousands else d$value
 stopifnot(nrow(d)==catalog$rows[i],length(v)==nrow(d),sum(is.na(v))==catalog$missing[i],ncol(d)==nrow(svod::svod_codebook(h)))
 if(startsWith(id,"rus_regions_")) {
  s <- svod::svod_get(h,"series")
  stopifnot(!anyDuplicated(s$series),all(d$series %in% s$series))
 }
 if(id=="eurostat_january")stopifnot(all(table(d$year,d$group_id)==1),length(unique(d$group_id))==23)
 if(id=="poland_population")stopifnot(all(table(d$year,d$group_id)==1),length(unique(d$group_id))==16)
 cat(i,id,nrow(d),"passed\n")
}
print(sessionInfo())

