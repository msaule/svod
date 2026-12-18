emit <- function(x,name) {
  dest <- file.path(panel_root,name)
  write.csv(x,dest,row.names=FALSE,na="",fileEncoding="UTF-8")
  dest
}
bundle <- function(dir,key) {
  meta <- switch(dir, comp_a="comparison.csv",history_a="historical.csv")
  pins <- read_utf8(file.path(panel_root,dir,meta))
  svod::svod_open(file.path(panel_root,dir,key),pins$sha256[match(key,pins$dataset_id)])
}
check_context <- function() {
  res <- list()
  for (dir in c("comp_a","history_a")) {
    index <- read_utf8(file.path(panel_root,dir,if(dir=="comp_a") "comparison.csv" else "historical.csv"))
    for (key in index$dataset_id) {
      handle <- bundle(dir,key)
      data <- svod::svod_get(handle)
      n <- match(key,index$dataset_id)
      stopifnot(nrow(data)==as.integer(index$rows[n]),
                sum(is.na(data$value))==as.integer(index$missing[n]),
                identical(svod::svod_get(handle,"lineage")$obs_id,data$obs_id),
                nrow(svod::svod_codebook(handle))==ncol(data))
      if (key=="mpd_east") stopifnot(identical(as.integer(table(svod::svod_get(handle,"bibliography")$sheet)),c(102L,184L)))
      res[[key]] <- data.frame(dataset_id=key, rows=nrow(data),reported=sum(!is.na(data$value)))
    }
  }
  emit(do.call(rbind,res),"context_check.csv")
}
transition <- function() {
  roster <- strsplit("ARM AZE BLR EST GEO KAZ KGZ LVA LTU MDA RUS TJK TKM UKR UZB POL CZE SVK HUN ROU BGR"," ")[[1]]
  gdp <- svod::svod_get(bundle("comp_a","mpd_east"))
  gdp <- subset(gdp,measure=="GDP per capita" & iso3 %in% roster & year>=1990)
  cat_file <- file.path(private_root,"expansion/first/catalog.csv")
  pin <- read_utf8(cat_file)
  life <- svod::svod_get(svod::svod_open(file.path(dirname(cat_file),"wdi_demography"),
                      pin$sha256[pin$dataset_id=="wdi_demography"]))
  life <- subset(life, indicator=="SP.DYN.LE00.IN")
  original <- svod::svod_get(svod::svod_open(file.path(private_root,"verified_a/wdi_life_expectancy"),
            "e19e1f11b5e2c9a1fa5e6c255a0bee7df19abfdc382308dddb1b6c397e44340e"))
  frozen <- transform(original,value=life_expectancy)
  evaluate <- function(data,tag,codes,stop_year) {
    grid <- expand.grid(iso3=codes,baseline=1990:1991,years_required=c(1,3),stringsAsFactors=FALSE)
    do.call(rbind,lapply(seq_len(nrow(grid)),function(i) {
      g <- grid[i,]
      z <- data[data$iso3==g$iso3,]
      stopifnot(!anyDuplicated(z$year))
      yr <- g$baseline:stop_year
      y <- z$value[match(yr,z$year)]
      gaps <- anyNA(y)
      trough <- if (anyNA(y[yr<=1999])) NA_integer_ else which.min(y[yr<=1999])
      start <- NA_integer_
      if (!is.na(trough)) {
        runs <- rle(!is.na(y) & y>=y[1] & seq_along(y)>trough)
        hit <- which(runs$values & runs$lengths>=g$years_required)[1]
        if (!is.na(hit)) start <- 1L+sum(runs$lengths[seq_len(hit-1L)])
      }
      state <- if (is.na(trough)) "missing baseline or trough window" else if (!is.na(start)) "reached" else if (gaps) "incomplete" else "censored"
      data.frame(g,measure=tag,stop_year=stop_year,gaps=gaps,low_year=yr[trough],
                 change_at_low=y[trough]-y[1],first_return=yr[start],status=state)
    }))
  }
  ref <- read.csv(file.path(private_root,"sensitivity.csv"),na.strings="")
  frozen_run <- evaluate(frozen,"original",sort(unique(frozen$iso3)),2019)
  a <- merge(frozen_run,ref,by=c("iso3","baseline","years_required"))
  stopifnot(nrow(a)==32, identical(a$low_year.x,a$low_year.y),identical(a$first_return.x,a$first_return.y),
            identical(a$status.x,a$status.y),max(abs(a$change_at_low.x-a$change_at_low.y))<1e-12)
  combined <- do.call(rbind,lapply(c(2019L,2022L),function(end) {
    rbind(evaluate(gdp,"gdp_pc",roster,end),
          evaluate(life,"life_years",roster,end))
  }))
  stopifnot(nrow(combined)==336L)
  combined$balanced_pair <- ave(!combined$gaps,combined$iso3,combined$baseline,combined$stop_year,FUN=all)
  c(emit(combined,"transition_results.csv"),emit(frozen_run,"replicated_pilot.csv"))
}
