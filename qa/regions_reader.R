args <- commandArgs(TRUE)
folder <- "../svod-private/regions_next/run_a"
for (i in seq(as.integer(args[1]),40L,by=as.integer(args[2]))) {
 key <- sprintf("ru26_%02d",i)
 path <- file.path(folder,key)
 stopifnot(file.exists(file.path(path,"checksums.sha256")))
 pin <- local({
   f <- file(file.path(path,"checksums.sha256"),"rb")
   on.exit(close(f))
   paste0(openssl::sha256(f),collapse="")
 })
 h <- svod::svod_open(path,pin)
 d <- svod::svod_get(h)
 s <- svod::svod_get(h,"series")
 e <- svod::svod_get(h,"editions")
 stopifnot(!anyDuplicated(d$obs_id),!anyDuplicated(s$series),!anyDuplicated(e$edition),
   setequal(d$edition,e$edition),setequal(d$series,s$series),all(d$unit==d$series),
   identical(d$indicator,s$indicator[match(d$series,s$series)]),
   identical(is.na(d$value),d$raw_value %in% c("-99999999.0","-77777777.0")),
   identical(is.na(d$value),!is.na(d$source_flag)),all(d$status==ifelse(is.na(d$value),"missing","reported")),
   identical(svod::svod_get(h,"lineage")$obs_id,d$obs_id))
 if(any(!is.na(d$note_id)))stopifnot(all(na.omit(d$note_id) %in% svod::svod_get(h,"notes")$note_id))
 cat(key,pin,nrow(d),sum(is.na(d$value)),"passed\n")
}
