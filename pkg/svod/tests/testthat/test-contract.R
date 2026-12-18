test_that("untrusted metadata cannot silently change meaning", {
  path <- system.file("extdata","example",package="svod")
  r <- verify_release(path,NULL)
  t <- r$tables
  m <- r$manifest
  spec <- jsonlite::read_json(file.path(path,"metadata/schema.json"))
  cb <- t$codebook
  cb$unit[cb$field_name=="population_thousands"] <- "persons"
  expect_error(check_dictionary(cb,spec$fields,m),class="svod_schema_error")
  v <- jsonlite::read_json(file.path(path,"validation.json"))
  v$checks[[1]]$outcome <- "fail"
  expect_error(check_validation(v,m),class="svod_schema_error")
  t$lineage$input_id[1] <- "other"
  expect_error(check_relations(t,m),class="svod_schema_error")
  t <- r$tables
  t$coverage$status[1] <- "excluded"
  expect_error(check_relations(t,m),class="svod_schema_error")
  m$resources[[2]]$bytes <- -1L
  expect_error(validate_manifest(m),class="svod_manifest_error")
})

test_that("read operations leave no connections, settings or files behind", {
  x <- svod_example()
  before <- list(getwd(),options(),showConnections(),list.files(".",all.files=TRUE))
  y <- svod_example()
  expect_identical(x,y)
  expect_identical(before,list(getwd(),options(),showConnections(),list.files(".",all.files=TRUE)))
})
