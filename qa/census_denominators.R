# From svod-project with svod installed. Only use these figures for denominator sensitivity.
source("../svod-private/library/START.R",chdir=TRUE)
earlier <- subset(get_local("rus_ethnicity_2010"), reference=="total")
later <- get_local("rus_ethnicity_2021")
denominators <- function(x, year, keys) {
  stopifnot(!anyDuplicated(x$row_id),all(x$year==year),all(x$unit=="persons"))
  ids <- match(keys,x$row_id)
  stopifnot(!anyNA(ids),x$category[ids[4]]=="\u0420\u0443\u0441\u0441\u043a\u0438\u0435")
  v <- x$value[ids]
  stopifnot(v[1]==sum(v[2:3]),v[4]<=v[2])
  data.frame(year,total=v[1],stated=v[2],unspecified=v[3],russian_ethnicity=v[4],
             unspecified_pct=100*v[3]/v[1],among_all_pct=100*v[4]/v[1],among_stated_pct=100*v[4]/v[2])
}
result <- rbind(denominators(earlier,2010,c(6,7,203,137)),denominators(later,2021,c(3,1,2,4)))
print(result)
write.csv(result,"../svod-private/evidence/census-denominators.csv",row.names=FALSE)
