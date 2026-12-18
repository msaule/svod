# Run inside the evidence folder with svod 0.1.2 and the original library available.
source("../library/START.R",chdir=TRUE)
trade_root <- normalizePath("trade_a",mustWork=TRUE)
trade_catalog <- local({
 path <- file.path(trade_root,"catalog.csv")
 con <- file(path,"rb")
 on.exit(close(con))
 stopifnot(paste0(openssl::sha256(con),collapse="")=="22e4a16c32735b5e787e2dc947fe7a60c8d4ecafad99d45f5cfbea2f372f1ff8")
 read.csv(path,fileEncoding="UTF-8")
})
read_revision <- function(id) {
 i <- match(id,trade_catalog$dataset_id)
 h <- svod::svod_open(file.path(trade_root,id),trade_catalog$sha256[i])
 x <- svod::svod_get(h)
 y <- get_local(id)
 stopifnot(nrow(x)==trade_catalog$rows[i],!anyDuplicated(x$obs_id),
           identical(x$obs_id,svod::svod_get(h,"lineage")$obs_id))
 rows <- match(y$obs_id,x$obs_id)
 for(k in setdiff(names(y),"page"))stopifnot(identical(y[[k]],x[[k]][rows]))
 cat(id,trade_catalog$version[i],nrow(x),"rows,",length(rows),"original IDs retained\n")
 x
}
annual <- read_revision("ussr_foreign_flows")
partners <- read_revision("ussr_trade_partners")
stopifnot(all(annual$page==6),nrow(annual)==114,nrow(partners)==504,
 all(table(partners$year,partners$category,partners$measure)==1),
 sum(partners$value==0)==3,identical(!is.na(partners$source_flag),partners$value==0))
by_partner <- xtabs(value~year+category+measure,partners)
stopifnot(max(abs(by_partner[,,"turnover"]-by_partner[,,"exports"]-by_partner[,,"imports"]))<1e-8)
print(subset(partners,value==0))
