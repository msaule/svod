sha <- function(path) {
  con <- file(path,"rb")
  on.exit(close(con))
  paste0(openssl::sha256(con),collapse="")
}
build_candidate <- function(root, inputs) {
  demand(!file.exists(root),"use a fresh candidate directory")
  x <- example_panel()
  code <- read_text("schemas/population.csv")
  id <- "example_population"
  edition <- "example-1"
  obs <- paste(x$entity_id,x$reference_date,sep="_")
  lookup <- data.frame(x[1], x[5], obs_id=obs,cell_id=paste0("cell_",obs))
  lineage <- data.frame(obs_id=obs,input_id=lookup$cell_id,input_kind="cell",edition_id=edition,
    source_locator=paste0("fixture row ",seq_len(nrow(x))),operation_id="copy",role="value")
  sources <- data.frame(edition_id=edition,source_id="fixture",title_original="Example population",
    title_en="Example population",publisher=NA_character_,publication_year=NA_character_,
    locator="Guide section 29",citation="Synthetic example population 0.1.1",rights_summary="Local only",
    accessed_date=NA_character_)
  coverage <- data.frame(unit_id=x$entity_id,period_id=x$reference_date,status="complete",reason=NA_character_)
  assemble(root, inputs, id, edition, x, code, lookup, lineage, sources, coverage,
    c("entity_id","reference_date"))
}

assemble <- function(root, inputs, id, edition, x, code, lookup, lineage, sources, coverage,
                     pk, research=NULL) {
  demand(!file.exists(root) && identical(names(x),code$field_name),"invalid destination or schema")
  demand(!anyDuplicated(x[pk]) && !anyNA(x) && identical(lookup[pk],x[pk]),"invalid primary data")
  if (!is.null(research)) {
    safe <- normalizePath("../svod-private",winslash="/",mustWork=TRUE)
    dest <- normalizePath(dirname(root),winslash="/",mustWork=TRUE)
    demand(startsWith(paste0(dest,"/"),paste0(safe,"/")),"research is private only")
  } else demand(id=="example_population" && identical(x,example_panel()),"fixture only")
  dir.create(root,recursive=TRUE)
  dir.create(file.path(root,"metadata"))
  dir.create(file.path(root,"data"))
  resources <- list()
  put <- function(path, lines) {
    txt <- enc2utf8(paste0(paste(lines,collapse="\n"),"\n"))
    writeBin(charToRaw(txt),file.path(root,path))
  }
  json <- function(path,obj) put(path,jsonlite::toJSON(obj,auto_unbox=TRUE,pretty=TRUE,null="null",na="null"))
  register <- function(key,role,path,extra=list()) {
    f <- file.path(root,path)
    media <- switch(tools::file_ext(path),csv="text/csv",json="application/json",
      md="text/markdown",bib="application/x-bibtex","text/plain")
    resources[[key]] <<- c(list(resource_id=key,role=role,path=path,media_type=media,
      bytes=file.size(f),sha256=sha(f)),extra)
  }
  tab <- function(key,role,d,pk) {
    d <- d[do.call(order,c(unname(as.list(d[pk])),list(method="radix"))),,drop=FALSE]
    primary <- key=="observations"
    path <- if(primary) "data/observations.csv" else paste0("metadata/",key,".csv")
    sp <- if(primary) "metadata/schema.json" else paste0("metadata/",key,".schema.json")
    fields <- lapply(seq_along(d),function(i) {
      n <- names(d)[i]
      type <- if(primary) code$logical_type[i] else switch(n,
        ordinal="integer",nullable="boolean",reference_date="date",period_id=if("year" %in% names(x)) "integer" else "date",year="integer",
        publication_year="integer",accessed_date="date","string")
      list(name=n,ordinal=i,logical_type=type,nullable=anyNA(d[[i]])||any(d[[i]]=="",na.rm=TRUE),
        definition_en=if(primary) code$definition_en[i] else gsub("_"," ",n),
        unit=if(primary) code$unit[i] else NULL)
    })
    json(sp,list(fields=fields,primary_key=as.list(pk)))
    register(paste0(key,"_schema"),"schema",sp)
    put(path,capture.output(write.table(d,sep=",",quote=TRUE,row.names=FALSE,na="",qmethod="double")))
    register(key,role,path,list(row_count=nrow(d),primary_key=as.list(pk),schema_path=sp))
  }
  tab("observations","primary",x,pk)
  tab("codebook","codebook",code,"field_name")
  tab("sources","source",sources,"edition_id")
  tab("lineage","lineage",lineage,c("obs_id","input_kind","input_id","operation_id","role"))
  tab("coverage","coverage",coverage,c("unit_id","period_id"))
  tab("lookup","lookup",lookup,pk)
  note <- function(key,role,path,lines) {put(path,lines);register(key,role,path)}
  if (is.null(research)) {
    note("readme","documentation","README.md",c("# Example population","",
      "Invented teaching data only. No real places. No redistribution approved.",
      "Use data/observations.csv with metadata/schema.json. Preserve IDs as text.",
      "Compare 2010 with 2000 within each ID. Subtract first from last and divide by first for fractional change.",
      "North adds 3 thousand (5 percent), South 7 (17.5 percent). T00 includes both. Never sum all rows.",
      "Verify SHA-256 against checksums.sha256. Source is the synthetic fixture described in section 29."))
    note("citation","citation","CITATION.bib",c("@misc{example_population,",
       "  title = {Synthetic example population},","  note = {Local candidate 0.1.1, fictional data}","}"))
    note("license","license","LICENSE.txt","Private engineering fixture only. No public license granted.")
    note("credit","attribution","ATTRIBUTION.md","Original synthetic fixture from guide section 29. No external data.")
    note("changes","documentation","CHANGELOG.md","0.1.1 Refreshed provenance and normalized source line endings. No value changes.")
  } else {
    note("readme","documentation","README.md",research$description)
    note("citation","citation","CITATION.bib",research$bib)
    note("license","license","LICENSE.txt",research$terms)
    note("credit","attribution","ATTRIBUTION.md",research$credit)
    note("changes","documentation","CHANGELOG.md","0.1.1 Private research candidate. No public distribution.")
  }
  note("environment","environment","metadata/environment.txt",c(R.version.string,R.version$platform,
    vapply(c("openssl","jsonlite","targets","renv"),function(p) paste(p,packageVersion(p)),character(1))))
  checks <- list(list(check_id="fixture_cells",layer="curation",expected=6,observed=nrow(x),
    outcome="pass",evidence_locator="data/observations.csv"))
  if (!is.null(research)) checks <- research$checks
  json("validation.json",list(dataset_id=id,version="0.1.1",input_digests=as.list(setNames(
    vapply(inputs,sha,character(1)),if(is.null(names(inputs))) inputs else names(inputs))),checks=checks,review_state="local_only",exclusions=list()))
  register("validation","validation","validation.json")
  manifest <- list(dataset_id=id,version="0.1.1",schema_version="1.0.0",min_reader_version="0.1.0",
    title_en="Example population",summary_en="Fictional teaching fixture",collection="examples",
    grain="entity and reference date",scope="One fictional total and two fictional children",
    publication_utc=NULL,release_status="candidate",persistent_id=NULL,landing_url=NULL,
    edition_ids=list(edition),coverage=list(period_label="2000 and 2010",geography_label="Invented",exclusions=list()),
    methodology="Synthetic census counts in thousands",citation_text=sources$citation,
    upstream_citations=list(),license_id="local-only",rights_summary="Local demonstration only",
    change_summary="Refreshed build metadata for shared release writer",build_commit=NULL,environment_digest=resources$environment$sha256,
    validation_path="validation.json",resources=unname(resources))
  if (!is.null(research)) manifest[names(research$metadata)] <- research$metadata
  json("manifest.json",manifest)
  paths <- sort(c("manifest.json",vapply(resources,function(r) r$path,character(1))),method="radix")
  put("checksums.sha256",paste(vapply(file.path(root,paths),sha,character(1)),paths,sep="  "))
  file.path(root,c(paths,"checksums.sha256"))
}
