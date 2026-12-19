# Analysis 4: The Scar of WWII in Soviet Gender Ratios (1940-1987)
# Run with svod >= 0.3.0 installed:
#   remotes::install_github("msaule/svod", subdir = "pkg/svod")
library(svod)

# 1. Fetch official Soviet population by sex across 1940, 1959, 1970, 1979, 1987
sex_raw <- svod_get("su_sex_1987", quiet = TRUE)
m_df <- subset(sex_raw, measure == "Male population")[, c("year", "territory", "level", "value")]
f_df <- subset(sex_raw, measure == "Female population")[, c("year", "territory", "level", "value")]
sex_wide <- merge(m_df, f_df, by = c("year", "territory", "level"), suffixes = c("_male", "_female"))
sex_wide$total_k <- sex_wide$value_male + sex_wide$value_female
sex_wide$female_pct <- round(100 * sex_wide$value_female / sex_wide$total_k, 2)
sex_wide$men_per_100_women <- round(100 * sex_wide$value_male / sex_wide$value_female, 1)
sex_wide$male_deficit_k <- round(sex_wide$value_female - sex_wide$value_male, 0)
sex_wide$name_en <- svod_match_regions(sex_wide$territory, to = "name_en")
sex_wide$name_en[is.na(sex_wide$name_en)] <- sex_wide$territory[is.na(sex_wide$name_en)]

# USSR-wide trajectory (1940 -> 1959 -> 1970 -> 1979 -> 1987)
ussr_sex <- subset(sex_wide, level == "union")
ussr_sex <- ussr_sex[order(ussr_sex$year), ]
print(ussr_sex[, c("year", "value_male", "value_female", "male_deficit_k", "men_per_100_women", "female_pct")])

# Republic-by-republic 1959 post-WWII scar vs 1987 recovery
rep_59 <- subset(sex_wide, level == "republic" & year == 1959L)[, c("name_en", "territory", "men_per_100_women", "male_deficit_k", "female_pct")]
rep_87 <- subset(sex_wide, level == "republic" & year == 1987L)[, c("name_en", "men_per_100_women", "male_deficit_k", "female_pct")]
rep_scar <- merge(rep_59, rep_87, by = "name_en", suffixes = c("_1959", "_1987"))
rep_scar <- rep_scar[order(rep_scar$men_per_100_women_1959), ]
print(rep_scar[, c("name_en", "men_per_100_women_1959", "men_per_100_women_1987", "male_deficit_k_1959", "female_pct_1959")])
