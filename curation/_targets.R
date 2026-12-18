library(targets)
source("curation/validate.R",encoding="UTF-8")
source("curation/build.R")
list(
 tar_target(inputs,c("curation/build.R","curation/validate.R","curation/_targets.R","curation/renv.lock",
                     "schemas/manifest.json","curation/run.R","schemas/population.csv","fixtures/example_population.csv"),format="file"),
 tar_target(candidate,build_candidate(Sys.getenv("SVOD_OUT"),inputs),format="file")
)
