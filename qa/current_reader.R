# Run inside the evidence folder with svod 0.1.2 and the original library available.
source("../library/START.R",chdir=TRUE)
revision_root <- normalizePath("revisions",mustWork=TRUE)
revision_catalog <- local({
 path <- file.path(revision_root,"catalog.csv")
 con <- file(path,"rb")
 on.exit(close(con))
 stopifnot(paste0(openssl::sha256(con),collapse="")=="4cc674c44cc5a293fb846ba8c347d62412eca4e5509fd09f8744729421fa97b6")
 read.csv(path,fileEncoding="UTF-8")
})
read_revision <- function(id) {
 i <- match(id,revision_catalog$dataset_id)
 h <- svod::svod_open(file.path(revision_root,id),revision_catalog$sha256[i])
 x <- svod::svod_get(h)
 y <- get_local(id)
 stopifnot(nrow(x)==revision_catalog$rows[i],!anyDuplicated(x$obs_id),
           identical(x$obs_id,svod::svod_get(h,"lineage")$obs_id))
 rows <- match(y$obs_id,x$obs_id)
 for(k in setdiff(names(y),"page"))stopifnot(identical(y[[k]],x[[k]][rows]))
 cat(id,revision_catalog$version[i],nrow(x),"rows,",length(rows),"original IDs retained\n")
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

eurostat <- read_revision("eurostat_january")
poland <- read_revision("poland_population")
stopifnot(identical(eurostat,get_local("eurostat_january")),
          identical(poland,get_local("poland_population")))
combined <- catalog
ids <- match(revision_catalog$dataset_id,combined$dataset_id)
for (col in names(revision_catalog)) combined[ids,col] <- revision_catalog[[col]]
for (i in ids) {
  id <- combined$dataset_id[i]
  manifest <- jsonlite::read_json(file.path(revision_root,id,"manifest.json"))
  combined$scope[i] <- manifest$scope
  combined$method[i] <- manifest$methodology
}
get_current <- function(id) {
  if (!id %in% revision_catalog$dataset_id) return(get_local(id))
  i <- match(id,combined$dataset_id)
  svod::svod_get(svod::svod_open(file.path(revision_root,id),combined$sha256[i]))
}
stopifnot(nrow(combined)==82,!anyDuplicated(combined$dataset_id),sum(combined$reported)==1014860,
          sum(combined$missing)==240573,identical(get_current("ussr_trade_partners"),partners),
          identical(get_current("ussr_population"),get_local("ussr_population")))
print(colSums(combined[c("rows","reported","missing")]))

