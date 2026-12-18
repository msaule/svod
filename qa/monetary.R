# Run in the extended folder with svod 0.1.2 installed.
source("START.R")
bis_series <- function(id,key) {
 h <- open_local(id)
 d <- svod::svod_get(h)
 s <- svod::svod_get(h,"series")
 stopifnot(length(key)==1L, key %in% s$series, !anyDuplicated(s$series))
 x <- d[d$series==key,]
 x <- x[order(x$period),]
 stopifnot(!anyDuplicated(x$period))
 attr(x,"source_metadata") <- s[s$series==key,]
 x
}
rates <- bis_series("bis_policy","M:RU")
prices <- bis_series("bis_prices","M:RU:771")
monthly <- merge(rates[c("period","value")],prices[c("period","value")],
 by="period",all=TRUE,suffixes=c("_policy_end_pct","_cpi_yoy_pct"))
# Same-month comparison for descriptive analysis. This is not an expected real rate.
monthly$gap_pp <- monthly$value_policy_end_pct-monthly$value_cpi_yoy_pct
monthly$instrument <- ifelse(monthly$period<"2013-09","refinancing","key")
print(tail(monthly,12))
