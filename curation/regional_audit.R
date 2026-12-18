# Check the complete source using a second parser and the installed client.
read_utf8 <- function(f, sep=",") {
  read.table(f, header=TRUE, sep=sep, quote='"', comment.char="", fill=FALSE,
             colClasses="character", na.strings=NULL, check.names=FALSE,
             fileEncoding="UTF-8-BOM", stringsAsFactors=FALSE)
}
check_section <- function(i, folder, archive, pins) {
  key <- sprintf("rus_regions_%02d", i)
  tarfile <- if (i==9) "section_9.csv" else sprintf("section_%02d.csv",i)
  f <- tempfile(fileext=".csv")
  on.exit(unlink(f))
  stopifnot(system2("tar",c("-xOf",shQuote(archive),tarfile),stdout=f)==0L)
  original <- read_utf8(f,";")
  h <- svod::svod_open(file.path(folder,key),pins$sha256[pins$dataset_id==key])
  x <- svod::svod_get(h)
  series <- svod::svod_get(h,"series")
  l <- svod::svod_get(h,"lineage")
  pos <- as.integer(sub(".*/record([0-9]+)/indicator_value$","\\1",l$source_locator))
  stopifnot(identical(x$obs_id,l$obs_id),identical(sort(pos),seq_len(nrow(original))))
  z <- original[pos,]
  s <- series[match(x$series,series$series),]
  canon <- function(txt) {txt[is.na(txt)] <- "";gsub("[\r\n]+"," ",txt)}
  stopifnot(identical(x$raw_value,z$indicator_value),identical(x$indicator,z$indicator_code),
            identical(x$territory,z$object_name),identical(x$level,z$object_level),
            identical(canon(x$oktmo),z$object_oktmo),identical(canon(x$okato),z$object_okato),
            identical(x$year,as.integer(z$year)),identical(s$indicator,x$indicator),
            identical(canon(s$measure_ru),canon(z$indicator_name)),
            identical(canon(s$unit_ru),canon(z$indicator_unit)),
            identical(s$section_ru,z$section))
  if (any(!is.na(x$note_id))) {
    nd <- svod::svod_get(h,"notes")
    stopifnot(identical(canon(nd$note[match(x$note_id,nd$note_id)]),canon(z$comment)))
  } else stopifnot(all(z$comment==""))
  expected <- as.numeric(z$indicator_value)
  flagged <- expected %in% c(-99999999,-88888888)
  expected[flagged] <- NA_real_
  stopifnot(identical(x$value,expected), identical(is.na(x$value),flagged),
            all(x$status==ifelse(flagged,"missing","reported")),
            !anyDuplicated(x[c("series","territory","year")]))
  result <- data.frame(dataset_id=key,rows=nrow(x),observed=sum(!flagged),excluded=sum(flagged),
                       zeros=sum(x$value==0,na.rm=TRUE),variants=nrow(series))
  print(result)
  result
}
audit_regional <- function(folder,archive) {
  pins <- read_utf8(file.path(folder,"regions.csv"))
  ans <- do.call(rbind,lapply(seq_len(21L),check_section,folder=folder,archive=archive,pins=pins))
  stopifnot(sum(ans$observed)==861265L,sum(ans$excluded)==187541L,sum(ans$variants)==497L)
  ans
}
