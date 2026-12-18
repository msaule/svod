parse_table <- function(bytes,spec,r,m) {
  bad <- function() fail("schema","Check CSV encoding, types, nulls and unique ordered keys.",m,r$resource_id)
  fields <- spec[["fields"]]
  if (!length(fields) || !is.list(fields) || !count(r[["row_count"]]) ||
      !strings(r[["primary_key"]]) || !length(r$primary_key) ||
      !identical(r$primary_key,spec[["primary_key"]])) bad()
  keys <- unlist(r$primary_key,use.names=FALSE)
  if (anyDuplicated(keys)) bad()
  txt <- tryCatch(rawToChar(bytes),error=function(e) bad())
  if (!validUTF8(txt) || grepl("\ufffd|\r|^\ufeff",txt) || !endsWith(txt,"\n")) bad()
  Encoding(txt) <- "UTF-8"
  x <- tryCatch(utils::read.csv(text=substr(txt,1,nchar(txt)-1L),check.names=FALSE,na.strings="",strip.white=FALSE,
    row.names=NULL,colClasses="character",fill=FALSE,blank.lines.skip=FALSE,comment.char="",
    encoding="UTF-8"),warning=function(w) bad(),error=function(e) bad())
  if (nrow(x)!=r$row_count || anyDuplicated(names(x)) || ncol(x)!=length(fields) ||
      !all(keys %in% names(x))) bad()
  for (i in seq_along(fields)) {
    f <- fields[[i]]
    if (!is.list(f) || !identical(f[["name"]],names(x)[i]) || !valid_id(f$name) ||
        !count(f[["ordinal"]]) || f$ordinal!=i || !scalar(f[["logical_type"]]) ||
        !scalar(f[["definition_en"]]) || !is.logical(f[["nullable"]]) ||
        length(f$nullable)!=1L || is.na(f$nullable)) bad()
    z <- x[[i]]
    v <- z[!is.na(z)]
    if (anyNA(z) && (!f$nullable || f$name %in% keys)) bad()
    x[[i]] <- switch(f$logical_type,
      string=z,
      boolean={
        if (!all(v %in% c("true","false"))) bad()
        z=="true"
      },
      integer={
        if (!all(grepl("^-?[0-9]+$",v))) bad()
        a <- suppressWarnings(as.integer(z))
        if (any(is.na(a)!=is.na(z))) bad()
        a
      },
      number={
        if (!all(grepl("^-?[0-9]+(\\.[0-9]+)?([eE][+-]?[0-9]+)?$",v)) ||
            any(!is.finite(as.numeric(v)))) bad()
        as.numeric(z)
      },
      date={
        if (!all(grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2}$",v))) bad()
        a <- as.Date(z,format="%Y-%m-%d")
        if (any(is.na(a)!=is.na(z)) || !identical(as.character(a),z)) bad()
        a
      },bad())
  }
  if (anyDuplicated(x[keys]) ||
      !identical(do.call(order,c(unname(as.list(x[keys])),list(method="radix"))),seq_len(nrow(x)))) bad()
  attr(x,"primary_key") <- keys
  x
}

check_companions <- function(t,m) {
  bad <- function() fail("schema","Restore the primary table and matching metadata.",m)
  if (!all(c("observations","codebook","sources","lineage","coverage") %in% names(t))) bad()
  cb <- t$codebook
  if (!is.integer(cb$ordinal) || !identical(sort(cb$ordinal),seq_along(t$observations)) ||
      !identical(cb$field_name[order(cb$ordinal)],names(t$observations)) ||
      !setequal(t$sources$edition_id,unlist(m$edition_ids))) bad()
  if ("lookup" %in% names(t)) {
    keys <- attr(t$observations,"primary_key")
    if (!all(keys %in% names(t$lookup)) || !identical(t$lookup[keys],t$observations[keys]) ||
        anyDuplicated(t$lookup$obs_id) || !setequal(t$lookup$obs_id,t$lineage$obs_id)) bad()
  }
}

