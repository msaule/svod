source("../svod-private/WORKSPACE.R",chdir=TRUE)
w <- svod_workspace
fails <- function(expr) inherits(try(force(expr),silent=TRUE),"try-error")
stopifnot(nrow(w$search())==143L,nrow(w$search(library="municipal"))==8L,
 identical(w$search("Y477070038")$dataset_id,"ru26_19"),
 fails(w$open("../other")),fails(w$get("bis_policy",2024.2)),
 fails(w$get("bis_policy",filters=list(unknown="RU"))),
 fails(w$get("ussr_population",1989)))
a <- w$get("bis_policy",2022:2025,list(area="RU"))
stopifnot(nrow(a)==48L,all(a$year %in% 2022:2025),all(a$area=="RU"))
b <- w$get("mun_population",2024)
stopifnot(sum(!is.na(b$value))==2140L,nrow(w$sources("mun_population"))==1L)
c <- w$get("ru26_19",2019:2021,list(indicator="Y477070038"))
stopifnot(nrow(c)>0,all(c$indicator=="Y477070038"))
print(w$cite("mun_population"))
print(table(w$search()$library))
cat("Filters and invalid input checks passed\n")

