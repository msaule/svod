source("curation/validate.R", encoding="UTF-8")
reject <- function(expr, expected) {
  msg <- tryCatch({force(expr); ""},error=conditionMessage)
  demand(identical(msg,expected),paste("unexpected result",msg))
}
x <- example_panel()
a <- x$population_thousands[c(1,3,5)]
b <- x$population_thousands[c(2,4,6)]
stopifnot(all(b-a==c(10,3,7)),all(round(100*(b/a-1),1)==c(10,5,17.5)))
cat("A01 six records and exact changes passed\n")
tmp <- tempfile()
y <- x
y$population_thousands[c(4,6)] <- y$population_thousands[c(6,4)]
write.csv(y,tmp,row.names=FALSE,fileEncoding="UTF-8")
reject(example_panel(tmp),"cell mismatch")
write.csv(x[c(1:5,4),],tmp,row.names=FALSE,fileEncoding="UTF-8")
reject(example_panel(tmp),"key mismatch")
unlink(tmp)
cat("A02 swap and duplicate rejected\n")
valid_missing(c(0,NA),c(NA,"suppressed"))
reject(valid_missing(NA,NA),"missingness")
reject(valid_missing(0,"suppressed"),"missingness")
cat("A03 missingness passed\n")
split_test <- function(t=c("a","b"),w=c(.7,.3),k="count") allocate_count(100,t,w,"fixture",k)
stopifnot(all(split_test()==c(70,30)))
reject(split_test(w=NULL),"allocation rejected")
reject(split_test(t=c("a","a")),"allocation rejected")
reject(split_test(t=c("a",NA)),"allocation rejected")
reject(split_test(k="rate"),"allocation rejected")
cat("A06 split and invalid allocations passed\n")
mock <- as.list(setNames(rep(TRUE,7),c("attribution","owner","independent_review","real_series","checks_complete","identifier","privacy")))
reject(public_gate(mock),"public staging denied")
cat("A07 missing rights denied, export inspection due M2\n")
