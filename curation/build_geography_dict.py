"""Build the authoritative Soviet & Russian Geography Crosswalk dictionary.

Generates ../svod-private/evidence/svod_regions_dict.csv with exact OKTMO/OKATO
(preserving leading zeros), ISO 3166-2 / ISO3, canonical Russian & English names,
Federal District, nested-territory flags, 2005-2008 merger lineage, and Cyrillic/English
aliases covering Rosstat V1, Rosstat V2, S18 Elections, and common researcher shorthand.
"""
from __future__ import annotations

import csv
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

OUT = Path("../svod-private/evidence/svod_regions_dict.csv").resolve()

# (entity_id, entity_type, oktmo, okato, iso_code, name_ru, name_en, federal_district,
#  is_nested_parent, is_nested_child, nested_group, merger_note, aliases_pipe)
REGIONS = [
    # --- Russian Federation subjects (all V2 + V1 + S18 variants) ---
    ("RU-ALT", "ru_subject", "01000000", "01000000", "RU-ALT", "Алтайский край", "Altai Krai", "Siberian", False, False, "", "", "Алтайский|Altay Krai"),
    ("RU-KDA", "ru_subject", "03000000", "03000000", "RU-KDA", "Краснодарский край", "Krasnodar Krai", "Southern", False, False, "", "", "Кубань|Kuban"),
    ("RU-KYA", "ru_subject", "04000000", "04000000", "RU-KYA", "Красноярский край", "Krasnoyarsk Krai", "Siberian", False, False, "", "Merged Taymyr & Evenkia AOs in 2007", ""),
    ("RU-PRI", "ru_subject", "05000000", "05000000", "RU-PRI", "Приморский край", "Primorsky Krai", "Far Eastern", False, False, "", "", "Приморье|Primorye"),
    ("RU-STA", "ru_subject", "07000000", "07000000", "RU-STA", "Ставропольский край", "Stavropol Krai", "North Caucasian", False, False, "", "", "Ставрополье"),
    ("RU-KHA", "ru_subject", "08000000", "08000000", "RU-KHA", "Хабаровский край", "Khabarovsk Krai", "Far Eastern", False, False, "", "", ""),
    ("RU-AMU", "ru_subject", "10000000", "10000000", "RU-AMU", "Амурская область", "Amur Oblast", "Far Eastern", False, False, "", "", "Приамурье"),
    ("RU-ARK-ALL", "ru_subject", "11000000", "11000000", "RU-ARK", "Архангельская область (с автономным округом)", "Arkhangelsk Oblast (incl. Nenets AO)", "Northwestern", True, False, "arkhangelsk", "", "Архангельская область|Архангельская область с НАО|Arkhangelsk Oblast"),
    ("RU-ARK-CORE", "ru_subject", "11000000", "11200000", "RU-ARK", "Архангельская область (без автономного округа)", "Arkhangelsk Oblast (excl. Nenets AO)", "Northwestern", False, True, "arkhangelsk", "", "Архангельская область без автономного округа|Архангельская область без НАО|11800000_arkh_v1"),
    ("RU-NEN", "ru_subject", "11800000", "11100000", "RU-NEN", "Ненецкий автономный округ", "Nenets Autonomous Okrug", "Northwestern", False, True, "arkhangelsk", "", "НАО|Ненецкий АО|Nenets AO"),
    ("RU-AST", "ru_subject", "12000000", "12000000", "RU-AST", "Астраханская область", "Astrakhan Oblast", "Southern", False, False, "", "", ""),
    ("RU-BEL", "ru_subject", "14000000", "14000000", "RU-BEL", "Белгородская область", "Belgorod Oblast", "Central", False, False, "", "", ""),
    ("RU-BRY", "ru_subject", "15000000", "15000000", "RU-BRY", "Брянская область", "Bryansk Oblast", "Central", False, False, "", "", ""),
    ("RU-VLA", "ru_subject", "17000000", "17000000", "RU-VLA", "Владимирская область", "Vladimir Oblast", "Central", False, False, "", "", ""),
    ("RU-VGG", "ru_subject", "18000000", "18000000", "RU-VGG", "Волгоградская область", "Volgograd Oblast", "Southern", False, False, "", "", ""),
    ("RU-VLG", "ru_subject", "19000000", "19000000", "RU-VLG", "Вологодская область", "Vologda Oblast", "Northwestern", False, False, "", "", ""),
    ("RU-VOR", "ru_subject", "20000000", "20000000", "RU-VOR", "Воронежская область", "Voronezh Oblast", "Central", False, False, "", "", ""),
    ("RU-NIZ", "ru_subject", "22000000", "22000000", "RU-NIZ", "Нижегородская область", "Nizhny Novgorod Oblast", "Volga", False, False, "", "", "Горьковская область"),
    ("RU-IVA", "ru_subject", "24000000", "24000000", "RU-IVA", "Ивановская область", "Ivanovo Oblast", "Central", False, False, "", "", ""),
    ("RU-IRK", "ru_subject", "25000000", "25000000", "RU-IRK", "Иркутская область", "Irkutsk Oblast", "Siberian", False, False, "", "Merged Ust-Orda Buryat AO in 2008", ""),
    ("RU-IN", "ru_subject", "26000000", "26000000", "RU-IN", "Республика Ингушетия", "Republic of Ingushetia", "North Caucasian", False, False, "", "", "Ингушетия|Ingushetia"),
    ("RU-KGD", "ru_subject", "27000000", "27000000", "RU-KGD", "Калининградская область", "Kaliningrad Oblast", "Northwestern", False, False, "", "", ""),
    ("RU-TVE", "ru_subject", "28000000", "28000000", "RU-TVE", "Тверская область", "Tver Oblast", "Central", False, False, "", "", "Калининская область"),
    ("RU-KLU", "ru_subject", "29000000", "29000000", "RU-KLU", "Калужская область", "Kaluga Oblast", "Central", False, False, "", "", ""),
    ("RU-KAM", "ru_subject", "30000000", "30000000", "RU-KAM", "Камчатский край", "Kamchatka Krai", "Far Eastern", False, False, "", "Merged Kamchatka Oblast & Koryak AO in 2007", "Камчатская область|Kamchatka Oblast"),
    ("RU-KEM", "ru_subject", "32000000", "32000000", "RU-KEM", "Кемеровская область", "Kemerovo Oblast - Kuzbass", "Siberian", False, False, "", "", "Кемеровская область - Кузбасс|Кемеровская область — Кузбасс|Кузбасс|Kemerovo Oblast|Kuzbass"),
    ("RU-KIR", "ru_subject", "33000000", "33000000", "RU-KIR", "Кировская область", "Kirov Oblast", "Volga", False, False, "", "", ""),
    ("RU-KOS", "ru_subject", "34000000", "34000000", "RU-KOS", "Костромская область", "Kostroma Oblast", "Central", False, False, "", "", ""),
    ("RU-CR", "ru_disputed_reporting", "35000000", "35000000", "UA-43", "Республика Крым", "Republic of Crimea (disputed reporting scope)", "Southern (Rosstat)", False, False, "", "Included in Russian statistics from 2014; internationally disputed", "Крым|Crimea"),
    ("RU-SAM", "ru_subject", "36000000", "36000000", "RU-SAM", "Самарская область", "Samara Oblast", "Volga", False, False, "", "", "Куйбышевская область"),
    ("RU-KGN", "ru_subject", "37000000", "37000000", "RU-KGN", "Курганская область", "Kurgan Oblast", "Ural", False, False, "", "", ""),
    ("RU-KRS", "ru_subject", "38000000", "38000000", "RU-KRS", "Курская область", "Kursk Oblast", "Central", False, False, "", "", ""),
    ("RU-SPE", "ru_subject", "40000000", "40000000", "RU-SPE", "Санкт-Петербург", "Saint Petersburg", "Northwestern", False, False, "", "", "г. Санкт-Петербург|город Санкт-Петербург|СПб|С.-Петербург|г. Ленинград|Ленинград|St. Petersburg|St Petersburg"),
    ("RU-LEN", "ru_subject", "41000000", "41000000", "RU-LEN", "Ленинградская область", "Leningrad Oblast", "Northwestern", False, False, "", "", "Ленобласть|ЛО"),
    ("RU-LIP", "ru_subject", "42000000", "42000000", "RU-LIP", "Липецкая область", "Lipetsk Oblast", "Central", False, False, "", "", ""),
    ("RU-MAG", "ru_subject", "44000000", "44000000", "RU-MAG", "Магаданская область", "Magadan Oblast", "Far Eastern", False, False, "", "", ""),
    ("RU-MOW", "ru_subject", "45000000", "45000000", "RU-MOW", "Москва", "Moscow", "Central", False, False, "", "", "г. Москва|город Москва|Moscow City"),
    ("RU-MOS", "ru_subject", "46000000", "46000000", "RU-MOS", "Московская область", "Moscow Oblast", "Central", False, False, "", "", "Подмосковье|МО"),
    ("RU-MUR", "ru_subject", "47000000", "47000000", "RU-MUR", "Мурманская область", "Murmansk Oblast", "Northwestern", False, False, "", "", ""),
    ("RU-NGR", "ru_subject", "49000000", "49000000", "RU-NGR", "Новгородская область", "Novgorod Oblast", "Northwestern", False, False, "", "", ""),
    ("RU-NVS", "ru_subject", "50000000", "50000000", "RU-NVS", "Новосибирская область", "Novosibirsk Oblast", "Siberian", False, False, "", "", ""),
    ("RU-OMS", "ru_subject", "52000000", "52000000", "RU-OMS", "Омская область", "Omsk Oblast", "Siberian", False, False, "", "", ""),
    ("RU-ORE", "ru_subject", "53000000", "53000000", "RU-ORE", "Оренбургская область", "Orenburg Oblast", "Volga", False, False, "", "", ""),
    ("RU-ORL", "ru_subject", "54000000", "54000000", "RU-ORL", "Орловская область", "Oryol Oblast", "Central", False, False, "", "", "Orel Oblast"),
    ("RU-PNZ", "ru_subject", "56000000", "56000000", "RU-PNZ", "Пензенская область", "Penza Oblast", "Volga", False, False, "", "", ""),
    ("RU-PER", "ru_subject", "57000000", "57000000", "RU-PER", "Пермский край", "Perm Krai", "Volga", False, False, "", "Merged Perm Oblast & Komi-Permyak AO in 2005", "Пермская область|Perm Oblast"),
    ("RU-PSK", "ru_subject", "58000000", "58000000", "RU-PSK", "Псковская область", "Pskov Oblast", "Northwestern", False, False, "", "", ""),
    ("RU-ROS", "ru_subject", "60000000", "60000000", "RU-ROS", "Ростовская область", "Rostov Oblast", "Southern", False, False, "", "", ""),
    ("RU-RYA", "ru_subject", "61000000", "61000000", "RU-RYA", "Рязанская область", "Ryazan Oblast", "Central", False, False, "", "", ""),
    ("RU-SAR", "ru_subject", "63000000", "63000000", "RU-SAR", "Саратовская область", "Saratov Oblast", "Volga", False, False, "", "", ""),
    ("RU-SAK", "ru_subject", "64000000", "64000000", "RU-SAK", "Сахалинская область", "Sakhalin Oblast", "Far Eastern", False, False, "", "", ""),
    ("RU-SVE", "ru_subject", "65000000", "65000000", "RU-SVE", "Свердловская область", "Sverdlovsk Oblast", "Ural", False, False, "", "", "Свердловская обл."),
    ("RU-SMO", "ru_subject", "66000000", "66000000", "RU-SMO", "Смоленская область", "Smolensk Oblast", "Central", False, False, "", "", ""),
    ("RU-SEV", "ru_disputed_reporting", "67000000", "67000000", "UA-40", "Севастополь", "Sevastopol (disputed reporting scope)", "Southern (Rosstat)", False, False, "", "Included in Russian statistics from 2014; internationally disputed", "г. Севастополь|город Севастополь|Sevastopol"),
    ("RU-TAM", "ru_subject", "68000000", "68000000", "RU-TAM", "Тамбовская область", "Tambov Oblast", "Central", False, False, "", "", ""),
    ("RU-TOM", "ru_subject", "69000000", "69000000", "RU-TOM", "Томская область", "Tomsk Oblast", "Siberian", False, False, "", "", ""),
    ("RU-TUL", "ru_subject", "70000000", "70000000", "RU-TUL", "Тульская область", "Tula Oblast", "Central", False, False, "", "", ""),
    ("RU-TYU-ALL", "ru_subject", "71000000", "71000000", "RU-TYU", "Тюменская область (с автономными округами)", "Tyumen Oblast (incl. KhMAO & YaNAO)", "Ural", True, False, "tyumen", "", "Тюменская область|Tyumen Oblast"),
    ("RU-TYU-CORE", "ru_subject", "71600000", "71200000", "RU-TYU", "Тюменская область (без автономных округов)", "Tyumen Oblast (excl. KhMAO & YaNAO)", "Ural", False, True, "tyumen", "", "Тюменская область без автономных округов|Тюменская область без АО"),
    ("RU-KHM", "ru_subject", "71800000", "71100000", "RU-KHM", "Ханты-Мансийский автономный округ — Югра", "Khanty-Mansi Autonomous Okrug - Yugra", "Ural", False, True, "tyumen", "", "ХМАО|ХМАО-Югра|Югра|Ханты-Мансийский автономный округ - Югра|Ханты-Мансийский автономный округ|KhMAO|Yugra"),
    ("RU-YAN", "ru_subject", "71900000", "71140000", "RU-YAN", "Ямало-Ненецкий автономный округ", "Yamalo-Nenets Autonomous Okrug", "Ural", False, True, "tyumen", "", "ЯНАО|Ямал|YaNAO|Yamal"),
    ("RU-ULY", "ru_subject", "73000000", "73000000", "RU-ULY", "Ульяновская область", "Ulyanovsk Oblast", "Volga", False, False, "", "", ""),
    ("RU-CHE", "ru_subject", "75000000", "75000000", "RU-CHE", "Челябинская область", "Chelyabinsk Oblast", "Ural", False, False, "", "", ""),
    ("RU-ZAB", "ru_subject", "76000000", "76000000", "RU-ZAB", "Забайкальский край", "Zabaykalsky Krai", "Far Eastern", False, False, "", "Merged Chita Oblast & Agin-Buryat AO in 2008", "Читинская область|Chita Oblast"),
    ("RU-CHU", "ru_subject", "77000000", "77000000", "RU-CHU", "Чукотский автономный округ", "Chukotka Autonomous Okrug", "Far Eastern", False, False, "", "", "Чукотка|ЧАО|Chukotka"),
    ("RU-YAR", "ru_subject", "78000000", "78000000", "RU-YAR", "Ярославская область", "Yaroslavl Oblast", "Central", False, False, "", "", ""),
    ("RU-AD", "ru_subject", "79000000", "79000000", "RU-AD", "Республика Адыгея", "Republic of Adygea", "Southern", False, False, "", "", "Республика Адыгея (Адыгея)|Адыгея|Adygea"),
    ("RU-BA", "ru_subject", "80000000", "80000000", "RU-BA", "Республика Башкортостан", "Republic of Bashkortostan", "Volga", False, False, "", "", "Башкортостан|Башкирия|Башкирская ССР|Bashkortostan|Bashkiria"),
    ("RU-BU", "ru_subject", "81000000", "81000000", "RU-BU", "Республика Бурятия", "Republic of Buryatia", "Far Eastern", False, False, "", "", "Бурятия|Бурятская ССР|Buryatia"),
    ("RU-DA", "ru_subject", "82000000", "82000000", "RU-DA", "Республика Дагестан", "Republic of Dagestan", "North Caucasian", False, False, "", "", "Дагестан|Дагестанская ССР|Dagestan"),
    ("RU-KB", "ru_subject", "83000000", "83000000", "RU-KB", "Кабардино-Балкарская Республика", "Kabardino-Balkar Republic", "North Caucasian", False, False, "", "", "Кабардино-Балкария|КБР|Кабардино-Балкарская ССР|Kabardino-Balkaria"),
    ("RU-AL", "ru_subject", "84000000", "84000000", "RU-AL", "Республика Алтай", "Altai Republic", "Siberian", False, False, "", "", "Горный Алтай|Republic of Altai"),
    ("RU-KL", "ru_subject", "85000000", "85000000", "RU-KL", "Республика Калмыкия", "Republic of Kalmykia", "Southern", False, False, "", "", "Калмыкия|Калмыцкая ССР|Kalmykia"),
    ("RU-KR", "ru_subject", "86000000", "86000000", "RU-KR", "Республика Карелия", "Republic of Karelia", "Northwestern", False, False, "", "", "Карелия|Карельская АССР|Karelia"),
    ("RU-KO", "ru_subject", "87000000", "87000000", "RU-KO", "Республика Коми", "Komi Republic", "Northwestern", False, False, "", "", "Коми|Коми ССР|Komi"),
    ("RU-ME", "ru_subject", "88000000", "88000000", "RU-ME", "Республика Марий Эл", "Mari El Republic", "Volga", False, False, "", "", "Марий Эл|Марийская ССР|Mari El"),
    ("RU-MO", "ru_subject", "89000000", "89000000", "RU-MO", "Республика Мордовия", "Republic of Mordovia", "Volga", False, False, "", "", "Мордовия|Мордовская ССР|Mordovia"),
    ("RU-SE", "ru_subject", "90000000", "90000000", "RU-SE", "Республика Северная Осетия — Алания", "Republic of North Ossetia-Alania", "North Caucasian", False, False, "", "", "Республика Северная Осетия - Алания|Республика Северная Осетия-Алания|Северная Осетия|Северо-Осетинская ССР|North Ossetia"),
    ("RU-KC", "ru_subject", "91000000", "91000000", "RU-KC", "Карачаево-Черкесская Республика", "Karachay-Cherkess Republic", "North Caucasian", False, False, "", "", "Карачаево-Черкесия|КЧР|Karachay-Cherkessia"),
    ("RU-TA", "ru_subject", "92000000", "92000000", "RU-TA", "Республика Татарстан", "Republic of Tatarstan", "Volga", False, False, "", "", "Республика Татарстан (Татарстан)|Татарстан|Татарская ССР|Tatarstan"),
    ("RU-TY", "ru_subject", "93000000", "93000000", "RU-TY", "Республика Тыва", "Tuva Republic", "Siberian", False, False, "", "", "Тыва|Тува|Тувинская АССР|Tuva|Tyva"),
    ("RU-UD", "ru_subject", "94000000", "94000000", "RU-UD", "Удмуртская Республика", "Udmurt Republic", "Volga", False, False, "", "", "Удмуртия|Udmurtia"),
    ("RU-KK", "ru_subject", "95000000", "95000000", "RU-KK", "Республика Хакасия", "Republic of Khakassia", "Siberian", False, False, "", "", "Хакасия|Khakassia"),
    ("RU-CE", "ru_subject", "96000000", "96000000", "RU-CE", "Чеченская Республика", "Chechen Republic", "North Caucasian", False, False, "", "", "Чечня|Chechnya"),
    ("RU-CU", "ru_subject", "97000000", "97000000", "RU-CU", "Чувашская Республика", "Chuvash Republic", "Volga", False, False, "", "", "Чувашская Республика - Чувашия|Чувашская Республика — Чувашия|Чувашия|Чувашская ССР|Chuvashia"),
    ("RU-SA", "ru_subject", "98000000", "98000000", "RU-SA", "Республика Саха (Якутия)", "Sakha (Yakutia) Republic", "Far Eastern", False, False, "", "", "Якутия|Саха|Якутская-Саха ССР|Sakha|Yakutia"),
    ("RU-YEV", "ru_subject", "99000000", "99000000", "RU-YEV", "Еврейская автономная область", "Jewish Autonomous Oblast", "Far Eastern", False, False, "", "", "ЕАО|Jewish AO"),

    # --- Pre-merger abolished autonomous okrugs (2005-2008) ---
    ("RU-HIST-KOP", "ru_merged_predecessor", "57000000", "57100000", "RU-PER", "Коми-Пермяцкий автономный округ", "Komi-Permyak AO (merged into Perm Krai 2005)", "Volga", False, False, "", "Merged into Perm Krai (57000000) on 2005-12-01", "Коми-Пермяцкий АО|Komi-Permyak AO"),
    ("RU-HIST-TAY", "ru_merged_predecessor", "04000000", "04100000", "RU-KYA", "Таймырский (Долгано-Ненецкий) автономный округ", "Taymyr AO (merged into Krasnoyarsk Krai 2007)", "Siberian", False, False, "", "Merged into Krasnoyarsk Krai (04000000) on 2007-01-01", "Таймырский АО|Taymyr AO"),
    ("RU-HIST-EVE", "ru_merged_predecessor", "04000000", "04130000", "RU-KYA", "Эвенкийский автономный округ", "Evenk AO (merged into Krasnoyarsk Krai 2007)", "Siberian", False, False, "", "Merged into Krasnoyarsk Krai (04000000) on 2007-01-01", "Эвенкийский АО|Evenkia"),
    ("RU-HIST-KOR", "ru_merged_predecessor", "30000000", "30100000", "RU-KAM", "Корякский автономный округ", "Koryak AO (merged into Kamchatka Krai 2007)", "Far Eastern", False, False, "", "Merged into Kamchatka Krai (30000000) on 2007-07-01", "Корякский АО|Koryak AO"),
    ("RU-HIST-UOB", "ru_merged_predecessor", "25000000", "25100000", "RU-IRK", "Усть-Ордынский Бурятский автономный округ", "Ust-Orda Buryat AO (merged into Irkutsk Oblast 2008)", "Siberian", False, False, "", "Merged into Irkutsk Oblast (25000000) on 2008-01-01", "Усть-Ордынский Бурятский АО|УОБАО"),
    ("RU-HIST-AGB", "ru_merged_predecessor", "76000000", "76100000", "RU-ZAB", "Агинский Бурятский автономный округ", "Agin-Buryat AO (merged into Zabaykalsky Krai 2008)", "Far Eastern", False, False, "", "Merged into Zabaykalsky Krai (76000000) on 2008-03-01", "Агинский Бурятский АО|АБАО"),

    # --- Soviet Union & 15 Union Republics (distinct historical entities; never conflated with modern RF) ---
    ("SU00", "soviet_union", "", "", "SUN", "СССР", "USSR", "USSR (1922-1991)", True, False, "ussr", "Dissolved Dec 1991; do not equate with RSFSR or Russian Federation", "Союз ССР|Soviet Union"),
    ("SU01", "soviet_republic", "", "", "RUS", "РСФСР", "RSFSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Russian Federation (RUS)", "Российская СФСР|Russian SFSR"),
    ("SU02", "soviet_republic", "", "", "UKR", "Украинская ССР", "Ukrainian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Ukraine (UKR)", "УССР|Украина (СССР)"),
    ("SU03", "soviet_republic", "", "", "BLR", "Белорусская ССР", "Byelorussian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Belarus (BLR)", "БССР|Belarusian SSR"),
    ("SU04", "soviet_republic", "", "", "UZB", "Узбекская ССР", "Uzbek SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Uzbekistan (UZB)", "УзССР|Республика Узбекистан (1991)"),
    ("SU05", "soviet_republic", "", "", "KAZ", "Казахская ССР", "Kazakh SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Kazakhstan (KAZ)", "КазССР"),
    ("SU06", "soviet_republic", "", "", "GEO", "Грузинская ССР", "Georgian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Georgia (GEO)", "ГССР|Республика Грузия (1991)"),
    ("SU07", "soviet_republic", "", "", "AZE", "Азербайджанская ССР", "Azerbaijan SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Azerbaijan (AZE)", "АзССР|Азербайджанская Республика (1991)"),
    ("SU08", "soviet_republic", "", "", "LTU", "Литовская ССР", "Lithuanian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Lithuania (LTU)", "ЛитССР|Литовская Республика (1991)"),
    ("SU09", "soviet_republic", "", "", "MDA", "Молдавская ССР", "Moldavian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Moldova (MDA)", "МССР|Молдавская ССР / Республика Молдова"),
    ("SU10", "soviet_republic", "", "", "LVA", "Латвийская ССР", "Latvian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Latvia (LVA)", "ЛатССР|Латвийская Республика (1991)"),
    ("SU11", "soviet_republic", "", "", "KGZ", "Киргизская ССР", "Kirghiz SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Kyrgyzstan (KGZ)", "КиргССР|Kyrgyz SSR|Республика Кыргызстан (1991)"),
    ("SU12", "soviet_republic", "", "", "TJK", "Таджикская ССР", "Tajik SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Tajikistan (TJK)", "ТаджССР|Республика Таджикистан (1991)"),
    ("SU13", "soviet_republic", "", "", "ARM", "Армянская ССР", "Armenian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Armenia (ARM)", "АрмССР|Республика Армения (1991)"),
    ("SU14", "soviet_republic", "", "", "TKM", "Туркменская ССР", "Turkmen SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Turkmenistan (TKM)", "ТуркмССР"),
    ("SU15", "soviet_republic", "", "", "EST", "Эстонская ССР", "Estonian SSR", "USSR (1922-1991)", False, True, "ussr", "Successor: Estonia (EST)", "ЭССР|Эстонская Республика (1991)"),
]


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "entity_id", "entity_type", "oktmo", "okato", "iso_code",
        "name_ru", "name_en", "federal_district",
        "is_nested_parent", "is_nested_child", "nested_group",
        "merger_note", "aliases",
    ]
    rows = []
    seen = set()
    for rec in REGIONS:
        assert rec[0] not in seen, f"Duplicate entity_id {rec[0]}"
        seen.add(rec[0])
        rows.append(
            {
                "entity_id": rec[0],
                "entity_type": rec[1],
                "oktmo": rec[2],
                "okato": rec[3],
                "iso_code": rec[4],
                "name_ru": rec[5],
                "name_en": rec[6],
                "federal_district": rec[7],
                "is_nested_parent": "true" if rec[8] else "false",
                "is_nested_child": "true" if rec[9] else "false",
                "nested_group": rec[10],
                "merger_note": rec[11],
                "aliases": rec[12],
            }
        )
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} geography crosswalk records to {OUT}")


if __name__ == "__main__":
    main()
