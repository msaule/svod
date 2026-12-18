## Monetary policy, exchange rates, prices and credit

Source: Bank for International Settlements (BIS), [data portal](https://data.bis.org/). These eight local tables derive from six BIS bulk files. See bis-coverage.csv for all 277 series keys, exact first and last reported periods, observation counts and gaps. The 48 original source leads are tracked separately. This addition covers 28 economies across all tables combined. Individual series have different geographic coverage. Review the series dictionary before interpreting discontinuities.

| Table | Selection | Last Russian observation |
|---|---|---|
| bis_policy_daily | Russian policy rate | 10 December 2026 |
| bis_policy | Monthly policy rates at period end | November 2026 |
| bis_dollar_daily | Russian rubles per USD | 10 December 2026 |
| bis_dollar | Period average and end exchange rates | November 2026 |
| bis_prices | Consumer price indices and annual changes | September 2026 |
| bis_effective_fx | Nominal and real effective exchange rates | October 2026 |
| bis_credit | Sector credit by valuation, lender, borrower, adjustment and unit | 2026 Q2 |
| bis_property | Real and nominal residential prices and annual changes | 2026 Q2 |

Use area RU for Russia. The policy series changes from the refinancing rate to the key rate on 13 September 2013. Separate daily, monthly and quarterly observations. Never aggregate across frequencies. Currency changes, historical unit conversions and basket composition affect interpretation. Consult original BIS country notes. The credit aggregates overlap. Retain the exact series key and unit.

The added tables contain 84,184 numeric observations and 7,820 missing cells, including gaps in calendar-day series. Each series is restricted to available periods from 1990 onward between its first and last numeric observations. A blank or NaN source field is missing. No forward fill, extrapolation or classification of missing dates as holidays. A series ending early is not extended into later periods. The supplementary coverage totals include 23,252 Russian numeric observations, 3,389 from 2022 onward. These are reported cells and can overlap between frequencies.

The BIS is credited as the source. Svod selected and reshaped observations, converted missing tokens and added metadata. No endorsement or affiliation is implied. Any translations are unofficial. See the [BIS conditions](https://data.bis.org/help/legal). No public distribution decision is recorded.
