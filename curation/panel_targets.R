library(targets)
source("curation/regional_audit.R")
source("curation/transition.R")
private_root <- "../svod-private"
panel_root <- file.path(private_root,"panel")
file_set <- function(dir) list.files(dir,recursive=TRUE,full.names=TRUE)
list(
 tar_target(inputs,c("curation/renv.lock","curation/panel_targets.R","curation/regional_audit.R",
   "curation/transition.R",file_set(file.path(panel_root,"inputs"))),format="file"),
 tar_target(regional_files,file_set(file.path(panel_root,"run_a")),format="file"),
 tar_target(context_files,c(file_set(file.path(panel_root,"history_a")),file_set(file.path(panel_root,"comp_a")),
   file_set(file.path(private_root,"verified_a","wdi_life_expectancy")),file_set(file.path(private_root,"expansion/first/wdi_demography")),
   file.path(private_root,"expansion/first/catalog.csv"),file.path(private_root,"sensitivity.csv")),format="file"),
 tar_target(region_check,{
   stopifnot(length(regional_files)>300, length(inputs)>20)
   res <- audit_regional(file.path(panel_root,"run_a"),file.path(panel_root,"inputs","regions.rar"))
   emit(res,"regional_check.csv")
 },format="file"),
 tar_target(context_check,{
   stopifnot(length(context_files)>220,length(inputs)>20)
   check_context()
 },format="file"),
 tar_target(transition_analysis,{
   stopifnot(file.exists(context_check))
   transition()
 },format="file")
)
