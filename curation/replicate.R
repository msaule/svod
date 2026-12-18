# Run in an independent R process with the installed package on the library path.
library(svod)
root <- "../svod-private"
pins <- c(ussr_population="339a607b442e3324e83f1955bdfb243cca0046bdc19a203ac44157b0c8680772",
          wdi_life_expectancy="e19e1f11b5e2c9a1fa5e6c255a0bee7df19abfdc382308dddb1b6c397e44340e")
read <- function(id) {
  d <- svod_open(file.path(root,"verified_a",id),pins[[id]])
  z <- svod_get(d)
  k <- svod_get(d,"lookup")
  l <- svod_get(d,"lineage")
  stopifnot(nrow(k)==nrow(z),nrow(l)==nrow(z),length(svod_cite(d))==2,
            all(svod_get(d,"coverage")$status=="complete"),
            all(l$input_id[match(k$obs_id,l$obs_id)]==k$cell_id))
  z
}
pop <- read("ussr_population")
stopifnot(nrow(pop)==48,all(table(pop$reference_date)==16L))
dates <- sort(unique(pop$reference_date))
tots <- vapply(dates,function(day) sum(pop$population_thousands[
  pop$reference_date==day & pop$level=="republic"]),numeric(1))
stopifnot(all(tots==c(262436,286731,288624)))
by_date <- function(i) {
  p <- pop[pop$reference_date==dates[i] & pop$level=="republic",]
  stopifnot(all(p$basis=="census"))
  p[c("entity_id","name_en","population_thousands")]
}
changes <- merge(by_date(1),by_date(2),by=c("entity_id","name_en"),suffixes=c("_1979","_1989"))
changes$added_thousands <- changes$population_thousands_1989 - changes$population_thousands_1979
changes$growth_pct <- 100*changes$added_thousands/changes$population_thousands_1979
stopifnot(nrow(changes)==15L,sum(changes$added_thousands)==24295,
          changes$entity_id[which.max(changes$added_thousands)]=="SU01",
          changes$entity_id[which.max(changes$growth_pct)]=="SU12")
write.csv(changes,file.path(root,"republic_changes.csv"),row.names=FALSE,fileEncoding="UTF-8")
cat("S01 reproduced all three published totals and all 15 republic changes.\n")
life <- read("wdi_life_expectancy")
stopifnot(nrow(life)==240L,all(table(life$iso3,life$year)==1L),!anyNA(life))
grid <- expand.grid(iso3=unique(life$iso3),baseline=1990:1991,years_required=c(1,3),stringsAsFactors=FALSE)
results <- lapply(seq_len(nrow(grid)),function(i) {
  g <- grid[i,]
  z <- life[life$iso3==g$iso3 & life$year>=g$baseline,]
  stopifnot(identical(z$year,seq.int(g$baseline,2019L)))
  y <- z$life_expectancy
  lo <- which.min(y[z$year<=1999])
  # Run lengths provide an algorithm independent of the Python window search.
  runs <- rle(y[-seq_len(lo)]>=y[1])
  hit <- which(runs$values & runs$lengths>=g$years_required)[1]
  start <- if(is.na(hit)) NA_integer_ else lo+1L+sum(runs$lengths[seq_len(hit-1)])
  data.frame(g,low_year=z$year[lo],change_at_low=y[lo]-y[1],
    first_return=z$year[start],status=if(is.na(start)) "censored" else "reached")
})
got <- do.call(rbind,results)
ref <- read.csv(file.path(root,"sensitivity.csv"),na.strings="")
j <- merge(got,ref,by=names(grid))
stopifnot(nrow(j)==32L,!anyDuplicated(j[names(grid)]),
          identical(j$low_year.x,j$low_year.y),identical(j$status.x,j$status.y),
          identical(j$first_return.x,j$first_return.y),
          max(abs(j$change_at_low.x-j$change_at_low.y))<1e-12)
write.csv(got,file.path(root,"sensitivity_R.csv"),row.names=FALSE)
cat("S29 reproduced all 32 baseline and duration comparisons within 1e-12 years.\n")
