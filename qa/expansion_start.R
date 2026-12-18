# Run this file from its own directory after installing svod 0.1.2.
# In RStudio, opening this file and using Source with chdir=TRUE works too.
stopifnot(requireNamespace("svod", quietly = TRUE),
          utils::packageVersion("svod") >= "0.1.2")
svod_root <- normalizePath("first", mustWork = TRUE)
local({
  con <- file(file.path(svod_root, "catalog.csv"), "rb")
  on.exit(close(con))
  pin <- paste0(openssl::sha256(con), collapse = "")
  stopifnot(pin == "cac543cf8ff532cf3a49cf403a4d7671a4071fee860d14c8a6f0b300b93ea9fa")
})
catalog <- read.csv(file.path(svod_root, "catalog.csv"), fileEncoding = "UTF-8")
open_local <- function(id) {
  stopifnot(length(id) == 1L, is.character(id), id %in% catalog$dataset_id)
  svod::svod_open(file.path(svod_root, id), catalog$sha256[match(id, catalog$dataset_id)])
}
get_local <- function(id) svod::svod_get(open_local(id))

# Check the harvest against each published union total. Never add the union twice.
grain <- get_local("ussr_republic_grain")
republics <- subset(grain, level == "republic")
harvest <- aggregate(value ~ year, republics, sum)
stopifnot(identical(harvest$value, subset(grain, level == "union")$value))
print(harvest)
# The 1985-based production index and grain harvest share the same printed row order.
# Verify labels before using this same-edition join.
industrial <- get_local("ussr_republic_output")
matched <- merge(republics, subset(industrial, level == "republic"),
                 by = c("label_ru", "label_en", "year", "row_id"),
                 suffixes = c("_grain", "_industry"))
stopifnot(nrow(matched) == 60L)

# Inspect the scope and upstream definitions before comparing modern series.
demo <- open_local("wdi_demography")
life <- subset(svod::svod_get(demo), indicator == "SP.DYN.LE00.IN")
print(tail(subset(life, iso3 == "RUS", c(year, value, status))))
print(svod::svod_sources(demo)[, c("edition_id", "title_original")])
print(svod::svod_cite(open_local("ussr_republic_grain")))
# Russia as reporter, China as partner. Code 0 is the world total.
flows <- get_local("rus_trade_partners")
china <- subset(flows, group_id == "156", c(year, measure, value, unit))
print(tail(china))
stopifnot(nrow(catalog) == 38L, sum(catalog$reported) == 58137L,
          nrow(life) == 756L, nrow(china) > 0L)

