setwd("../svod-private/extended")
source("START.R")
stopifnot(nrow(catalog)==90L,!anyDuplicated(catalog$dataset_id))
idx <- subset(catalog,startsWith(dataset_id,"bis_"))
stopifnot(nrow(idx)==8L)
for (i in seq_len(nrow(idx))) {
 id <- idx$dataset_id[i]
 h <- open_local(id)
 d <- svod::svod_get(h)
 s <- svod::svod_get(h,"series")
 stopifnot(nrow(d)==idx$rows[i],sum(is.na(d$value))==idx$missing[i],
   !anyDuplicated(d[c("series","period")]), !anyDuplicated(s$series),setequal(d$series,s$series),
   identical(d$obs_id,svod::svod_get(h,"lineage")$obs_id),
   nrow(svod::svod_codebook(h))==ncol(d),identical(is.na(d$value),!is.na(d$source_flag)))
 if(id=="bis_policy_daily") {
  stopifnot(all(d$area=="RU"),!anyNA(as.Date(d$period)),all(diff(as.Date(d$period))==1))
 }
 if(id=="bis_prices"){
  ru <- subset(d,area=="RU")
  prices <- subset(ru,series=="M:RU:628")
  yoy <- subset(ru,series=="M:RU:771")
  stopifnot(all(tail(prices$period,-12)==yoy$period))
  error <- max(abs(100*(tail(prices$value,-12)/head(prices$value,-12)-1)-yoy$value))
  cat("CPI YoY maximum difference in percentage points",error,"\n")
  stopifnot(error<0.001)
 }
 cat(id,nrow(d),"verified\n")
}
