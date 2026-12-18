fixture <- system.file("extdata","example",package="svod",mustWork=TRUE)
test_that("A01 selection, language and growth", {
  x <- svod_example()
  a <- x$population_thousands[c(1,3,5)]
  b <- x$population_thousands[c(2,4,6)]
  expect_equal(100*(b/a-1),c(10,5,17.5))
  x$name_ru[1] <- "changed"
  expect_equal(svod_example()$name_ru[1],"\u0418\u0442\u043e\u0433\u043e")
  d <- svod_open(fixture)
  expect_equal(names(svod_get(d,columns=c("basis","entity_id","level"))),
               c("entity_id","reference_date","basis","level"))
  expect_equal(nrow(svod_catalog("examples","PoPuLaTiOn")),1)
  expect_equal(nrow(svod_catalog(query="\u042e\u0433")),1)
  expect_equal(nrow(svod_catalog(query=".*")),0)
  expect_s3_class(svod_catalog("zzz")$catalog_date,"Date")
  expect_error(svod_get(d,columns="unknown"),class="svod_argument_error")
  expect_error(svod_get(d,columns=c("basis","basis")),class="svod_argument_error")
  expect_error(svod_open(NA_character_),class="svod_argument_error")
})

test_that("A04 strict CSV", {
  spec <- list(fields=lapply(1:3,function(i) list(name=c("id","label","day")[i],
    ordinal=i,logical_type=c("string","string","date")[i],nullable=FALSE,
    definition_en="Example")),primary_key=list("id"))
  r <- list(row_count=1L,primary_key=list("id"),resource_id="test")
  csv <- 'id,label,day\n001,"NA, ""quoted""",2020-02-29\n'
  read <- function(s) parse_table(charToRaw(enc2utf8(s)),spec,r,NULL)
  expect_identical(read(csv)$id,"001")
  expect_identical(read(csv)$label,'NA, "quoted"')
  expect_identical(read('id,label,day\n001,NA,2020-02-29\n')$label,"NA")
  expect_error(read(sub("2020","2021",csv)),class="svod_schema_error")
  expect_error(read(sub("001","\ufffd",csv)),class="svod_schema_error")
  expect_error(read(sub("label","id",csv)),class="svod_schema_error")
  expect_error(decode(charToRaw('{"k":1,"k":2}')),class="svod_manifest_error")
})

test_that("A05 pins, corruption, inventory and unsupported formats", {
  work <- tempfile("data space ")
  dir.create(work)
  on.exit(unlink(work,recursive=TRUE))
  expect_true(file.copy(fixture,work,recursive=TRUE))
  dir <- file.path(work,"example")
  d <- svod_open(dir)
  expect_identical(svod_open(dir,d$checksum)$verification,"pinned")
  expect_identical(d$verification,"integrity_only")
  m <- d$manifest
  m$schema_version <- "2.0.0"
  expect_error(validate_manifest(m),class="svod_schema_error")
  m <- d$manifest
  m$partitions <- list("p1")
  expect_error(validate_manifest(m),class="svod_capacity_error")
  m <- d$manifest
  m$resources[[1]]$path <- "../secret.csv"
  expect_error(validate_manifest(m),class="svod_manifest_error")
  file.create(file.path(dir,"extra.csv"))
  expect_error(svod_open(dir),class="svod_manifest_error")
  unlink(file.path(dir,"extra.csv"))
  path <- file.path(dir,"data","observations.csv")
  bytes <- readBin(path,"raw",file.size(path))
  writeBin(charToRaw(sub("100","200",rawToChar(bytes),fixed=TRUE)),path)
  expect_error(svod_get(d),class="svod_integrity_error")
  path2 <- file.path(dir,"manifest.json")
  original <- readBin(path2,"raw",file.size(path2))
  changed <- charToRaw(sub(sha(bytes),sha(readBin(path,"raw",file.size(path))),rawToChar(original),fixed=TRUE))
  writeBin(changed,path2)
  checks <- file.path(dir,"checksums.sha256")
  txt <- rawToChar(readBin(checks,"raw",file.size(checks)))
  txt <- sub(sha(original),sha(changed),txt,fixed=TRUE)
  txt <- sub(sha(bytes),sha(readBin(path,"raw",file.size(path))),txt,fixed=TRUE)
  writeBin(charToRaw(txt),checks)
  expect_error(svod_open(dir,d$checksum),class="svod_integrity_error")
  expect_error(svod_cite(d),class="svod_integrity_error")
  unlink(path)
  expect_error(svod_open(dir),class="svod_manifest_error")
})
