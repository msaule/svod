# Private workspace helper, loaded with source("WORKSPACE.R", chdir=TRUE).
# The svod package API remains unchanged.
stopifnot(requireNamespace("svod",quietly=TRUE),packageVersion("svod")>="0.1.2")
svod_workspace <- local({
  folders <- c(core="extended",regional="regions_next/library",municipal="municipal/library",yearbooks="yearbooks/library")
  pins <- c(core="b87dd8633e802404268f6e1e27fee113fd1791ca138dd7c32254751f3770f141",
            regional="821e176f1858de5a3f4745aa34c6c498b898282eb721155efa92a2bd6bfc13c6",
            municipal="fe617a6a96ffdbff6862f967f80fa43d327da3e442d6e0a00c5711ad67aca1d3",
            yearbooks="d694592dab251fd775690417cb12b556b20451776bcafabc9811953a3cafd751")
  folders <- setNames(normalizePath(folders,mustWork=TRUE),names(folders))
  checked <- function(path,pin) {
    con <- file(path,"rb")
    on.exit(close(con))
    stopifnot(paste0(openssl::sha256(con),collapse="")==pin)
    read.csv(path,fileEncoding="UTF-8",stringsAsFactors=FALSE)
  }
  idx <- do.call(rbind,lapply(names(folders),function(k){
    x <- checked(file.path(folders[k],"data","catalog.csv"),pins[k])
    x$library <- k
    if (!"version" %in% names(x)) x$version <- "0.1.0"
    x[c("library","dataset_id","version","domain","collection","title","period","rows","reported","missing","sha256")]
  }))
  rownames(idx) <- NULL
  stopifnot(nrow(idx)==143L,!anyDuplicated(idx$dataset_id))
  extra <- checked(file.path(folders["regional"],"data","measures.csv"),
    "b822a236b4b20137fd6c311590e4a5f10d0699976b0c193563def0ec02d3a3a7")
  terms <- apply(idx,1,paste,collapse=" ")
  for(k in unique(extra$dataset_id)) {
    i <- match(k,idx$dataset_id)
    terms[i] <- paste(terms[i],paste(unlist(extra[extra$dataset_id==k,]),collapse=" "))
  }
  select <- function(query="",library=NULL) {
    stopifnot(is.character(query),length(query)==1L,!is.na(query))
    keep <- rep(TRUE,nrow(idx))
    if(!is.null(library)) {
      stopifnot(all(library %in% names(folders)))
      keep <- idx$library %in% library
    }
    for(word in strsplit(tolower(trimws(query)),"[[:space:]]+")[[1]])
      keep <- keep & grepl(word,tolower(terms),fixed=TRUE)
    idx[keep,,drop=FALSE]
  }
  open_one <- function(id) {
    stopifnot(is.character(id),length(id)==1L,id %in% idx$dataset_id)
    r <- idx[idx$dataset_id==id,]
    svod::svod_open(file.path(folders[r$library],"data",id),r$sha256)
  }
  extract <- function(id,years=NULL,filters=list()) {
    d <- svod::svod_get(open_one(id))
    if(!is.null(years)) {
      stopifnot(is.numeric(years),all(is.finite(years)),all(years==floor(years)))
      if(!"year" %in% names(d)) stop("Use filters on the table's original period or date field.")
      d <- d[d$year %in% years,,drop=FALSE]
    }
    if(length(filters)) {
      stopifnot(is.list(filters),!is.null(names(filters)),!anyDuplicated(names(filters)),all(names(filters) %in% names(d)))
      for(k in names(filters))d <- d[d[[k]] %in% filters[[k]],,drop=FALSE]
    }
    d
  }
  list(search=select,open=open_one,get=extract,measures=extra,
       cite=function(id)svod::svod_cite(open_one(id)),
       sources=function(id)svod::svod_sources(open_one(id)))
})
# Examples
# svod_workspace$search("policy")
# svod_workspace$search("Y477070038")
# svod_workspace$get("bis_policy",2022:2025,list(area="RU"))
# svod_workspace$cite("mun_births")
