# Analysis 6: Who Actually Traded With Moscow? USSR (1989) vs. Russia (1996-2021)
# Run with svod >= 0.3.0 installed:
#   remotes::install_github("msaule/svod", subdir = "pkg/svod")
library(svod)

# 1. Final Soviet trade map (1989 Goskomstat bilateral turnover, million rubles)
ussr_tr <- svod_get("ussr_trade_partners", years = 1989, quiet = TRUE)
ussr_world <- subset(ussr_tr, level == "world" & measure == "turnover")$value[1L]
u_turn <- subset(ussr_tr, level == "partner" & measure == "turnover")
u_exp  <- subset(ussr_tr, level == "partner" & measure == "exports")[, c("category", "value")]
u_imp  <- subset(ussr_tr, level == "partner" & measure == "imports")[, c("category", "value")]
u_89 <- merge(u_turn[, c("category", "value")], u_exp, by = "category", suffixes = c("_turnover", "_exports"))
u_89 <- merge(u_89, u_imp, by = "category")
names(u_89)[names(u_89) == "value"] <- "value_imports"
u_89$share_pct <- round(100 * u_89$value_turnover / ussr_world, 2)
u_89 <- u_89[order(-u_89$value_turnover), ]
top_ussr_89 <- head(u_89, 10)
print(top_ussr_89)

# 2. Post-Soviet Russian trade realignment (1996-2021, current USD)
rus_tr <- svod_get("rus_trade_partners", quiet = TRUE)
rus_p <- subset(rus_tr, level == "partner" & !is.na(value))
rus_w <- subset(rus_tr, level == "world" & !is.na(value))
world_yr <- aggregate(value ~ year, data = rus_w, FUN = sum)
names(world_yr)[2L] <- "world_turnover_usd"

# Annual total trade (exports + imports) by partner
part_yr <- aggregate(value ~ year + category, data = rus_p, FUN = sum)
part_yr <- merge(part_yr, world_yr, by = "year")
part_yr$share_pct <- round(100 * part_yr$value / part_yr$world_turnover_usd, 2)
part_yr$turnover_bn_usd <- round(part_yr$value / 1e9, 2)

# Track major partners' share of Russian total trade from 1996 to 2021
major_partners <- c("China", "Germany", "Netherlands", "USA", "Ukraine", "Belarus", "T\u00fcrkiye")
pivot_ts <- subset(part_yr, category %in% major_partners)
pivot_ts <- pivot_ts[order(pivot_ts$category, pivot_ts$year), ]

# Top 10 Russian trade partners in 2021
top_rus_21 <- head(subset(part_yr, year == 2021L)[order(-subset(part_yr, year == 2021L)$value), ], 10)
print(top_rus_21[, c("category", "turnover_bn_usd", "share_pct")])
