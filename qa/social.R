p <- "../svod-private/panel/soc_a"
idx <- read.csv(file.path(p,"social.csv"))
for(i in seq_len(nrow(idx))) {
 id <- idx$dataset_id[i]
 h <- svod::svod_open(file.path(p,id),idx$sha256[i])
 x <- svod::svod_get(h)
 stopifnot(nrow(x)==idx$rows[i],sum(is.na(x$value))==idx$missing[i],
  ncol(x)==nrow(svod::svod_codebook(h)),identical(x$obs_id,svod::svod_get(h,"lineage")$obs_id))
 if(id=="ebrd_transition") {
   stopifnot(all(table(x$country,x$year,x$measure)==1),length(unique(x$country))==35,all(na.omit(x$value)>=1 & na.omit(x$value)<=4.34))
 } else {
   stopifnot(all(table(x$iso3,x$year,x$indicator)==1),setequal(x$year,1950:2023),length(unique(x$iso3))==21)
   if(id=="wpp_structure") {
     m <- xtabs(value~iso3+year+indicator,x)
     err <- max(abs(m[,,"M"]-m[,,"N"]-m[,,"O"]))
     print(err)
     stopifnot(err<=0.00101)
   }
 }
 cat(id,nrow(x),"rows passed\n")
}
r <- read.csv("../svod-private/panel/transition_results.csv")
stopifnot(all(r$balanced_pair))
print(xtabs(~baseline+years_required+measure+stop_year,subset(r,status=="censored")))
