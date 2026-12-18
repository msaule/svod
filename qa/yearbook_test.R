source("../svod-private/WORKSPACE.R", chdir=TRUE)
w <- svod_workspace
idx <- w$search(library="yearbooks")
for(i in seq_len(nrow(idx))) {
 h <- w$open(idx$dataset_id[i])
 d <- svod::svod_get(h)
 stopifnot(nrow(d)==idx$rows[i],sum(is.na(d$value))==idx$missing[i],
           identical(d$obs_id,svod::svod_get(h,"lineage")$obs_id),
           identical(is.na(d$value),!is.na(d$source_flag)))
 cat(idx$dataset_id[i],nrow(d),"verified\n")
}
s <- w$get("su_sex_1987")
stopifnot(all(table(s$year,s$territory,s$measure)==1))
p <- subset(w$get("ussr_residence_1987"),measure=="Total" & period!="1913")
sex <- aggregate(value~year+territory,s,sum)
pair <- merge(sex,p,by.x=c("year","territory"),by.y=c("period","territory"))
stopifnot(nrow(pair)==80,all(pair$value.x==pair$value.y))
cat(nrow(pair),"sex totals matched the corresponding residence totals\n")
for (d in list(s,subset(w$get("su_pensions_1991"),unit=="thousand persons"))) {
 a <- aggregate(value~year+measure,subset(d,level=="republic"),sum)
 b <- merge(a,subset(d,level=="union"),by=c("year","measure"))
 stopifnot(nrow(b)==nrow(a),all(b$value.x==b$value.y))
 cat(nrow(b),"union sums matched\n")
}
for (yr in c(1987,1991)) {
 d <- w$get(paste0("su_territories_",yr))
 print(table(d$source_flag,useNA="always"))
}
print(table(w$search()$library))
