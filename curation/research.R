# Build private releases only from explicitly frozen captures.
source("curation/validate.R", encoding="UTF-8")
source("curation/build.R")
research <- function(key, destination) {
  stopifnot(key %in% c("S01","S29"))
  soviet <- key=="S01"
  pin <- if (soviet) "6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e" else
    "cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791"
  dir <- file.path("../svod-private/captures",paste0(key,"-",pin))
  raw_path <- file.path(dir,if(soviet) "capture.pdf" else "capture.json")
  receipt <- file.path(dir,"record.json")
  meta <- jsonlite::read_json(receipt)
  stopifnot(sha(raw_path)==pin,meta$sha256==pin,meta$source==key)
  inputs <- c(capture=raw_path,record=receipt,builder="curation/build.R",validation="curation/validate.R",
              recipe="curation/research.R",lock="curation/renv.lock",manifest="schemas/manifest.json")
  if (soviet) {
    id <- "ussr_population"
    edition <- "S01-1990"
    pk <- c("entity_id","reference_date")
    inputs <- c(inputs,schema="schemas/population.csv",transcription="../soviet_population.csv",
      comparison="../svod-private/page36.csv",audit="curation/audit.R")
    # The audit reads only the earlier transcription and separately retained extraction.
    source("curation/audit.R",local=TRUE,encoding="UTF-8")
    code <- read_text(inputs["schema"])
    code$label_original[7] <- "Численность населения по союзным республикам (тыс. человек)"
    code$notes[6] <- "1979 and 1989 census persons present. 1990 start of year. Definitions on page 35."
    scope <- "USSR and fifteen union republics on the reported geography"
    title <- "Population of the Soviet republics"
    original <- "СССР в цифрах в 1989 году"
    publisher <- "Финансы и статистика"
    pubyear <- "1990"
    credit <- paste0(original,". Москва, ",publisher,", 1990, pp. 35-36. Istmat, ",meta$url)
    terms <- c("Hold. No project distribution license. Confirm authority over this edition, the scan and derived table.",
               "Istmat displays a default CC BY-SA 4.0 notice with exceptions at https://istmat.org/node/19967",
               "https://creativecommons.org/licenses/by-sa/4.0/")
    method <- "Published counts transcribed in thousands. Editorial English names and source-specific IDs. No interpolation."
    period <- "Censuses on 17 January 1979 and 12 January 1989, then 1 January 1990"
    instructions <- c("Select census rows only and separate SU00 from its children. Join dates on entity_id.",
      "Subtract 1979 from 1989 for absolute growth in thousands. Divide this change by 1979 and multiply by 100 for percent.",
      "Do not add SU00 to its children. Printed counts are rounded. Published present population differs from permanent residents.",
      "Use lookup.csv to resolve a record to the printed row and column. PDF page 2 is printed page 36.",
      "Independent second transcription still required. The baseline comparison shares its original extraction.")
    locator <- paste("Printed page 36, PDF page 2, notes page 35",lookup$cell_id)
    total <- 48L
    collection <- "soviet"
    grain <- "source territory and reference date"
  } else {
    id <- "wdi_life_expectancy"
    edition <- "WDI-2026-11-11"
    pk <- c("iso3","year")
    inputs <- c(inputs,schema="schemas/life.csv",lesson="../life_expectancy.csv")
    code <- read_text(inputs["schema"])
    raw <- jsonlite::read_json(raw_path,simplifyVector=TRUE)
    obs <- raw[[2]]
    x <- read_text(inputs["lesson"])
    stopifnot(raw[[1]]$lastupdated=="2026-11-11",raw[[1]]$pages==1,
              nrow(obs)==240L,all(obs$indicator$id=="SP.DYN.LE00.IN"),
              all(table(x$iso3,x$year)==1),identical(sort(unique(x$year)),as.character(1990:2019)),
              setequal(x$iso3,c("RUS","UKR","POL","EST","LVA","LTU","BLR","MDA")))
    ids <- paste(x$iso3,x$year,sep="-")
    j <- match(ids,paste(obs$countryiso3code,obs$date,sep="-"))
    stopifnot(!anyNA(j),!anyDuplicated(j),all(obs$country$value[j]==x$country),
              all(abs(obs$value[j]-as.numeric(x$life_expectancy))<1e-12))
    lookup <- data.frame(x[pk],obs_id=paste0(edition,"-",ids),cell_id=paste0("SP.DYN.LE00.IN/",ids))
    scope <- "Belarus, Estonia, Latvia, Lithuania, Moldova, Poland, Russia and Ukraine"
    title <- "Life expectancy at birth in eight countries"
    original <- "Life expectancy at birth, total (years)"
    publisher <- "World Bank"
    pubyear <- NA_character_
    credit <- paste("World Bank, World Development Indicators, SP.DYN.LE00.IN, revision 2026-11-11.",
       "UN World Population Prospects, national statistical offices and Eurostat Demographic Statistics.",
       "https://data.worldbank.org/indicator/SP.DYN.LE00.IN")
    terms <- c("The indicator page identifies CC BY 4.0. Project distribution remains on hold for scope and credit review.",
               "https://creativecommons.org/licenses/by/4.0/","https://data.worldbank.org/summary-terms-of-use",
               "Preserve attribution to the Bank and providers, indicate changes and pass acknowledgment obligations on.")
    method <- "Selected country years and renamed fields. Source decimal tokens preserved in CSV. No gap filling."
    period <- "1990 through 2019"
    instructions <- c("Use iso3 and year as the key. Series include retrospective estimates. Do not treat them as USSR observations.",
      "Find the first minimum between the baseline and 1999 inclusive. Seek the first later year at or above baseline.",
      "Compare 1990 and 1991 baselines and one versus three consecutive qualifying years. Count from the start of a full run.",
      "If no full run fits through 2019, label the result censored. A return need not imply a prior decline.",
      "The complete eight-country cohort is descriptive. No causal interpretation is supported.")
    locator <- paste0("API page 1, item ",j," (one-based), ",lookup$cell_id)
    total <- 240L
    collection <- "comparison"
    grain <- "country and calendar year"
  }
  stopifnot(nrow(x)==total)
  lineage <- data.frame(obs_id=lookup$obs_id,input_id=lookup$cell_id,input_kind="cell",
    edition_id=edition,source_locator=locator,operation_id=if(soviet) "transcribe" else "select",role="value")
  sources <- data.frame(edition_id=edition,source_id=key,title_original=original,title_en=title,
    publisher=publisher,publication_year=pubyear,locator=meta$url,citation=credit,rights_summary=terms[1],
    accessed_date=substr(meta$retrieved_utc,1,10))
  coverage <- data.frame(unit_id=x[[pk[1]]],period_id=x[[pk[2]]],status="complete",reason=NA_character_)
  details <- list(metadata=list(title_en=title,summary_en=method,collection=collection,grain=grain,
    scope=scope,coverage=list(period_label=period,geography_label=scope,exclusions=list()),
    methodology=method,citation_text=paste(title,"Svod internal candidate 0.1.1.",edition),
    upstream_citations=list(credit),rights_summary=terms[1],change_summary="Reproducible private build with normalized source digests"),
    description=c(paste("#",title),"","Private review only. No public release.",scope,period,method,instructions,
      "Read the UTF-8 data with metadata/schema.json. Confirm the checksum pin before analysis.",
      paste("Source retrieved",meta$retrieved_utc),credit),
    credit=c(credit,method,meta$url),terms=terms,
    bib=c(paste0("@misc{",id,","),paste0("  title = {",title,"},"),
      "  note = {Svod private candidate 0.1.1}","}",paste0("@misc{",key,","),
      paste0("  title = {",original,"},"),paste0("  note = {",credit,"}"),"}"),
    checks=list(list(check_id="source_match",layer="curation",expected=total,observed=nrow(x),
      outcome="pass",evidence_locator="metadata/lineage.csv"),
      list(check_id="independent_review",layer="review",expected="approved",observed="pending",
        outcome="review",evidence_locator="LICENSE.txt")))
  assemble(file.path(destination,id),inputs,id,edition,x,code,lookup,lineage,sources,coverage,pk,details)
}
args <- commandArgs(TRUE)
stopifnot(length(args)==1L,grepl("^[a-z0-9_-]+$",args))
destination <- file.path("../svod-private",args)
stopifnot(!file.exists(destination),dir.create(destination))
for (k in c("S01","S29")) {
  paths <- research(k,destination)
  cat(k,length(paths),"files",sha(paths[length(paths)]),"\n")
}
