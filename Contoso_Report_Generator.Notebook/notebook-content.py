# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {}
# META }

# CELL ********************

import base64
import hashlib
import json
import sempy.fabric as fabric

# ==============================================================================
# KONFIGURACJA
# ==============================================================================
REPORT_NAME = "Contoso Executive Analytics"
TEMPLATE_CANDIDATES = [REPORT_NAME, "Contoso Executive Analytics", "Contoso Sales Performance"]

ws_id = fabric.get_workspace_id()
client = fabric.FabricRestClient()

# ==============================================================================
# 1. POBRANIE SCHEMATÓW PBIR I POŁĄCZENIA DO MODELU SEMANTYCZNEGO
# ==============================================================================
reports_df = fabric.list_reports(workspace=ws_id)
template_matches = reports_df[reports_df["Name"].isin(TEMPLATE_CANDIDATES)]
if template_matches.empty:
    raise RuntimeError(f"Nie znaleziono żadnego raportu bazowego ({TEMPLATE_CANDIDATES}) w workspace.")

preferred = template_matches[template_matches["Name"] == REPORT_NAME]
template_row = (preferred if not preferred.empty else template_matches).iloc[0]
template_id = template_row["Id"]
print(f"Pobieram schematy PBIR i połączenie z: '{template_row['Name']}'...")

template_resp = client.post(
    f"/v1/workspaces/{ws_id}/reports/{template_id}/getDefinition",
    lro_wait=True,
)
base_parts = {p["path"]: p["payload"] for p in template_resp.json()["definition"]["parts"]}

def decode_part(path: str) -> str:
    return base64.b64decode(base_parts[path]).decode("utf-8")

def encode_json(obj: dict) -> str:
    raw = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
    return base64.b64encode(raw).decode("utf-8")

base_report_json = json.loads(decode_part("definition/report.json"))
base_pages_json = json.loads(decode_part("definition/pages/pages.json"))

SCHEMA_REPORT = base_report_json["$schema"]
SCHEMA_PAGES = base_pages_json["$schema"]
SCHEMA_PAGE = next(
    json.loads(decode_part(p))["$schema"]
    for p in base_parts
    if p.endswith("/page.json")
)
SCHEMA_VISUAL = next(
    json.loads(decode_part(p))["$schema"]
    for p in base_parts
    if p.endswith("/visual.json")
)

BASE_THEME_PATH = "StaticResources/SharedResources/BaseThemes/Fluent2-CY26SU11.json"

# Domyślna selekcja slicera Year = 2025
DEFAULT_YEAR_FILTER = {
    "filter": {
        "Version": 2,
        "From": [{"Name": "d", "Entity": "date", "Type": 0}],
        "Where": [
            {
                "Condition": {
                    "In": {
                        "Expressions": [
                            {"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Year"}}
                        ],
                        "Values": [[{"Literal": {"Value": "2025L"}}]],
                    }
                }
            }
        ],
    }
}

# ==============================================================================
# 2. MOTYW CIEMNY (Slate + Electric Cyan / Indigo / Emerald)
# ==============================================================================
CUSTOM_THEME_FILENAME = "ContosoExecutiveDark_v5.json"
custom_theme = {
    "name": "ContosoExecutiveDark_v5",
    "dataColors": [
        "#38BDF8",  # Electric Cyan
        "#818CF8",  # Soft Indigo
        "#34D399",  # Emerald
        "#FBBF24",  # Amber
        "#FB7185",  # Rose
        "#A78BFA",  # Violet
        "#2DD4BF",  # Teal
        "#F472B6",  # Pink
    ],
    "background": "#0B1120",
    "foreground": "#F8FAFC",
    "firstLevelElements": "#F8FAFC",
    "secondLevelElements": "#CBD5E1",
    "thirdLevelElements": "#334155",
    "fourthLevelElements": "#475569",
    "secondaryBackground": "#1E293B",
    "tableAccent": "#38BDF8",
    "good": "#34D399",
    "neutral": "#FBBF24",
    "bad": "#FB7185",
    "textClasses": {
        "callout": {"fontSize": 23, "fontFace": "Segoe UI Semibold", "color": "#F8FAFC"},
        "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#F8FAFC"},
        "header": {"fontSize": 10, "fontFace": "Segoe UI Semibold", "color": "#E2E8F0"},
        "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": "#CBD5E1"},
    },
    "visualStyles": {
        "page": {
            "*": {
                "background": [{"color": {"solid": {"color": "#0B1120"}}, "transparency": 0}],
                "outspace": [{"color": {"solid": {"color": "#070B14"}}, "transparency": 0}],
            }
        },
        "*": {
            "*": {
                "background": [{"color": {"solid": {"color": "#131C31"}}, "transparency": 0}],
                "border": [{"show": True, "color": {"solid": {"color": "#1E293B"}}, "radius": 10}],
                "title": [
                    {
                        "show": True,
                        "fontColor": {"solid": {"color": "#F8FAFC"}},
                        "fontSize": 11,
                        "fontFamily": "Segoe UI Semibold",
                    }
                ],
                "subTitle": [{"show": False}],
                "categoryAxis": [
                    {
                        "show": True,
                        "labelColor": {"solid": {"color": "#CBD5E1"}},
                        "fontSize": 9,
                        "gridlineShow": False,
                        "showAxisTitle": False,
                    }
                ],
                "valueAxis": [
                    {
                        "show": True,
                        "labelColor": {"solid": {"color": "#CBD5E1"}},
                        "fontSize": 9,
                        "gridlineShow": True,
                        "gridlineColor": {"solid": {"color": "#1E293B"}},
                        "showAxisTitle": False,
                    }
                ],
                "legend": [
                    {
                        "show": True,
                        "position": "Top",
                        "labelColor": {"solid": {"color": "#E2E8F0"}},
                        "fontSize": 10,
                    }
                ],
                "labels": [
                    {
                        "show": True,
                        "color": {"solid": {"color": "#F1F5F9"}},
                        "fontSize": 9,
                    }
                ],
                "visualHeader": [
                    {
                        "background": {"solid": {"color": "#1E293B"}},
                        "foreground": {"solid": {"color": "#CBD5E1"}},
                        "transparency": 0,
                    }
                ],
            }
        },
        "slicer": {
            "*": {
                "items": [
                    {
                        "fontColor": {"solid": {"color": "#F8FAFC"}},
                        "background": {"solid": {"color": "#1E293B"}},
                        "textSize": 10,
                    }
                ],
                "header": [
                    {
                        "fontColor": {"solid": {"color": "#94A3B8"}},
                        "textSize": 9,
                    }
                ],
            }
        },
        "cardVisual": {
            "*": {
                "background": [{"show": False}],
                "border": [{"show": False}],
                "title": [{"show": False}],
                "subTitle": [{"show": False}],
            }
        },
        "pieChart": {
            "*": {
                "legend": [{"show": True, "position": "RightCenter", "labelColor": {"solid": {"color": "#E2E8F0"}}, "fontSize": 10}],
                "labels": [{"show": True, "labelStyle": "Data value, percent of total", "color": {"solid": {"color": "#F8FAFC"}}, "fontSize": 9}],
            }
        },
        "pivotTable": {
            "*": {
                "grid": [
                    {
                        "gridVertical": False,
                        "gridHorizontal": True,
                        "gridHorizontalColor": {"solid": {"color": "#1E293B"}},
                        "outlineColor": {"solid": {"color": "#334155"}},
                        "textSize": 9,
                    }
                ],
                "columnHeaders": [
                    {
                        "fontColor": {"solid": {"color": "#F8FAFC"}},
                        "backColor": {"solid": {"color": "#1E293B"}},
                        "fontFamily": "Segoe UI Semibold",
                        "fontSize": 9,
                    }
                ],
                "rowHeaders": [
                    {
                        "fontColor": {"solid": {"color": "#E2E8F0"}},
                        "backColor": {"solid": {"color": "#131C31"}},
                        "fontSize": 9,
                    }
                ],
                "values": [
                    {
                        "fontColorPrimary": {"solid": {"color": "#F8FAFC"}},
                        "backColorPrimary": {"solid": {"color": "#131C31"}},
                        "fontColorSecondary": {"solid": {"color": "#E2E8F0"}},
                        "backColorSecondary": {"solid": {"color": "#0F172A"}},
                    }
                ],
                "total": [
                    {
                        "fontColor": {"solid": {"color": "#38BDF8"}},
                        "backColor": {"solid": {"color": "#1E293B"}},
                        "fontFamily": "Segoe UI Semibold",
                    }
                ],
            }
        },
        "tableEx": {
            "*": {
                "grid": [
                    {
                        "gridVertical": False,
                        "gridHorizontal": True,
                        "gridHorizontalColor": {"solid": {"color": "#1E293B"}},
                        "outlineColor": {"solid": {"color": "#334155"}},
                        "textSize": 10,
                    }
                ],
                "columnHeaders": [
                    {
                        "fontColor": {"solid": {"color": "#F8FAFC"}},
                        "backColor": {"solid": {"color": "#1E293B"}},
                        "fontFamily": "Segoe UI Semibold",
                        "fontSize": 10,
                    }
                ],
                "values": [
                    {
                        "fontColorPrimary": {"solid": {"color": "#F8FAFC"}},
                        "backColorPrimary": {"solid": {"color": "#131C31"}},
                        "fontColorSecondary": {"solid": {"color": "#E2E8F0"}},
                        "backColorSecondary": {"solid": {"color": "#0F172A"}},
                    }
                ],
                "total": [
                    {
                        "fontColor": {"solid": {"color": "#38BDF8"}},
                        "backColor": {"solid": {"color": "#1E293B"}},
                        "fontFamily": "Segoe UI Semibold",
                    }
                ],
            }
        },
    },
}

report_json = {
    "$schema": SCHEMA_REPORT,
    "themeCollection": {
        "baseTheme": {
            "name": "Fluent2-CY26SU11",
            "reportVersionAtImport": {"visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"},
            "type": "SharedResources",
        },
        "customTheme": {
            "name": CUSTOM_THEME_FILENAME,
            "reportVersionAtImport": {"visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"},
            "type": "RegisteredResources",
        },
    },
    "objects": {
        "section": [{"properties": {"verticalAlignment": {"expr": {"Literal": {"Value": "'Top'"}}}}}],
        "outspacePane": [{"properties": {"expanded": {"expr": {"Literal": {"Value": "false"}}}}}],
    },
    "resourcePackages": [
        {
            "name": "SharedResources",
            "type": "SharedResources",
            "items": [
                {
                    "name": "Fluent2-CY26SU11",
                    "path": "BaseThemes/Fluent2-CY26SU11.json",
                    "type": "BaseTheme",
                }
            ],
        },
        {
            "name": "RegisteredResources",
            "type": "RegisteredResources",
            "items": [
                {
                    "name": CUSTOM_THEME_FILENAME,
                    "path": CUSTOM_THEME_FILENAME,
                    "type": "CustomTheme",
                }
            ],
        },
    ],
    "settings": {
        "useStylableVisualContainerHeader": True,
        "exportDataMode": "AllowSummarized",
        "defaultDrillFilterOtherVisuals": True,
        "allowChangeFilterTypes": True,
        "useEnhancedTooltips": True,
        "useDefaultAggregateDisplayName": True,
    },
}

# ==============================================================================
# 3. HELPERY DO BUDOWANIA PBIR
# ==============================================================================
def uid(seed: str) -> str:
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:20]

def lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}

def col_proj(entity: str, prop: str, active: bool | None = None) -> dict:
    p = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if active is not None:
        p["active"] = active
    return p

def msr_proj(prop: str, entity: str = "_Measures") -> dict:
    return {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }

def sort_by_msr(prop: str, direction: str = "Descending", entity: str = "_Measures") -> dict:
    return {"sort": [{"field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}, "direction": direction}]}

def sort_by_col(entity: str, prop: str, direction: str = "Ascending") -> dict:
    return {"sort": [{"field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}, "direction": direction}]}

def vco_title(text: str | None = None, show: bool = True) -> dict:
    base = {"subTitle": [{"properties": {"show": lit("false")}}]}
    if not show:
        base["title"] = [{"properties": {"show": lit("false")}}]
    else:
        base["title"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{text}'"),
                    "fontColor": {"solid": {"color": lit("'#F8FAFC'")}},
                    "fontSize": lit("11D"),
                    "fontFamily": lit("'Segoe UI Semibold'"),
                }
            }
        ]
    return base

def make_header_textbox(page_key: str, title: str, subtitle: str) -> dict:
    return {
        "$schema": SCHEMA_VISUAL,
        "name": uid(f"{page_key}_header"),
        "position": {"x": 20, "y": 14, "z": 0, "height": 52, "width": 780, "tabOrder": 0},
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": title,
                                            "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "18px", "color": "#F8FAFC"},
                                        }
                                    ],
                                    "horizontalTextAlignment": "left",
                                },
                                {
                                    "textRuns": [
                                        {
                                            "value": subtitle,
                                            "textStyle": {"fontFamily": "Segoe UI", "fontSize": "11px", "color": "#94A3B8"},
                                        }
                                    ],
                                    "horizontalTextAlignment": "left",
                                },
                            ]
                        }
                    }
                ]
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "padding": [{"properties": {"top": lit("2D"), "bottom": lit("0D"), "left": lit("2D"), "right": lit("0D")}}],
            },
        },
    }

def make_page_nav(page_key: str) -> dict:
    return {
        "$schema": SCHEMA_VISUAL,
        "name": uid(f"{page_key}_pagenav"),
        "position": {"x": 20, "y": 72, "z": 1, "height": 34, "width": 1240, "tabOrder": 1},
        "visual": {
            "visualType": "pageNavigator",
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                **vco_title(show=False),
            },
        },
    }

def make_slicer(page_key: str, idx: int, entity: str, prop: str, x: int, sync_group: str, default_filter: dict | None = None) -> dict:
    objects = {
        "data": [{"properties": {"mode": lit("'Dropdown'")}}],
        "header": [{"properties": {"show": lit("true"), "fontColor": {"solid": {"color": lit("'#94A3B8'")}}, "textSize": lit("9D")}}],
    }
    if default_filter is not None:
        objects["general"] = [{"properties": {"filter": default_filter}}]
    return {
        "$schema": SCHEMA_VISUAL,
        "name": uid(f"{page_key}_slicer_{idx}_{entity}_{prop}"),
        "position": {"x": x, "y": 14, "z": 2 + idx, "height": 52, "width": 214, "tabOrder": 2 + idx},
        "visual": {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [col_proj(entity, prop, active=True)]}}},
            "syncGroup": {"groupName": sync_group, "fieldChanges": True, "filterChanges": True},
            "objects": objects,
            "visualContainerObjects": {
                **vco_title(show=False),
                "padding": [{"properties": {"top": lit("2D"), "bottom": lit("2D"), "left": lit("10D"), "right": lit("10D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }

def make_kpi_card(page_key: str, idx: int, measure: str, x: int, w: int) -> dict:
    return {
        "$schema": SCHEMA_VISUAL,
        "name": uid(f"{page_key}_kpi_{idx}_{measure}"),
        "position": {"x": x, "y": 116, "z": 10 + idx, "height": 94, "width": w, "tabOrder": 10 + idx},
        "visual": {
            "visualType": "cardVisual",
            "query": {"queryState": {"Data": {"projections": [msr_proj(measure)]}}},
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                **vco_title(show=False),
                "padding": [{"properties": {"top": lit("0D"), "bottom": lit("0D"), "left": lit("0D"), "right": lit("0D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }

def kpi_row(page_key: str, measures: list[str]) -> list[dict]:
    n = len(measures)
    gap = 12
    total_w = 1240
    card_w = (total_w - gap * (n - 1)) // n
    return [make_kpi_card(page_key, i, m, 20 + i * (card_w + gap), card_w) for i, m in enumerate(measures)]

def make_chart(
    page_key: str,
    key: str,
    visual_type: str,
    title: str,
    query_state: dict,
    x: int,
    y: int,
    w: int,
    h: int,
    z: int,
    sort_def: dict | None = None,
    hide_labels: bool = False,
) -> dict:
    query_obj = {"queryState": query_state}
    if sort_def:
        query_obj["sortDefinition"] = sort_def
    vis_obj = {
        "visualType": visual_type,
        "query": query_obj,
        "visualContainerObjects": {
            **vco_title(title, show=True),
            "padding": [{"properties": {"top": lit("8D"), "bottom": lit("8D"), "left": lit("10D"), "right": lit("10D")}}],
        },
        "drillFilterOtherVisuals": True,
    }
    if hide_labels:
        vis_obj["objects"] = {"labels": [{"properties": {"show": lit("false")}}]}
    return {
        "$schema": SCHEMA_VISUAL,
        "name": uid(f"{page_key}_{key}"),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": vis_obj,
    }

# ==============================================================================
# 4. UKŁAD 5 STRON (SIATKA 1280x720, MARGINES 20px)
# ==============================================================================
pages_spec = []

# --- STRONA 1: Overview ---
p1 = "p1_overview"
pages_spec.append((p1, "01 | Overview", [
    make_header_textbox(p1, "Contoso Executive Analytics — Overview", "Revenue, gross margin & year-over-year performance across categories and regions"),
    make_slicer(p1, 1, "date", "Year", 816, "SyncYear", DEFAULT_YEAR_FILTER),
    make_slicer(p1, 2, "customer", "Continent", 1046, "SyncContinent"),
    make_page_nav(p1),
    *kpi_row(p1, ["Sales Amount", "Gross Margin", "Gross Margin %", "Sales YoY %", "Orders"]),
    make_chart(
        p1, "combo_monthly", "lineClusteredColumnComboChart",
        "Monthly Revenue vs Prior Year",
        {
            "Category": {"projections": [col_proj("date", "YearMonth", active=True)]},
            "Y": {"projections": [msr_proj("Sales Amount")]},
            "Y2": {"projections": [msr_proj("Sales Amount PY")]},
        },
        20, 224, 738, 232, 20,
        sort_by_col("date", "YearMonth", "Ascending"),
        hide_labels=True,
    ),
    make_chart(
        p1, "bar_category", "clusteredBarChart",
        "Revenue by Product Category",
        {"Category": {"projections": [col_proj("product", "CategoryName", active=True)]}, "Y": {"projections": [msr_proj("Sales Amount")]}},
        774, 224, 486, 232, 21,
        sort_by_msr("Sales Amount", "Descending"),
    ),
    make_chart(
        p1, "bar_country", "clusteredBarChart",
        "Revenue by Customer Country",
        {"Category": {"projections": [col_proj("customer", "CountryFull", active=True)]}, "Y": {"projections": [msr_proj("Sales Amount")]}},
        20, 470, 612, 230, 22,
        sort_by_msr("Sales Amount", "Descending"),
    ),
    make_chart(
        p1, "pie_continent", "pieChart",
        "Revenue Share by Continent",
        {"Category": {"projections": [col_proj("customer", "Continent", active=True)]}, "Y": {"projections": [msr_proj("Sales Amount")]}},
        648, 470, 612, 230, 23,
        sort_by_msr("Sales Amount", "Descending"),
    ),
]))

# --- STRONA 2: Time & YoY Trends ---
p2 = "p2_time"
pages_spec.append((p2, "02 | Time & YoY", [
    make_header_textbox(p2, "Time Intelligence & YoY Momentum", "YTD/QTD accumulation, year-over-year growth rates & quarterly comparison"),
    make_slicer(p2, 1, "date", "Year", 816, "SyncYear", DEFAULT_YEAR_FILTER),
    make_slicer(p2, 2, "product", "CategoryName", 1046, "SyncCategory"),
    make_page_nav(p2),
    *kpi_row(p2, ["Sales Amount YTD", "Sales Amount QTD", "Sales YoY Change", "Sales YoY %"]),
    make_chart(
        p2, "col_yoy_pct", "clusteredColumnChart",
        "Sales YoY Growth % by Month",
        {"Category": {"projections": [col_proj("date", "YearMonth", active=True)]}, "Y": {"projections": [msr_proj("Sales YoY %")]}},
        20, 224, 612, 232, 20,
        sort_by_col("date", "YearMonth", "Ascending"),
        hide_labels=True,
    ),
    make_chart(
        p2, "area_running", "areaChart",
        "Cumulative Revenue (Running Total)",
        {"Category": {"projections": [col_proj("date", "YearMonth", active=True)]}, "Y": {"projections": [msr_proj("Sales Running Total")]}},
        648, 224, 612, 232, 21,
        sort_by_col("date", "YearMonth", "Ascending"),
        hide_labels=True,
    ),
    make_chart(
        p2, "matrix_time", "pivotTable",
        "Quarterly & Monthly Performance Matrix (click + to expand)",
        {
            "Columns": {"projections": []},
            "Rows": {"projections": [col_proj("date", "YearQuarter", active=True), col_proj("date", "YearMonth", active=False)]},
            "Values": {"projections": [msr_proj("Sales Amount"), msr_proj("Sales Amount PY"), msr_proj("Sales YoY Change"), msr_proj("Sales YoY %"), msr_proj("Gross Margin %")]},
        },
        20, 470, 738, 230, 22,
        sort_by_col("date", "YearQuarter", "Ascending"),
    ),
    make_chart(
        p2, "col_quarter_vs_py", "clusteredColumnChart",
        "Quarterly Revenue vs Prior Year",
        {
            "Category": {"projections": [col_proj("date", "YearQuarter", active=True)]},
            "Y": {"projections": [msr_proj("Sales Amount"), msr_proj("Sales Amount PY")]},
        },
        774, 470, 486, 230, 23,
        sort_by_col("date", "YearQuarter", "Ascending"),
        hide_labels=True,
    ),
]))

# --- STRONA 3: Products & Margin ---
p3 = "p3_products"
pages_spec.append((p3, "03 | Products & Margin", [
    make_header_textbox(p3, "Product Portfolio & Profitability", "Brand contribution, subcategory margin efficiency & full product ranking"),
    make_slicer(p3, 1, "date", "Year", 816, "SyncYear", DEFAULT_YEAR_FILTER),
    make_slicer(p3, 2, "product", "CategoryName", 1046, "SyncCategory"),
    make_page_nav(p3),
    *kpi_row(p3, ["Gross Margin", "Gross Margin %", "Total Cost", "Total Quantity"]),
    make_chart(
        p3, "bar_brand", "clusteredBarChart",
        "Revenue by Brand",
        {"Category": {"projections": [col_proj("product", "Brand", active=True)]}, "Y": {"projections": [msr_proj("Sales Amount")]}},
        20, 224, 612, 232, 20,
        sort_by_msr("Sales Amount", "Descending"),
    ),
    make_chart(
        p3, "bar_subcat_margin", "clusteredBarChart",
        "Gross Margin % by Subcategory",
        {"Category": {"projections": [col_proj("product", "SubCategoryName", active=True)]}, "Y": {"projections": [msr_proj("Gross Margin %")]}},
        648, 224, 612, 232, 21,
        sort_by_msr("Gross Margin %", "Descending"),
    ),
    make_chart(
        p3, "table_products", "tableEx",
        "Top Products Profitability & Ranking",
        {
            "Values": {
                "projections": [
                    msr_proj("Product Rank"),
                    col_proj("product", "ProductName"),
                    col_proj("product", "CategoryName"),
                    col_proj("product", "Brand"),
                    msr_proj("Sales Amount"),
                    msr_proj("Gross Margin"),
                    msr_proj("Gross Margin %"),
                    msr_proj("Total Quantity"),
                ]
            }
        },
        20, 470, 1240, 230, 22,
        sort_by_msr("Sales Amount", "Descending"),
    ),
]))

# --- STRONA 4: Customers & Stores ---
p4 = "p4_customers_stores"
pages_spec.append((p4, "04 | Customers & Stores", [
    make_header_textbox(p4, "Customers & Store Network", "Customer demographics, average basket value & store network ranking"),
    make_slicer(p4, 1, "date", "Year", 816, "SyncYear", DEFAULT_YEAR_FILTER),
    make_slicer(p4, 2, "store", "Status", 1046, "SyncStoreStatus"),
    make_page_nav(p4),
    *kpi_row(p4, ["Customers", "Orders", "Average Order Value", "Sales Amount"]),
    make_chart(
        p4, "pie_gender", "pieChart",
        "Revenue by Gender",
        {"Category": {"projections": [col_proj("customer", "Gender", active=True)]}, "Y": {"projections": [msr_proj("Sales Amount")]}},
        20, 224, 402, 232, 20,
        sort_by_msr("Sales Amount", "Descending"),
    ),
    make_chart(
        p4, "bar_occupation", "clusteredBarChart",
        "Revenue by Occupation",
        {"Category": {"projections": [col_proj("customer", "Occupation", active=True)]}, "Y": {"projections": [msr_proj("Sales Amount")]}},
        438, 224, 404, 232, 21,
        sort_by_msr("Sales Amount", "Descending"),
    ),
    make_chart(
        p4, "col_store_country", "clusteredColumnChart",
        "Store Revenue by Country",
        {"Category": {"projections": [col_proj("store", "CountryName", active=True)]}, "Y": {"projections": [msr_proj("Sales Amount")]}},
        858, 224, 402, 232, 22,
        sort_by_msr("Sales Amount", "Descending"),
    ),
    make_chart(
        p4, "table_stores", "tableEx",
        "Store Network Performance",
        {
            "Values": {
                "projections": [
                    col_proj("store", "StoreKey"),
                    col_proj("store", "Description"),
                    col_proj("store", "CountryName"),
                    col_proj("store", "Status"),
                    msr_proj("Sales Amount"),
                    msr_proj("Orders"),
                    msr_proj("Customers"),
                    msr_proj("Gross Margin %"),
                ]
            }
        },
        20, 470, 1240, 230, 23,
        sort_by_msr("Sales Amount", "Descending"),
    ),
]))

# --- STRONA 5: Delivery & Logistics ---
p5 = "p5_delivery"
pages_spec.append((p5, "05 | Delivery & Logistics", [
    make_header_textbox(p5, "Delivery & Fulfillment Performance", "Ordered vs delivered revenue timing, fulfilled orders & regional logistics"),
    make_slicer(p5, 1, "date", "Year", 816, "SyncYear", DEFAULT_YEAR_FILTER),
    make_slicer(p5, 2, "customer", "Continent", 1046, "SyncContinent"),
    make_page_nav(p5),
    *kpi_row(p5, ["Delivered Sales Amount", "Delivered Orders", "Sales Amount", "Orders"]),
    make_chart(
        p5, "combo_delivery", "lineClusteredColumnComboChart",
        "Delivered vs Ordered Revenue by Month",
        {
            "Category": {"projections": [col_proj("date", "YearMonth", active=True)]},
            "Y": {"projections": [msr_proj("Delivered Sales Amount")]},
            "Y2": {"projections": [msr_proj("Sales Amount")]},
        },
        20, 224, 612, 232, 20,
        sort_by_col("date", "YearMonth", "Ascending"),
        hide_labels=True,
    ),
    make_chart(
        p5, "bar_deliv_country", "clusteredBarChart",
        "Delivered Orders by Country",
        {"Category": {"projections": [col_proj("customer", "CountryFull", active=True)]}, "Y": {"projections": [msr_proj("Delivered Orders")]}},
        648, 224, 612, 232, 21,
        sort_by_msr("Delivered Orders", "Descending"),
    ),
    make_chart(
        p5, "col_deliv_cat", "clusteredColumnChart",
        "Delivered Revenue by Product Category",
        {"Category": {"projections": [col_proj("product", "CategoryName", active=True)]}, "Y": {"projections": [msr_proj("Delivered Sales Amount")]}},
        20, 470, 612, 230, 22,
        sort_by_msr("Delivered Sales Amount", "Descending"),
    ),
    make_chart(
        p5, "table_deliv_store", "tableEx",
        "Delivery Performance by Store Country",
        {
            "Values": {
                "projections": [
                    col_proj("store", "CountryName"),
                    msr_proj("Delivered Orders"),
                    msr_proj("Delivered Sales Amount"),
                    msr_proj("Gross Margin %"),
                ]
            }
        },
        648, 470, 612, 230, 23,
        sort_by_msr("Delivered Sales Amount", "Descending"),
    ),
]))

# ==============================================================================
# 5. ZŁOŻENIE PLIKÓW PBIR I PUBLIKACJA DO FABRIC
# ==============================================================================
parts = [
    {"path": "definition.pbir", "payload": base_parts["definition.pbir"], "payloadType": "InlineBase64"},
    {"path": "definition/version.json", "payload": base_parts["definition/version.json"], "payloadType": "InlineBase64"},
    {"path": BASE_THEME_PATH, "payload": base_parts[BASE_THEME_PATH], "payloadType": "InlineBase64"},
    {"path": f"StaticResources/RegisteredResources/{CUSTOM_THEME_FILENAME}", "payload": encode_json(custom_theme), "payloadType": "InlineBase64"},
    {"path": "definition/report.json", "payload": encode_json(report_json), "payloadType": "InlineBase64"},
]

page_order = []
for p_key, p_title, p_visuals in pages_spec:
    p_id = uid(p_key)
    page_order.append(p_id)
    parts.append({
        "path": f"definition/pages/{p_id}/page.json",
        "payload": encode_json({
            "$schema": SCHEMA_PAGE,
            "name": p_id,
            "displayName": p_title,
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        }),
        "payloadType": "InlineBase64",
    })
    for vis in p_visuals:
        parts.append({
            "path": f"definition/pages/{p_id}/visuals/{vis['name']}/visual.json",
            "payload": encode_json(vis),
            "payloadType": "InlineBase64",
        })

parts.append({
    "path": "definition/pages/pages.json",
    "payload": encode_json({"$schema": SCHEMA_PAGES, "pageOrder": page_order, "activePageName": page_order[0]}),
    "payloadType": "InlineBase64",
})

existing = reports_df[reports_df["Name"] == REPORT_NAME]
if existing.empty:
    resp = client.post(
        f"/v1/workspaces/{ws_id}/reports",
        json={"displayName": REPORT_NAME, "description": "Modern 5-page PBIR analytics report", "definition": {"parts": parts}},
        lro_wait=True,
    )
    created = resp.json() if resp.text else {}
    new_id = created.get("id") or fabric.list_reports(workspace=ws_id).loc[lambda d: d["Name"] == REPORT_NAME, "Id"].iloc[0]
    print(f"✅ Utworzono raport '{REPORT_NAME}' (ID: {new_id})")
else:
    new_id = existing["Id"].iloc[0]
    client.post(
        f"/v1/workspaces/{ws_id}/reports/{new_id}/updateDefinition",
        json={"definition": {"parts": parts}},
        lro_wait=True,
    )
    print(f"✅ Zaktualizowano raport '{REPORT_NAME}'!")

print(f"\n🔗 Otwórz raport: https://app.fabric.microsoft.com/groups/{ws_id}/reports/{new_id}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
