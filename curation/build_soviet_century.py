"""Build verified century-long Soviet benchmark panel (1913-1987) from frozen
Istmat HTML transcriptions of 'Narodnoe khozyaistvo SSSR za 70 let' (Moscow, 1987):
- node9253 T01: Population, energy, industry, agriculture, transport (1917-1986 + 1987 plan)
- node9253 T06: Social class composition of USSR population (1913-1987)
- node9304 T01: Average monthly nominal wages by sector (1940-1986)
- node9312 T01: Physicians, hospital institutions, and hospital beds (1940-1986)

Never splices plan targets silently into reported actuals: 1987 plan entries are
explicitly tagged basis='plan' while reported actuals carry basis='reported'.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path
from bs4 import BeautifulSoup

if not __debug__:
    raise RuntimeError("Assertions required")

SRC_DIR = Path("../svod-private/evidence/narhoz70").resolve()

# Curated exact row selections (matching verbatim Russian substrings) with clean English labels & units
NODE9253_T01_MAP = [
    ("Численность населения (на начало года)", "demography", "Total population (start of year)", "million persons"),
    ("в том числе: городское", "demography", "Urban population (start of year)", "million persons"),
    ("сельское", "demography", "Rural population (start of year)", "million persons"),
    ("электроэнергия, млрд. кВт-ч", "industry", "Electricity generation", "billion kWh"),
    ("нефть (включая газовый конденсат), млн. т", "industry", "Crude oil (incl. gas condensate)", "million tonnes"),
    ("газ естественный, млрд. м", "industry", "Natural gas extraction", "billion cubic meters"),
    ("уголь, млн. т.", "industry", "Coal extraction", "million tonnes"),
    ("чугун, млн. т.", "industry", "Pig iron output", "million tonnes"),
    ("сталь, млн. т.", "industry", "Crude steel output", "million tonnes"),
    ("железная руда, млн. т", "industry", "Iron ore extraction", "million tonnes"),
    ("минеральные удобрения", "industry", "Mineral fertilizers (100% nutrient eq.)", "million tonnes"),
    ("бумага, тыс. т.", "industry", "Paper production", "thousand tonnes"),
    ("цемент, млн. т.", "industry", "Cement production", "million tonnes"),
    ("ткани всех видов, млн. м2", "industry", "Fabrics (all types)", "million sq. meters"),
    ("обувь, млн. пар", "consumption", "Footwear production", "million pairs"),
    ("зерно, млн. т.", "agriculture", "Grain harvest", "million tonnes"),
    ("мясо (в убойном весе), млн. т.", "agriculture", "Meat production (slaughter weight)", "million tonnes"),
    ("молоко, млн. т", "agriculture", "Milk production", "million tonnes"),
    ("сахар-песок, млн. т", "agriculture", "Granulated sugar production", "million tonnes"),
    ("улов рыбы", "agriculture", "Fish and seafood catch", "million tonnes"),
    ("Отправлено грузов всеми видами транспорта, млрд. т.", "transport", "Freight shipped (all transport modes)", "billion tonnes"),
    ("Пассажирооборот всех видов транспорта, млрд. пассажиро-километров", "transport", "Passenger turnover (all transport modes)", "billion passenger-km"),
]

NODE9253_T06_MAP = [
    ("рабочие и служащие", "social_structure", "Workers and employees share", "percent of population"),
    ("из них рабочие", "social_structure", "Blue-collar workers share", "percent of population"),
    ("колхозное крестьянство", "social_structure", "Collective farm peasantry share", "percent of population"),
    ("крестьяне-единоличники", "social_structure", "Individual peasants & non-coop artisans share", "percent of population"),
    ("буржуазия, помещики", "social_structure", "Bourgeoisie, landlords, traders & kulaks share", "percent of population"),
]

NODE9304_T01_MAP = [
    ("Все народное хозяйство", "labor", "Average monthly wage, whole economy", "rubles per month"),
    ("все рабочие и служащие (промышленно-производственный персонал)", "labor", "Average monthly wage, industry", "rubles per month"),
    ("Сельское хозяйство", "labor", "Average monthly wage, agriculture", "rubles per month"),
    ("Транспорт", "labor", "Average monthly wage, transport", "rubles per month"),
    ("Связь", "labor", "Average monthly wage, communications", "rubles per month"),
]

NODE9312_T01_MAP = [
    ("Численность врачей всех специальностей", "healthcare", "Physicians (all specialties)", "thousand persons"),
    ("Численность среднего медицинского персонала", "healthcare", "Paramedical staff", "thousand persons"),
    ("Число больничных учреждений", "healthcare", "Hospital institutions", "thousands"),
    ("Число больничных коек", "healthcare", "Hospital beds", "thousands"),
]


def parse_soviet_num(raw: str) -> tuple[str, str]:
    """Return (numeric_string_or_empty, missing_reason_or_empty)."""
    s = re.sub(r"\[\d+\]", "", raw or "").strip()
    if not s:
        return "", "not_applicable"
    if s in ("-", "—", "–"):
        return "", "not_applicable"
    if s in ("…", "..."):
        return "", "unavailable"
    cleaned = s.replace(" ", "").replace("\u00a0", "").replace(",", ".")
    val = float(cleaned)
    return (f"{val:g}" if "." in cleaned else str(int(val))), ""


def extract_table(html_file: Path, table_idx: int, row_map: list[tuple[str, str, str, str]], source_node: str) -> list[dict]:
    soup = BeautifulSoup(html_file.read_text(encoding="utf-8", errors="replace"), "html.parser")
    tbl = soup.select("table")[table_idx]
    trs = tbl.select("tr")
    hdr = [c.get_text(" ", strip=True) for c in trs[0].select("th,td")]
    years_hdr = hdr[1:]

    out = []
    matched_keys = set()
    for tr in trs[1:]:
        cells = [c.get_text(" ", strip=True) for c in tr.select("th,td")]
        if len(cells) < 2:
            continue
        lbl = cells[0]
        for needle, domain, en_label, unit in row_map:
            if needle in matched_keys:
                continue
            # Match exact prefix or exact row label to avoid subgroup collisions (e.g. 'сельское' vs 'сельское хозяйство')
            if (needle == "сельское" and lbl.strip() == "сельское") or (
                needle != "сельское" and needle in lbl
            ):
                matched_keys.add(needle)
                for y_raw, raw_cell in zip(years_hdr, cells[1:]):
                    is_plan = "план" in y_raw.lower()
                    yr_m = re.search(r"\d{4}", y_raw)
                    if not yr_m:
                        continue
                    yr = int(yr_m.group(0))
                    num_s, miss = parse_soviet_num(raw_cell)
                    border_note = (
                        "Pre-1939/1940 borders where noted in source (1913/1917/1924/1928)"
                        if yr <= 1928
                        else "Post-1940 USSR borders (1939-1987)"
                    )
                    out.append(
                        {
                            "edition_id": f"IST_1987_{source_node}",
                            "domain": domain,
                            "measure_en": en_label,
                            "measure_ru": re.sub(r"\s+", " ", lbl).strip(),
                            "unit": unit,
                            "year": yr,
                            "basis": "plan" if is_plan else "reported",
                            "value": num_s,
                            "raw_value": raw_cell,
                            "missing_reason": miss,
                            "border_scope": border_note,
                            "source_locator": f"https://istmat.org/node/{source_node}",
                        }
                    )
                break
    missing_needles = [n for n, _, _, _ in row_map if n not in matched_keys]
    assert not missing_needles, f"Unmatched rows in {html_file.name}: {missing_needles}"
    return out


def main() -> None:
    rows = []
    rows.extend(extract_table(SRC_DIR / "node9253.html", 0, NODE9253_T01_MAP, "9253"))
    rows.extend(extract_table(SRC_DIR / "node9253.html", 5, NODE9253_T06_MAP, "9253"))
    rows.extend(extract_table(SRC_DIR / "node9304.html", 0, NODE9304_T01_MAP, "9304"))
    rows.extend(extract_table(SRC_DIR / "node9312.html", 0, NODE9312_T01_MAP, "9312"))

    out_csv = SRC_DIR / "ussr_century_1913_1987.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    reported = sum(1 for r in rows if r["value"] != "" and r["basis"] == "reported")
    plan = sum(1 for r in rows if r["value"] != "" and r["basis"] == "plan")
    missing = sum(1 for r in rows if r["value"] == "")
    print(f"Wrote {len(rows)} century-long Soviet rows ({reported} reported, {plan} plan, {missing} missing) across {len({r['measure_en'] for r in rows})} measures to {out_csv}")


if __name__ == "__main__":
    main()
