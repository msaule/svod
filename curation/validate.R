demand <- function(ok, message) {
  if (!isTRUE(ok)) stop(message, call. = FALSE)
}
read_text <- function(path) {
  raw <- readBin(path, "raw", file.size(path))
  demand(!any(raw == as.raw(0)), "NUL byte")
  s <- rawToChar(raw)
  demand(validUTF8(s) && !grepl("\uFFFD", s, fixed = TRUE), "bad encoding")
  read.csv(path, colClasses="character", na.strings=NULL, comment.char="",
           check.names=FALSE, encoding="UTF-8", fill=FALSE)
}
validate_panel <- function(path, expected) {
  x <- read_text(path)
  schema <- read_text("schemas/population.csv")
  demand(identical(names(x), schema$field_name), "header mismatch")
  demand(!anyNA(x) && all(nzchar(as.matrix(x))), "missing field")
  key <- paste(x$entity_id, x$reference_date)
  demand(!anyDuplicated(key) && setequal(key, names(expected)), "key mismatch")
  for (nm in c("population_thousands","source_page")) {
    demand(all(grepl("^[1-9][0-9]*$", x[[nm]])), "invalid count")
    x[[nm]] <- as.integer(x[[nm]])
    demand(!anyNA(x[[nm]]), "integer overflow")
  }
  demand(all(x$level == ifelse(grepl("00$",x$entity_id),"union","republic")), "wrong level")
  for (g in split(x,x$reference_date)) {
    demand(sum(g$level=="union")==1L && sum(g$population_thousands[g$level=="republic"]) ==
           g$population_thousands[g$level=="union"], "incorrect total")
  }
  demand(all(x$population_thousands == expected[key]), "cell mismatch")
  x
}
example_panel <- function(path="fixtures/example_population.csv") {
  expected <- setNames(c(100,60,40,110,63,47),
    paste(rep(c("T00","T01","T02"),2),rep(c("2000-01-01","2010-01-01"),each=3)))
  x <- validate_panel(path, expected)
  j <- match(x$entity_id,c("T00","T01","T02"))
  demand(all(x$name_en == c("Example total","North","South")[j]) &&
    all(x$name_ru == c("Итого","Север","Юг")[j]) &&
    all(x$basis=="census" & x$source_page==1L), "example labels")
  x[order(x$entity_id,x$reference_date,method="radix"),]
}
valid_missing <- function(value, reason) {
  valid <- c("not_collected","not_applicable","suppressed","unavailable","illegible","unknown")
  demand(length(value)==length(reason) &&
    all(ifelse(is.na(value),reason %in% valid,is.finite(value) & is.na(reason))),"missingness")
}
allocate_count <- function(value, target, weights, evidence, kind="count") {
  demand(kind=="count" && length(value)==1L && is.finite(value) && value>=0 &&
    length(weights)==length(target) && !anyNA(target) && all(nzchar(target)) &&
    !anyDuplicated(target) && all(is.finite(weights) & weights>=0) &&
    abs(sum(weights)-1)<=1e-6 && isTRUE(nzchar(evidence,keepNA=TRUE)), "allocation rejected")
  setNames(value*weights,target)
}
public_gate <- function(record) {
  required <- c("archive_rights","attribution","owner","independent_review","real_series",
                "checks_complete","identifier","privacy")
  demand(!anyDuplicated(names(record)) && all(vapply(required,function(k)
    isTRUE(record[[k]]),logical(1))),"public staging denied")
  invisible(TRUE)
}
