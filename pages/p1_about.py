import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px


def tr(de, en):
    return en if st.session_state.language == "English" else de

def render_minimal_energy_mix(df):
    """
    Renders a clean, label-only chart without a title or legend.
    Perfect for embedding in small Streamlit cards or sidebars.
    """
    color_map = {
        "Wind": "#9C90BD",
        "Biomass": "#2E7D32",
        "Solar": "#D97706",
        "Hydro": "#C62828",
    }
    
    if df.empty:
        st.warning("No data available.")
        return None

    if len(df) == 1:
        source = df["energy_source"].iloc[0]
        source_color = color_map.get(source, "#292D2B") # Default to black if not found
        
        fig = go.Figure(
            go.Indicator(
                mode="number",
                value=df["generation_mwh"].iloc[0],
                # Keeps the text identifier but removes the formal 'title' block
                title={"text": str(df["energy_source"].iloc[0]), "font": {"size": 20, "color": source_color}},
                number={'valueformat': ',.0f', 'font': {'color': source_color}}
            )
        )
    else:
        colors = [color_map.get(label, "grey") for label in df["energy_source"]]

        fig = go.Figure(
            go.Pie(
                labels=df["energy_source"],
                values=df["generation_mwh"],
                marker=dict(colors=colors),  # <--- APPLY COLORS HERE
                hole=0.4,
                sort=True,        # Set to True so it orders from largest to smallest
                rotation=85,      # 90 degrees forces the first slice to start at 12 o'clock (North)
                direction='clockwise', # Draws the slices clockwise from the top
                showlegend=False
            )
        )
        fig.update_traces(textinfo="percent+label")

    fig.update_layout(
        showlegend=False,
        margin=dict(t=0, l=0, r=0, b=0),
        height=185,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    return fig

def render_portfolio_map(df):
    if df is None or df.empty:
        return None

    df_plot = df.copy()

    # FIX 1: Create the combined string column BEFORE the px call
    df_plot["hover_title"] = df_plot["company_name"] + " | " + df_plot["city"]

    # KPI View (Single Row)
    if len(df_plot) == 1:
        row = df_plot.iloc[0]
        fig = go.Figure(
            go.Indicator(
                mode="number",
                value=float(row["total_generation_capacity_mw"]),
                title={"text": f"{row['hover_title']}<br>{row['energy_source_name']}"}
            )
        )
    
    # Map View (Multiple Rows)
    else:
        color_map = {
            "Wind": "#9C90BD",
            "Biomass": "#2E7D32",
            "Solar": "#D97706",
            "Hydro": "#C62828",
        }

        # FIX 2: Use "total_generation_capacity_mw" (exactly as in beispiel1.csv)
        fig = px.scatter_map(
            df_plot,
            lat="latitude",
            lon="longitude",
            color="energy_source_name",
            color_discrete_map=color_map,
            size="total_generation_capacity_mw", 
            size_max=40,
            zoom=5,
            height=700,
            #map_style="carto-positron",
            hover_name="hover_title",  # Use the column we created above
            hover_data={
                "tso_region": True,
                "total_generation_capacity_mw": ":.2f",
                "asset_count": True,
                "latitude": False,
                "longitude": False,
                "hover_title": False,
                "energy_source_name": True
            },
            labels={
                "energy_source_name": "Energy Source",
                "total_generation_capacity_mw": "Capacity (MW)",
                "asset_count": "Assets",
                "tso_region": "TSO Region",
            },
        )

    fig.update_layout(
        margin=dict(t=0, l=0, r=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        map_style="carto-positron"
    )

    return fig

def create_energy_source_breakdown_plot(df: pd.DataFrame):
    """
    Generates a breakdown plot comparing YoY growth (MWh and %) across different energy sources.
    Uses bars for individual sources and a line for the 'Total Renewables' baseline.
    """
    if df.empty:
        return go.Figure().update_layout(title="No data available")

    # Ensure consistent ordering (Month then Source)
    df = df.sort_values(["month", "energy_source_name"])

    # CASE 1: Single row (KPI Card)
    if len(df) == 1:
        row = df.iloc[0]
        fig = go.Figure(
            go.Indicator(
                mode="number",
                value=row["yoy_growth_mwh"],
                title={"text": f'{row["energy_source_name"]} - YoY Growth MWh'},
            )
        )
        fig.update_layout(height=400)

    # CASE 2: Multi-row (Breakdown Plot)
    else:
        colors = {
            "Wind": "#9C90BD",
            "Biomass": "#2E7D32",
            "Solar": "#D97706",
            "Hydro": "#C62828",
            "Total Renewables": "#292D2B",
        }
        
        # List of sources to iterate over for bars
        sources = ["Wind", "Biomass", "Solar", "Hydro"]

        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.08,
            subplot_titles=("YoY Growth MWh", "YoY Growth %"),
        )

        # 1. Add Bars for individual sources
        for source in sources:
            d = df[df["energy_source_name"] == source]
            if not d.empty:
                # Row 1: Absolute Growth
                fig.add_trace(
                    go.Bar(
                        x=d["month"],
                        y=d["yoy_growth_mwh"],
                        name=source,
                        marker_color=colors.get(source, "lightgrey"),
                        legendgroup=source,
                        showlegend=True,
                    ),
                    row=1, col=1,
                )
                # Row 2: Percentage Growth
                fig.add_trace(
                    go.Bar(
                        x=d["month"],
                        y=d["yoy_growth_pct"],
                        name=source,
                        marker_color=colors.get(source, "lightgrey"),
                        legendgroup=source,
                        showlegend=False,
                    ),
                    row=2, col=1,
                )

        # 2. Add 'Total Renewables' as a trendline on both subplots
        d_total = df[df["energy_source_name"] == "Total Renewables"]
        if not d_total.empty:
            # Trendline Row 1
            fig.add_trace(
                go.Scatter(
                    x=d_total["month"],
                    y=d_total["yoy_growth_mwh"],
                    name="Total Renewables",
                    mode="lines+markers",
                    line=dict(color=colors["Total Renewables"], width=3),
                    legendgroup="Total Renewables",
                    showlegend=True,
                ),
                row=1, col=1,
            )
            # Trendline Row 2
            fig.add_trace(
                go.Scatter(
                    x=d_total["month"],
                    y=d_total["yoy_growth_pct"],
                    name="Total Renewables",
                    mode="lines+markers",
                    line=dict(color=colors["Total Renewables"], width=3),
                    legendgroup="Total Renewables",
                    showlegend=False,
                ),
                row=2, col=1,
            )

        # Layout & Axis Formatting
        fig.update_layout(
            barmode="group",
            template="plotly_white",
            height=800,
            legend=dict(title="Energy Source"),
            margin=dict(t=80, l=60, r=30, b=50),
            hovermode="x unified"
        )

        fig.update_xaxes(title_text="Month", row=2, col=1, dtick=1)
        fig.update_yaxes(title_text="MWh", row=1, col=1)
        fig.update_yaxes(title_text="Growth %", row=2, col=1)

    return fig

def create_monthly_metrics_plot(df: pd.DataFrame) -> go.Figure:
    """Generates a multi-row performance plot comparing monthly YoY trends

    for MWh growth, installed capacity variance, and wind power density.
    Uses an indicator card fallback for single-month queries.
    """
    # Defensive Check: Handle empty inputs safely
    if df.empty:
        return go.Figure().update_layout(title="No data available")

    # Ensure consistent chronological ordering
    df = df.sort_values("month")

    # CASE 1: Single row (KPI Card Fallback)
    if len(df) == 1:
        row = df.iloc[0]
        fig = go.Figure(
            go.Indicator(
                mode="number+delta",
                value=row["yoy_growth_mwh"],
                title={"text": "Monthly Performance Baseline - YoY Growth MWh"},
            )
        )
        fig.update_layout(height=400, template="plotly_white")

    # CASE 2: Multi-row (Full Landing Page Visualization)
    else:
        # --- Original Code Layout Starts Here ---
        fig = make_subplots(
            rows=3,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.08,
            subplot_titles=[
                "YoY Growth (MWh)",
                "YoY Difference in Installed Capacity (MW)",
                "YoY Difference in Avg Wind Power Density (W/m²)",
            ],
        )

        fig.add_trace(
            go.Scatter(
                x=df["month"],
                y=df["yoy_growth_mwh"],
                mode="lines+markers",
                name="YoY Growth (MWh)",
            ),
            row=1,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=df["month"],
                y=df["yoy_diff_installed_capacity_mw"],
                mode="lines+markers",
                name="YoY Difference in Installed Capacity (MW)",
            ),
            row=2,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=df["month"],
                y=df["yoy_diff_avg_wind_power_density_w_per_m2"],
                mode="lines+markers",
                name="YoY Difference in Avg Wind Power Density (W/m²)",
            ),
            row=3,
            col=1,
        )

        fig.update_layout(
            title="Monthly Results",
            height=900,
            showlegend=False,
            template="plotly_white",  # Keeps it modern and matched to your style
            hovermode="x unified",
        )

        fig.update_xaxes(title_text="Month", row=3, col=1)
        fig.update_yaxes(title_text="MWh", row=1, col=1)
        fig.update_yaxes(title_text="MW", row=2, col=1)
        fig.update_yaxes(title_text="W/m²", row=3, col=1)
        # --- Original Code Layout Ends Here ---

    return fig



# --------------------------------------------------
# Header
# --------------------------------------------------
st.markdown(
    tr(
        '<div class="portfolio-kicker">Masterarbeit · Research Project</div>',
        '<div class="portfolio-kicker">Master’s Thesis · Research Project</div>'
    ),
    unsafe_allow_html=True
)

st.title(tr(
    "Natürlichsprachliche Datenbankschnittstelle auf Basis von RAG",
    "RAG-based Natural Language Interface to Databases"
))

st.caption(tr(
    "Konzeption, Implementierung und Evaluation eines Forschungsprototyps im Rahmen einer Masterarbeit.",
    "Design, implementation and evaluation of a research prototype developed as part of a master's thesis."
))

col1, col2 = st.columns([1.4, 1])

with col1:
    st.markdown(tr(
"""
Im Rahmen meiner Masterarbeit entwickelte ich einen Prototyp für eine **natürlichsprachliche
Datenbankschnittstelle (Natural Language Interface to Databases, NLIDB)**.
Ziel der Arbeit war es, relationale Datenbanken mithilfe **natürlicher Sprache**
zu befragen und zu analysieren, ohne SQL-Kenntnisse vorauszusetzen.
""",
"""
As part of my master's thesis, I developed a prototype for a **Natural Language
Interface to Databases (NLIDB)**.
The objective was to enable users to query and analyse relational databases
using **natural language**, without requiring prior knowledge of SQL.
"""
    ))

    st.markdown(tr(
"""
Der entwickelte Prototyp basiert auf einer **Retrieval-Augmented-Generation-Architektur (RAG)**,
bei der ein **kompaktes Sprachmodell (Small Language Model, SLM)** durch anfragerelevante *Datenbankschemata*, *SQL-Beispiele* und *Kontextinformationen* unterstützt wird.
Dies ermöglicht eine präzisere SQL-Generierung sowie die anschließende Datenzusammenfassung und Visualisierung.
""",
"""
The prototype is based on a **Retrieval-Augmented Generation (RAG) architecture**,
in which a **Small Language Model (SLM)** is supported by relevant *database schemas*, *SQL examples* and *contextual information*.
This enables more accurate SQL generation, followed by data summarisation and visualisation.
"""
    ))

with col2:
    with st.container(border=True, key="portfolio_example"):
        st.markdown(tr("**Beispielanfrage**", "**Example Query**"))
        st.markdown("„Provide a breakdown of the renewable energy mix for 2025 with a donut chart.“")
        df_step0 = pd.read_csv("assets/df_step0.csv", index_col=0)
        fig = render_minimal_energy_mix(df_step0)
        if fig:
            st.plotly_chart(fig, use_container_width=True, theme=None, key="mix_chart")

st.markdown(tr(
"""
Im Verlauf der Entwicklung entstanden drei aufeinander aufbauende Systemstufen:  
- **Query-System** - Generiert SQL-Abfragen aus natürlichen Fragen  
- **Dialog-System** - Unterstützt mehrstufige Anfragen unter Einbezug des Gesprächskontexts  
- **Assistance-System** - Erweitert die Funktionalität um Exploration, Interpretation und Analyse der Daten  

Gemeinsam verdeutlichen diese Stufen, wie sich auf Basis moderner Sprachmodelle schrittweise ein interaktives Analysewerkzeug entwickeln lässt.
""",
"""
During development, three progressively extended system stages were implemented:  
- **Query System** - Generates SQL queries from natural language questions  
- **Dialogue System** - Supports multi-turn queries by incorporating conversational context  
- **Assistance System** - Extends functionality to support data exploration, interpretation and analysis  

Together, these stages illustrate how modern language models can serve as the foundation for the incremental development of an interactive analytical tool.
"""
))

st.info(tr(
"""ℹ️ **Hinweis**:   
Nach Abschluss der Masterarbeit wird die für den Betrieb des
Forschungsprototyps erforderliche Cloud-Infrastruktur nicht
mehr dauerhaft betrieben. Die interaktive Anwendung steht
daher nicht mehr zur Verfügung. Die vorliegende Projektseite
dokumentiert lediglich die Systemarchitektur, die Evaluationsergebnisse
sowie ausgewählte Anwendungsbeispiele.
""",
"""ℹ️ **Note**:   
Following the completion of the master's thesis, the cloud infrastructure
required to operate the research prototype is no longer maintained.
The interactive application is therefore no longer available.
This project presentation documents the system architecture,
evaluation results and selected analytical examples.
"""
))

st.divider()


# --------------------------------------------------
# Vision & Strategischer Mehrwert
# --------------------------------------------------
with st.expander("Vision"):
    st.markdown(tr(
"""
Klassische Reporting-Strukturen stoßen zunehmend an ihre Grenzen: Fachabteilungen benötigen häufig **spontane Ad-hoc-Analysen**, verfügen jedoch meist nur über **vordefinierte Dashboards**. Viele Fragen bleiben dadurch zunächst unbeantwortet oder erfordern zusätzlichen Abstimmungsaufwand, bevor sie in bestehende Reports integriert werden.

Der Prototyp adressiert diese Herausforderungen und verfolgt dabei drei zentrale Ziele:  
- **Schnellere Erkenntnisgewinnung:** Während Data-Pipelines implementiert werden, können Fachbereiche ihre Daten in natürlicher Sprache untersuchen und erste Insights erhalten.  
- **Verbesserte Kommunikation:** Konkrete Abfragen und Ergebnisse helfen dabei, fachliche Anforderungen präziser zu formulieren und Missverständnisse zu reduzieren.  
- **Besseres Verständnis der Datenbasis:** Durch die direkte Interaktion mit der Datenbank können Nutzende Tabellen, Beziehungen und verfügbare Informationen schneller nachvollziehen.
""",
"""
Traditional reporting structures are increasingly reaching their limits: business departments frequently require **ad hoc analyses**, yet often rely on **predefined dashboards**. Many questions therefore remain unanswered initially or require additional coordination before they can be incorporated into existing reports.

The prototype addresses these challenges through three central objectives:  
- **Faster discovery of insights:** While data pipelines are being implemented, business departments can explore their data using natural language and obtain initial insights.  
- **Improved communication:** Concrete queries and results help articulate business requirements more precisely and reduce misunderstandings.  
- **Better understanding of the underlying data:** Direct interaction with the database allows users to understand tables, relationships and available information more quickly.
"""
    ))

    st.info(tr(
"""🎯 **Kernidee:**  
Das System ersetzt keine Dashboards oder Reports. Es ergänzt sie um eine **flexible Explorationsebene**, die die Lücke zwischen **Rohdaten und finalem Reporting** schließt und die agile Entwicklung im Datenökosystem unterstützt.
""",
"""🎯 **Core Idea:**  
The system does not replace dashboards or reports. It complements them with a **flexible exploration layer** that bridges the gap between **raw data and final reporting**, supporting agile development within the data ecosystem.
"""
    ))



# --------------------------------------------------
# System Overview
# --------------------------------------------------
with st.expander("System Overview"):
    st.markdown(tr(
"""
Der Prototyp basiert auf einer modularen **RAG-Architektur** mit **dialogischer Erweiterung** sowie **interaktiven Funktionen**.
""",
"""
The prototype is based on a modular **RAG architecture** with **conversational extensions** and **interactive functionality**.
"""
    ))

    st.image('assets/Architektur.png')
    st.divider()

    st.markdown(tr(
"""
🔧 **Technologiestack**:
- **Frontend - Streamlit**  
  (leichtgewichtiges Python-Framework zur Umsetzung einer schlanken Präsentationsschicht mit zustandsbasierter Interaktion ohne API- oder Routing-Komplexität)
- **Orchestrierung - Vanna-Framework**  
  (Python-native Orchestrierungsschicht mit task-spezifischer Abstraktion für Text-to-SQL, erweitertem RAG-Ansatz sowie anpassbaren Kernkomponenten)
- **Sprachmodell – GPT-5.4 mini / GPT-4o mini**  
  (kompakte Sprachmodelle mit erweiterten Kontextfenstern sowie ausgeprägter Struktur- und Coding-Kompetenzen innerhalb ihrer Größenklassen für eine effiziente Text-to-SQL-Generierung)
- **Vektordatenbank - Qdrant**  
  (Vektorindex mit erweiterbaren Metadaten („Payload“) sowie der Möglichkeit zur Kombination semantischer und filterbasierter Selektion („Hybrid Search“))
- **Relationale Datenbank – DuckDB**  
  (serverlose analytische Datenbank zur Ausführung generierter SQL-Abfragen sowie zur Unterstützung erweiterter Analysefunktionen wie Aggregationen, Window-Analysen und Korrelationen)
""",
"""
🔧 **Technology Stack**:
- **Frontend - Streamlit**  
  (lightweight Python framework for implementing a streamlined presentation layer with state-based interaction, without API or routing complexity)
- **Orchestration - Vanna Framework**  
  (Python-native orchestration layer with task-specific abstractions for Text-to-SQL, an extended RAG approach and customisable core components)
- **Language Model – GPT-5.4 mini / GPT-4o mini**  
  (compact language models with extended context windows and strong structural reasoning and coding capabilities within their respective size classes, enabling efficient Text-to-SQL generation)
- **Vector Database - Qdrant**  
  (vector index with extensible metadata, referred to as payload, and support for combining semantic retrieval with metadata-based filtering)
- **Relational Database – DuckDB**  
  (serverless analytical database for executing generated SQL queries and supporting advanced analytical operations such as aggregations, window functions and correlations)
"""
    ))


# --------------------------------------------------
# Functionality
# --------------------------------------------------
with st.expander("System Functionality"):
    st.markdown(tr(
"""
Das System wurde in drei Entwicklungsstufen konzipiert, die jeweils unterschiedliche Aspekte von NLIDB-Interaktion adressieren: **Generierung, Kontextualisierung und Unterstützung**.
""",
"""
The system was designed in three development stages, each addressing different aspects of NLIDB interaction: **Generation, Contextualisation and Assistance**.
"""
    ))

    lay1, lay2, lay3 = st.tabs(["Generation", "Contextualisation", "Assistance"])

    with lay1:
        st.markdown(tr(
"""
#### **Query-System**
*Modulare, strukturorientierte Text-to-SQL-Pipeline*

1. Die natürlichsprachliche Anfrage wird interpretiert und mittels einer auf GPT-5.4 mini / GPT-4o mini ausgerichteten Prompt-Strategie in eine **vorläufige SQL-Abfrage** überführt.
2. Aus dieser wird ein **SQL-Skelett** extrahiert, um **Question-SQL-Beispiele** zunächst semantisch zu selektieren und anschließend strukturbasiert zu reranken.
3. **Tabellenreferenzen** der vorläufigen SQL-Abfrage werden extrahiert, um das dem SLM zu übergebende Schema dynamisch zu reduzieren.
4. Auf Basis der ausgewählten Beispiele und des reduzierten Schemas wird eine **finale SQL-Abfrage** generiert, ausgeführt und bei Fehlern datenbankgestützt reaktiv revidiert.
""",
"""
#### **Query System**
*Modular, structure-oriented Text-to-SQL pipeline*

1. The natural language query is interpreted and transformed into a **preliminary SQL query** using a prompting strategy tailored to GPT-5.4 mini / GPT-4o mini.
2. An **SQL skeleton** is extracted from this query to initially retrieve **Question-SQL examples** based on semantic similarity and subsequently rerank them based on structural similarity.
3. **Table references** are extracted from the preliminary SQL query to dynamically reduce the database schema provided to the SLM.
4. Based on the selected examples and the reduced schema, a **final SQL query** is generated, executed and reactively revised using database feedback if errors occur.
"""
        ))

        st.info(tr(
"""🎯 **Kernidee:**  
Robuste Text-to-SQL-Generierung erfordert neben **semantischer** Ähnlichkeit auch **strukturelle** Vergleichbarkeit von SQL-Mustern.
""",
"""🎯 **Core Idea:**  
Robust Text-to-SQL generation requires both **semantic similarity** and **structural comparability** of SQL patterns.
"""
        ))

    with lay2:
        st.markdown(tr(
"""
#### **Dialog-System**
*Erweiterung der Text-to-SQL-Pipeline um eine strukturierte Kontexthistorie*

- Mehrstufige Interaktionen werden durch die **Speicherung des Gesprächsverlaufs** in Form strukturierter Dialogue-Turns unterstützt.
- **Kürzlich vergangene Dialogue-Turns** werden als zusätzlicher Bestandteil in die SQL-Generierung integriert.
- Tabellenergebnisse werden in kompakter Form (**Data-Summary**) repräsentiert, um den Fokus des SLMs auf relevante Informationen zu erhalten.
- Die **Nutzung der Kontexthistorie** variiert je nach Verarbeitungsschritt innerhalb der Pipeline, um Redundanz und Fehlinterpretationen zu vermeiden.
""",
"""
#### **Dialogue System**
*Extension of the Text-to-SQL pipeline through a structured context history*

- Multi-turn interactions are supported by **storing the conversation history** in the form of structured dialogue turns.
- **Recent dialogue turns** are incorporated as an additional input into SQL generation.
- Tabular results are represented in a compact form (**Data Summary**) to maintain the SLM's focus on relevant information.
- The **use of conversation history** varies across processing stages within the pipeline to avoid redundancy and misinterpretation.
"""
        ))

        st.info(tr(
"""🎯 **Kernidee:**  
Dialogfähigkeit entsteht durch die **kontrollierte Integration** des Gesprächsverlaufs in die bestehende RAG-Architektur.
""",
"""🎯 **Core Idea:**  
Conversational capabilities are achieved through the **controlled integration** of conversation history into the existing RAG architecture.
"""
        ))

    with lay3:
        st.markdown(tr(
"""
#### **Assistance-System**
*Erweiterung um interaktive Analyse- und Unterstützungsfunktionen*

- Jede Anfrage wird mit einer **Systeminterpretation** eingeleitet und durch **alternative Fragestellungen** ergänzt.
- Kontextbasierte **Fragevorschläge** unterstützen eine explorative Datenanalyse.
- Eine integrierte Datenbankansicht mit **dynamischem ER-Diagramm sowie Tabellenvorschauen** ermöglicht strukturelle Orientierung.
- Tabellenergebnisse können **automatisch visualisiert** und **gezielt angepasst** werden.
- Generierte SQL-Abfragen lassen sich **strukturiert erläutern**.
""",
"""
#### **Assistance System**
*Extension through interactive analytical and assistance features*

- Each query is introduced by a **system interpretation** and supplemented with **alternative questions**.
- Context-based **question suggestions** support exploratory data analysis.
- An integrated database view with a **dynamic ER diagram and table previews** helps users understand the underlying database structure.
- Tabular results can be **automatically visualised** and **selectively customised**.
- Generated SQL queries can be accompanied by **structured explanations**.
"""
        ))

        st.info(tr(
"""🎯 **Kernidee:**  
Das System erweitert die Text-to-SQL-Generierung um **erklärende, explorative und interaktive Funktionen** zur strukturierten Datenanalyse.
""",
"""🎯 **Core Idea:**  
The system extends Text-to-SQL generation with **explanatory, exploratory and interactive features** for structured data analysis.
"""
        ))



# --------------------------------------------------
# Case Study
# --------------------------------------------------
with st.expander("Evaluation & Case Study"):
    st.markdown(tr(
"""
Zur Überprüfung der **technischen Leistungsfähigkeit** und **praktischen Wirksamkeit** wurde das System sowohl benchmarkbasiert als auch in einem realitätsnahen Anwendungsszenario evaluiert.
""",
"""
To assess its **technical performance** and **practical effectiveness**, the system was evaluated using both established benchmarks and a realistic application scenario.
"""
    ))

    eval1, eval2 = st.tabs(["Technical", "Practical"])

    with eval1:
        st.markdown(tr(
"""
#### **Evaluation**
Technische Validierung der Systemarchitektur anhand **etablierter Benchmarks** (Spider & SParC)

- Vergleich mit (1) der **Standardimplementierung des Vanna-Frameworks** und (2) in externen Studien veröffentlichten **ChatGPT-Ergebnissen**
- **Einheitliche Neubewertung aller Systeme** auf identischer Bewertungsbasis zur Sicherstellung konsistenter Vergleichbarkeit
- **Single-Turn Szenario** (Spider): 77,3 % Execution Accuracy  
    → Standardimplementierung: 71,9 % | ChatGPT: 68,4 %
- **Multi-Turn Szenario** (SParC): 64,7 % Execution Accuracy  
    → Standardimplementierung: 40,3 % | ChatGPT: 60,7 %
- **Turn-basierte Auswertung** des Dialogverlaufs zeigt einen geringeren Performance-Verlust im Vergleich zur Standardimplementierung und zu ChatGPT.
""",
"""
#### **Evaluation**
Technical validation of the system architecture using **established benchmarks** (Spider & SParC)

- Comparison with (1) the **standard implementation of the Vanna framework** and (2) **ChatGPT results** published in external studies
- **Consistent re-evaluation of all systems** using identical evaluation criteria to ensure comparability
- **Single-turn scenario** (Spider): 77.3% Execution Accuracy  
    → Standard implementation: 71.9% | ChatGPT: 68.4%
- **Multi-turn scenario** (SParC): 64.7% Execution Accuracy  
    → Standard implementation: 40.3% | ChatGPT: 60.7%
- **Turn-level evaluation** of the conversation history reveals a smaller decline in performance compared with the standard implementation and ChatGPT.
"""
        ))

        st.info(tr(
"""🎯 **Kernergebnis:**  
Die umgesetzten Architekturentscheidungen liefern **messbare Verbesserungen**, insbesondere im mehrstufigen Szenario.
""",
"""🎯 **Key Finding:**  
The implemented architectural decisions deliver **measurable improvements**, particularly in the multi-turn scenario.
"""
        ))

    with eval2:
        st.markdown(tr(
"""
#### **Fallstudie**
Praktische Evaluation mit **echten Nutzenden** in einem **realitätsnahen Anwendungsszenario**

**Setting**
- **18 Teilnehmende** mit unterschiedlicher SQL-Vorerfahrung und beruflichem Hintergrund
- **Vorstrukturierte Analyseaufgaben** sowie **freie Exploration** auf einer relationalen Beispieldatenbank (Chinook)
- Vergleich der drei Systemstufen hinsichtlich wahrgenommener  
a) **Nützlichkeit**, b) **Benutzerfreundlichkeit** sowie c) **Konversations- und Informationsqualität**
- Erfassung **qualitativer Rückmeldungen** zu  
i) Stärken, ii) Schwächen und iii) gewünschten Erweiterungen

**Zentrale Beobachtungen**
- Das **Dialog-System** erhielt die höchsten Bewertungen in allen drei Wahrnehmungskriterien und wurde insgesamt als **übersichtlicher** wahrgenommen.
- Das **Assistance-System** erzielte die **beste objektive Aufgabenleistung**, wurde jedoch teilweise als informationsintensiver beschrieben.
- **Mehrstufige Dialogführung** reduzierte kognitive Belastung und **verbesserte die Orientierung** im Analyseprozess.
- **Erweiterte Assistenzfunktionen** wurden von **technisch-versierten** Teilnehmenden **geschätzt**, erzeugten jedoch bei einigen **SQL-Unerfahrenen** zusätzliche **Komplexität**.
- Einzelne Teilnehmende wünschten sich eine **Steuerung der Informationsdichte** sowie eine **explizite Sprachauswahl**  
    → **Umsetzung im Prototyp:** konfigurierbare Interpretation / Alternativen sowie Sprachfestlegung (DE / EN)
""",
"""
#### **Case Study**
Practical evaluation with **actual users** in a **realistic application scenario**

**Setting**
- **18 participants** with varying levels of SQL experience and different professional backgrounds
- **Predefined analytical tasks** and **free exploration** using a sample relational database (Chinook)
- Comparison of the three system stages in terms of perceived  
a) **usefulness**, b) **ease of use**, and c) **conversational and information quality**
- Collection of **qualitative feedback** on  
i) strengths, ii) weaknesses, and iii) desired extensions

**Key Observations**
- The **Dialogue System** received the highest ratings across all three perception criteria and was generally perceived as **easier to navigate**.
- The **Assistance System** achieved the **highest objective task performance**, although some participants described it as more information-intensive.
- **Multi-turn interactions** reduced cognitive load and **improved orientation** throughout the analytical process.
- **Advanced assistance features** were **appreciated by technically experienced participants**, but introduced additional **complexity** for some users without prior SQL experience.
- Some participants requested greater **control over information density** and an **explicit language selection**  
    → **Implemented in the prototype:** configurable interpretations and alternative questions, as well as language selection (DE / EN)
"""
        ))

        st.info(tr(
"""🎯 **Kernergebnis:**  
Mehrstufige **Kontextintegration** unterstützt insbesondere **SQL-Unerfahrene**, während erweiterte **Assistenzfunktionen** gezielt Mehrwert für **erfahrenere Nutzende** bieten. Eine adaptive Steuerung der Informationsdichte und Sprachwahl ermöglicht die gezielte **Anpassung an unterschiedliche Nutzenden-Typen**.
""",
"""🎯 **Key Finding:**  
Multi-turn **context integration** particularly supports **users without prior SQL experience**, while advanced **assistance features** provide additional value for **more experienced users**. Adaptive control over information density and language selection enables the system to be **tailored to different user groups**.
"""
        ))

        

# --------------------------------------------------
# Roadmap & Enterprise-Readiness
# --------------------------------------------------
with st.expander("Limitations & Future Directions"):
    st.markdown(tr(
"""
Der aktuelle Prototyp verdeutlicht bereits das Potenzial natürlichsprachlicher Datenanalyse. Für einen **produktiven Einsatz** im Unternehmenskontext bestehen jedoch **noch mehrere Limitationen**, die durch **gezielte Weiterentwicklungen** adressiert werden können.
""",
"""
The current prototype demonstrates the potential of natural language data analysis. However, **several limitations remain** regarding its **production use** in an enterprise environment, which could be addressed through **targeted extensions**.
"""
    ))

    st.divider()

    # Punkt 1: Integration & Self-Service
    st.markdown(tr(
        "#### **Erweiterte Datenanbindung (Self-Service)**",
        "#### **Extended Data Integration (Self-Service)**"
    ))

    st.markdown(tr(
"""
**Limitation:**  
In der im Rahmen der Masterarbeit entwickelten Version können **nur bereits integrierte Datenbanken** analysiert werden. Neue Datenquellen müssen zunächst technisch angebunden werden, bevor sie mit dem System genutzt werden können.

**Mögliche Erweiterung:**  
- Uploads von **CSV-Exporten** anderer relationaler Datenbanken  
- automatische Vorhersage von **Primär- und Fremdschlüsseln**  
- Generierung einer **DuckDB-Instanz** aus hochgeladenen CSV-Dateien  
- automatische Erstellung eines **ER-Diagramms** zur strukturellen Orientierung  
""",
"""
**Limitation:**  
The version developed as part of the master's thesis can only analyse **previously integrated databases**. New data sources must first be technically integrated before they can be used with the system.

**Potential Extension:**  
- Uploading **CSV exports** from other relational databases  
- Automatic prediction of **primary and foreign keys**  
- Generation of a **DuckDB instance** from uploaded CSV files  
- Automatic generation of an **ER diagram** to help users understand the database structure  
"""
    ))

    st.divider()

    # Punkt 2: Datenkomplexität
    st.markdown(tr(
        "#### **Skalierung der Knowledge-Base**",
        "#### **Scaling the Knowledge Base**"
    ))

    st.markdown(tr(
"""
**Limitation:**  
Die Entwicklung und Optimierung des Systems basiert derzeit auf den **Spider- und SParC-Datensätzen**. Diese bilden zwar typische Text-to-SQL-Probleme ab, repräsentieren jedoch nur begrenzt die Komplexität realer Unternehmensdaten.

**Mögliche Erweiterung:**
- **Integration moderner Benchmarks** wie BIRD und Spider 2.0, um komplexere SQL-Strukturen, größere Schemata und realistischere Fragestellungen abzubilden  
- **Erweiterung um domänenspezifische Beispiele**, etwa organisationsinterne Frage-SQL-Paare, um die Wissensbasis stärker an reale Analyseanforderungen anzupassen  
- **Einführung von Workspaces**, ähnlich dem Konzept von Uber QueryGPT, um Wissen und Beispiele thematisch nach Datenbereichen zu strukturieren
""",
"""
**Limitation:**  
The development and optimisation of the system are currently based on the **Spider and SParC datasets**. Although these cover typical Text-to-SQL problems, they only partially represent the complexity of real-world enterprise data.

**Potential Extension:**
- **Integration of modern benchmarks** such as BIRD and Spider 2.0 to cover more complex SQL structures, larger schemas and more realistic analytical questions  
- **Incorporation of domain-specific examples**, such as organisation-specific Question-SQL pairs, to better align the knowledge base with actual analytical requirements  
- **Introduction of workspaces**, similar to Uber's QueryGPT concept, to organise knowledge and examples by data domain
"""
    ))

    st.divider()

    # Punkt 2.5: Ansatzverständnis
    st.markdown(tr(
        "#### **Schemaverständnis bei Join-Operationen**",
        "#### **Schema Understanding in Join Operations**"
    ))

    st.markdown(tr(
"""
**Limitation:**  
Die SQL-Generierung basiert auf Tabellen- und Spaltenstrukturen, berücksichtigt jedoch nicht explizit den **Modellierungsansatz** (z.B. Sternschema, Data Vault, etc.). Dadurch können bei komplexeren Schemata ungeeignete **Join-Bedingungen** entstehen, da ansatzabhängige **Best-Practices** nicht korrekt eingehalten werden, was zu redundanten Ergebnissen oder verfälschten **Aggregationen** führen kann.

**Mögliche Erweiterung:**  
- **Automatische Klassifikation** des Modellierungsansatzes bei der Quelleneinbindung  
- **Einschränkung und Steuerung** von Join-Pfaden basierend auf Schlüsselbeziehungen und dem Modellierungsansatz  
- Nutzung **zusätzlicher Metadaten** zur Unterstützung der Abfragegenerierung
""",
"""
**Limitation:**  
SQL generation is based on table and column structures but does not explicitly consider the underlying **data modelling approach** (e.g. star schema or Data Vault). In more complex schemas, this may result in inappropriate **join conditions** because modelling-specific **best practices** are not properly followed, potentially leading to redundant results or incorrect **aggregations**.

**Potential Extension:**  
- **Automatic classification** of the data modelling approach during source integration  
- **Restriction and guidance** of join paths based on key relationships and the underlying modelling approach  
- Use of **additional metadata** to support query generation
"""
    ))

    st.divider()

    # Punkt 3: Modellkapazität
    st.markdown(tr(
        "#### **Sprachmodellkapazität**",
        "#### **Language Model Capacity**"
    ))

    st.markdown(tr(
"""
**Limitation:**  
Die aktuelle Implementierung basiert auf **GPT-5.4 mini / GPT-4o mini**, die zu vergleichsweisen kompakten und kosteneffizienten Sprachmodellen zählen. Bei komplexeren Datenbankschemata oder anspruchsvolleren SQL-Strukturen kann die Generierung dadurch teilweise an Stabilität verlieren.

**Mögliche Erweiterung:**  
Eine mögliche Weiterentwicklung besteht darin, die bestehende Systemarchitektur auch mit **leistungsfähigeren oder kontextstärkeren Sprachmodellen** zu evaluieren. Dadurch ließe sich untersuchen, inwieweit höhere Modellkapazität die SQL-Generierung bei komplexeren Datenstrukturen verbessert und wie sich dies auf die implementierten RAG-Mechanismen auswirkt.
""",
"""
**Limitation:**  
The current implementation is based on **GPT-5.4 mini / GPT-4o mini**, which are relatively compact and cost-efficient language models. As a result, generation may become less reliable when dealing with more complex database schemas or demanding SQL structures.

**Potential Extension:**  
One possible direction is to evaluate the existing system architecture using **more capable language models or models with larger context windows**. This would help determine to what extent greater model capacity improves SQL generation for complex data structures and how it affects the implemented RAG mechanisms.
"""
    ))

    st.divider()

    # Punkt 4: Validierung
    st.markdown(tr(
        "#### **Evaluation & Nutzungsstudien**",
        "#### **Evaluation & User Studies**"
    ))

    st.markdown(tr(
"""
**Limitation:**  
Die praktische Evaluation des Prototyps basiert auf einer explorativen Fallstudie mit **begrenzter Stichprobengröße** sowie einer **relativ kleinen Anzahl vorstrukturierter Analyseaufgaben**. Dadurch lassen sich erste Nutzungsmuster und Unterschiede zwischen den Systemstufen beobachten, jedoch nur eingeschränkt verallgemeinern.

**Mögliche Erweiterung:**  
Zukünftige Untersuchungen könnten die Systemvalidierung durch **größere Stichproben**, **standardisierte Aufgabenformate** sowie **längere Nutzungszeiträume** erweitern. Ergänzend wären **Real-World-Szenarien mit komplexeren Datenstrukturen** denkbar, um das Verhalten des Systems unter realistischen Analysebedingungen weiter zu untersuchen.
""",
"""
**Limitation:**  
The practical evaluation of the prototype is based on an exploratory case study with a **limited sample size** and a **relatively small number of predefined analytical tasks**. While this allows initial usage patterns and differences between system stages to be identified, the findings can only be generalised to a limited extent.

**Potential Extension:**  
Future studies could extend system validation through **larger sample sizes**, **standardised task formats** and **longer usage periods**. Additionally, **real-world scenarios involving more complex data structures** could help further investigate system behaviour under realistic analytical conditions.
"""
    ))

    st.divider()

    # Punkt 5: Governance & Betrieb
    st.markdown(tr(
        "#### **Produktivsetzung & Systeminfrastruktur**",
        "#### **Production Deployment & System Infrastructure**"
    ))

    st.markdown(tr(
"""
**Limitation:**  
Das System wurde als **Forschungsprototyp** entwickelt und ist derzeit als Einzelinstanz konzipiert. Aspekte wie Mehrnutzerbetrieb, Zugriffskontrollen oder organisatorische Governance-Mechanismen wurden im Rahmen der Implementierung nicht vollständig berücksichtigt.

**Mögliche Erweiterung:**  
Für einen produktiven Einsatz wären **zusätzliche Infrastruktur- und Governance-Komponenten** erforderlich, darunter beispielsweise:  
- rollenbasierte Zugriffskontrolle und Mandantenfähigkeit  
- Mechanismen zur Datenisolierung und Zugriffsbeschränkung  
- Monitoring und Logging generierter Abfragen  
- Unterstützung für parallele Mehrnutzeranfragen
""",
"""
**Limitation:**  
The system was developed as a **research prototype** and is currently designed as a single instance. Aspects such as multi-user operation, access controls and organisational governance mechanisms were not fully addressed during implementation.

**Potential Extension:**  
Production deployment would require **additional infrastructure and governance components**, including:  
- Role-based access control and multi-tenancy  
- Mechanisms for data isolation and access restrictions  
- Monitoring and logging of generated queries  
- Support for concurrent requests from multiple users
"""
    ))



#---------------------------------------------------
# Electricity & Climate Mart
#---------------------------------------------------
with st.expander("Demonstration Dataset: Renewables-Climate Mart", expanded=True):
    st.markdown(tr(
"""
Zur Demonstration des NLIDB wurde ein **Data Mart** entwickelt, der die Stromerzeugung des erneuerbaren Energieportfolios eines deutschen Energieversorgers modelliert.
Die Datenbasis vereint öffentlich verfügbare Informationen aus drei Quellen:

- **Marktstammdatenregister (MaStR)** – Anlagenstammdaten, installierte Kapazitäten und Betreiberstrukturen
- **SMARD** – historische Stromerzeugungsdaten nach Energieträgern und Netzregionen
- **Open-Meteo** – regionale Wetterdaten und meteorologische Kennzahlen

Die Daten wurden in einem **dimensionalen Datenmodell** zusammengeführt. Die täglichen Erzeugungsmengen einzelner Anlagen wurden auf Basis historischer Erzeugungsprofile, installierter Kapazitäten und Inbetriebnahmedaten modelliert.

Für die öffentliche Präsentation wird der fiktive Konzernname „Electricville“ verwendet. Die modellierten Erzeugungsmengen entsprechen nicht den tatsächlichen Erzeugungswerten einzelner Anlagen.

Das Datenmodell und die ETL-Prozesse sind im zugehörigen [GitHub-Repository](https://github.com/ThAu-Tr/renewables-climate-mart) dokumentiert.
""",
"""
To demonstrate the NLIDB, a **Data Mart** was developed to model electricity generation across the renewable energy portfolio of a German energy provider.
The dataset combines publicly available information from three sources:

- **Market Master Data Register (MaStR)** – asset master data, installed capacities and operator structures
- **SMARD** – historical electricity generation data by energy source and grid region
- **Open-Meteo** – regional weather data and meteorological indicators

The data was consolidated into a **dimensional data model**. Daily electricity generation for individual assets was modelled based on historical generation profiles, installed capacities and commissioning dates.

The fictional company name "Electricville" is used for the public presentation. The modelled electricity generation figures do not represent the actual generation of individual assets.

The data model and ETL processes are documented in the corresponding [GitHub repository](https://github.com/ThAu-Tr/renewables-climate-mart).
"""
    ))

    st.divider()

    st.markdown(tr(
"""
#### Anwendungsbeispiele

Die folgenden Beispiele dokumentieren ausgewählte
einstufige und mehrstufige Analysen, die mit dem
NLIDB durchgeführt wurden. Die zugehörigen SQL-Abfragen,
Ergebnisdaten und Visualisierungskonfigurationen sind
in den jeweiligen Detailansichten hinterlegt.
""",
"""
#### Analytical Examples

The following examples document selected
single-turn and multi-turn analyses conducted
using the NLIDB. The corresponding SQL queries,
result datasets and visualisation configurations
are provided in the respective detail views.
"""
    ))

    tab1, tab2 = st.tabs(["Single-Turn Analysis", "Multi-Turn Analysis"])

    
    with tab1:
        st.markdown(tr(
            "#### **Überblick: Erzeugungskapazitäten & Standorte**",
            "#### **Overview: Generation Capacities & Locations**"
        ))

        st.markdown(tr(
            "**Fokus:** Geografische Analyse der installierten Kapazitäten und Standortverteilung nach Energieträgern und Betreibern.",
            "**Focus:** Geographical analysis of installed capacities and the distribution of asset locations by energy source and operator."
        ))

        # Der Prompt als zentrales Element
        st.markdown(f"""
    <div class="portfolio-prompt">
        <b>{tr("Anfrage", "Query")}:</b><br>
        <i style="font-size: 1.0rem;">Map the generation capacity across Germany. Summarize the portfolio by energy source, operator and city. Ensure TSO regions, GPS coordinates and asset_counts are included for regional clustering.</i>
    </div>
    """, unsafe_allow_html=True)

        st.markdown("")

        st.markdown(tr(
"""
**Ablauf:** Die obige Anfrage wurde vom NLIDB in eine SQL-Abfrage übersetzt. Mithilfe des integrierten **Data Visualizers** (Konfiguration s.u.) wurde im nächsten Schritt aus den extrahierten Daten die folgende Visualisierung generiert:
""",
"""
**Process:** The above request was translated into an SQL query by the NLIDB. Using the integrated **Data Visualizer** (configuration provided below), the following visualisation was subsequently generated from the extracted data:
"""
        ))

        example1_df = pd.read_csv("assets/beispiel1.csv", index_col=0)

        fig = render_portfolio_map(example1_df)
        st.plotly_chart(fig, key=id(fig))

        st.markdown(tr(
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    Die <b>Erzeugungsanlagen</b> des Electricville-Konzerns bilden <b>klare regionale Cluster</b> innerhalb Deutschlands. Insbesondere die größten <b>installierten Kapazitäten</b> entfallen auf <b>Windkraftanlagen in Norddeutschland</b>, während <b>Biomasse- und Solaranlagen</b> das Portfolio durch eine breitere geografische Verteilung ergänzen.
</div>
""",
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    The <b>generation assets</b> of the Electricville Group form <b>distinct regional clusters</b> across Germany. The largest <b>installed capacities</b> are predominantly associated with <b>wind power assets in northern Germany</b>, while <b>biomass and solar assets</b> complement the portfolio through a wider geographical distribution.
</div>
"""
        ), unsafe_allow_html=True)

      
        with st.expander("Details & Implementation"):
                t_sql, t_data, t_conf = st.tabs(["SQL Code", "Data", "Visualizer Config"])
                with t_sql:
                    sql_query_string = """
SELECT
  dim_energy_source_h.energy_source_name AS energy_source_name,
  dim_company_h.company_name AS company_name,
  dim_area_h.city AS city,
  dim_area_h.tso_region AS tso_region,
  dim_area_h.latitude AS latitude,
  dim_area_h.longitude AS longitude,
  COUNT(dim_asset.asset_id) AS asset_count,
  SUM(dim_asset.generation_capacity_mw) AS total_generation_capacity_mw
FROM dim_asset
JOIN dim_company_h
  ON dim_asset.company_id = dim_company_h.company_id
JOIN dim_area_h
  ON dim_asset.area_id = dim_area_h.area_id
JOIN dim_energy_source_h
  ON dim_asset.energy_source_id = dim_energy_source_h.energy_source_id
GROUP BY
  dim_energy_source_h.energy_source_name,
  dim_company_h.company_name,
  dim_area_h.city,
  dim_area_h.tso_region,
  dim_area_h.latitude,
  dim_area_h.longitude
ORDER BY
  total_generation_capacity_mw DESC,
  asset_count DESC,
  energy_source_name,
  company_name,
  city;
"""
                    st.code(sql_query_string, language="sql",wrap_lines=True)
            
                with t_data:
                    st.caption(tr(
    "Folgende Tabelle wurde vom NLIDB aus dem Renewables-Climate Mart extrahiert.",
    "The following table was extracted from the Renewables-Climate Mart by the NLIDB."
))
                    st.dataframe(example1_df, use_container_width=True)

                with t_conf:
                    st.caption(tr(
    "Die finale Visualisierung nutzte folgende Logik:",
    "The final visualisation used the following logic:"
))
                    c1,c2,c3 = st.columns(3)
                    with c1:
                        st.markdown("""
                                    ###### Numeric Column  
                                    "total_generation_capacity_mw"
                                    """) 
                    with c2:
                        st.markdown("""
                                    ###### Additional Columns   
                                    "energy_source_name", "company_name", "city", "tso_region", "latitude", "longitude", "asset_count"
                                    """)
                        
                    with c3:
                        st.markdown("""
                                    ###### Details  
                                    "map: carto-positron; color: energy_source_name (wind: light-purple, biomass: green, solar: orange, hydro: red; hover_name: company_name + " | " + city; hover_data: tso_region, total_generation_capacity_mw.round(2), asset_count; size: generation_capacity_mw; zoom=5; height= 800; size_max=40; change energy_source_name to 'Energy Source' "
                                    """)
                
                
    
    with tab2:
        st.markdown(tr(
            "#### **Deep Dive: Erzeugungsentwicklung und mögliche Einflussfaktoren**",
            "#### **Deep Dive: Generation Trends and Potential Influencing Factors**"
        ))

        st.markdown(tr(
            "**Ziel:** Analyse der Veränderungen der Stromerzeugung erneuerbarer Energieträger zwischen **2024 und 2025**. Die Untersuchung erfolgt schrittweise von der Identifikation von **Wachstumsmustern** über die Betrachtung möglicher **Einflussfaktoren** bis zur quantitativen Bewertung statistischer Zusammenhänge.",
            "**Objective:** Analysis of changes in renewable electricity generation between **2024 and 2025**. The investigation progresses from identifying **growth patterns** and examining potential **influencing factors** to quantitatively assessing statistical relationships."
        ))

        st.divider()

        # --- HAUPT-TABS (Option 2: Strukturiert nach Frage) ---
        step1_tab, step2_tab, step3_tab = st.tabs([
            "Step 1: Growth Comparison",
            "Step 2: Factor Analysis",
            "Step 3: Correlation Analysis"
        ])
        

        # ==========================================
        # SCHRITT 1: SOURCE BREAKDOWN
        # ==========================================
        with step1_tab:
            st.markdown(tr(
                "**Fokus:** Vergleich der Erzeugungsentwicklung erneuerbarer Energieträger zwischen 2024 und 2025, um Unterschiede in absolutem und relativem Wachstum zu identifizieren.",
                "**Focus:** Comparison of renewable electricity generation between 2024 and 2025 to identify differences in absolute and relative growth."
            ))

            st.markdown(f"""
            <div class="portfolio-prompt">
                <b>{tr("Anfrage", "Query")} 1:</b><br>
                <i>Compare the monthly renewable energy generation between the years 2024 and 2025 on individual energy source level. Display the progress for both years and calculate the year-over-year growth in both absolute (MWh) and percentage terms. Add a 'Total Renewables' summary row as a baseline comparison.</i>
            </div>
            """, unsafe_allow_html=True)

            example3_df = pd.read_csv("assets/beispiel3.csv", index_col=0)

            fig3 = create_energy_source_breakdown_plot(example3_df)
            st.plotly_chart(fig3, key=id(fig3))

            st.markdown(tr(
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    <b>Windenergie</b> prägt die Gesamtentwicklung und weist zugleich die höchste Volatilität auf, <b>Biomasse</b> liefert stabile Beiträge und <b>Solarenergie</b> erzielt die stärksten prozentualen Wachstumsraten.
</div>
""",
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    <b>Wind energy</b> shapes the overall generation trend while exhibiting the highest volatility, <b>biomass</b> provides stable contributions, and <b>solar energy</b> achieves the highest percentage growth rates.
</div>
"""
            ), unsafe_allow_html=True)


            with st.expander("Details & Implementation"):
                t_sql, t_data, t_conf = st.tabs(["SQL Code", "Data", "Visualizer Config"])
                with t_sql:
                    st.code("""-- SQL 1: Growth-Comparison
WITH monthly_source AS (
    SELECT
        d.month AS month,
        d.year AS year,
        es.energy_source_name AS energy_source_name,
        SUM(fg.generation_mwh) AS generation_mwh
    FROM fact_generation_daily fg
    JOIN dim_date d
        ON fg.date_id = d.date_id
    JOIN dim_asset a
        ON fg.asset_id = a.asset_id
    JOIN dim_energy_source_h es
        ON a.energy_source_id = es.energy_source_id
    WHERE d.year IN (2024, 2025)
      AND es.energy_source_group = 'Renewable'
    GROUP BY
        d.month,
        d.year,
        es.energy_source_name
),
monthly_total AS (
    SELECT
        d.month AS month,
        d.year AS year,
        'Total Renewables' AS energy_source_name,
        SUM(fg.generation_mwh) AS generation_mwh
    FROM fact_generation_daily fg
    JOIN dim_date d
        ON fg.date_id = d.date_id
    JOIN dim_asset a
        ON fg.asset_id = a.asset_id
    JOIN dim_energy_source_h es
        ON a.energy_source_id = es.energy_source_id
    WHERE d.year IN (2024, 2025)
      AND es.energy_source_group = 'Renewable'
    GROUP BY
        d.month,
        d.year
),
combined AS (
    SELECT
        month,
        year,
        energy_source_name,
        generation_mwh
    FROM monthly_source
    UNION ALL
    SELECT
        month,
        year,
        energy_source_name,
        generation_mwh
    FROM monthly_total
),
pivoted AS (
    SELECT
        month,
        energy_source_name,
        SUM(CASE WHEN year = 2024 THEN generation_mwh ELSE 0 END) AS generation_mwh_2024,
        SUM(CASE WHEN year = 2025 THEN generation_mwh ELSE 0 END) AS generation_mwh_2025
    FROM combined
    GROUP BY
        month,
        energy_source_name
)
SELECT
    month,
    energy_source_name,
    generation_mwh_2024,
    generation_mwh_2025,
    generation_mwh_2025 - generation_mwh_2024 AS yoy_growth_mwh,
    CASE
        WHEN generation_mwh_2024 = 0 THEN NULL
        ELSE ((generation_mwh_2025 - generation_mwh_2024) / generation_mwh_2024) * 100
    END AS yoy_growth_pct
FROM pivoted
ORDER BY
    month,
    energy_source_name;
""", language="sql", wrap_lines=True)
                with t_data:
                    st.dataframe(example3_df)
                    st.caption(tr(
    "Extrahierter DataFrame für Schritt 1",
    "Extracted DataFrame for Step 1"
))
                with t_conf:
                    st.caption(tr(
    "Die finale Visualisierung nutzte folgende Logik:",
    "The final visualisation used the following logic:"
))
                    c1,c2,c3 = st.columns(3)
                    with c1:
                        st.markdown("""
                                    ###### Numeric Column  
                                    "yoy_growth_mwh"
                                    """) 
                    with c2:
                        st.markdown("""
                                    ###### Additional Columns   
                                    "month", "energy_source_name", "yoy_growth_pct"
                                    """)
                        
                    with c3:
                        st.markdown("""
                                    ###### Details  
                                    "two charts ((1) yoy_growth_mwh, (2) yoy_growth_pct)); x-scale: month; total renewables as line, energy_source as bar (wind: mediumpurple, biomass: green, solar: orange, hydro: red)"
                                    """)

        # ==========================================
        # SCHRITT 2: WIND DIAGNOSTIC
        # ==========================================
        with step2_tab:
            st.markdown(tr(
                "**Fokus:** Untersuchung der Zusammenhänge zwischen der Erzeugungsentwicklung bei Windenergie, Veränderungen der installierten Kapazität und regionalen Wetterbedingungen.",
                "**Focus:** Investigation of the relationships between wind energy generation trends, changes in installed capacity and regional weather conditions."
            ))

            st.markdown(f"""
            <div class="portfolio-prompt">
                <b>{tr("Anfrage", "Query")} 2:</b><br>
                <i>Analyze the factors that may explain changes in monthly wind energy generation between the years 2024 and 2025. Report generation for both years and the year-over-year difference in MWh, together with the corresponding differences in total installed wind asset capacity (MW) and average wind power density for areas with wind assets.</i>
            </div>
            """, unsafe_allow_html=True)

            example4_df = pd.read_csv("assets/beispiel4.csv", index_col=0)

            fig4 = create_monthly_metrics_plot(example4_df)
            st.plotly_chart(fig4, key=id(fig4))

            st.markdown(tr(
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    <b>Kapazitätsänderungen</b> verlaufen vergleichsweise konstant, während die <b>Windleistungsdichte</b> starke Schwankungen aufweist. Die Erzeugungsentwicklung zeigt visuell stärkere Übereinstimmungen mit den Veränderungen der Wetterbedingungen als mit dem Ausbau installierter Leistung.
</div>
""",
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    <b>Capacity changes</b> remain relatively constant, while <b>wind power density</b> exhibits substantial fluctuations. Visually, generation trends align more closely with changes in weather conditions than with the expansion of installed capacity.
</div>
"""
            ), unsafe_allow_html=True)


            with st.expander("Details & Implementation"):
                t_sql, t_data, t_conf = st.tabs(["SQL Code", "Data", "Visualizer Config"])
                with t_sql:
                    st.code("""-- SQL 2: Cause-Identification
WITH monthly_wind_generation AS (
    SELECT
        d.month,
        d.year,
        SUM(fg.generation_mwh) AS generation_mwh
    FROM fact_generation_daily fg
    JOIN dim_date d ON fg.date_id = d.date_id
    JOIN dim_asset a ON fg.asset_id = a.asset_id
    JOIN dim_energy_source_h es ON a.energy_source_id = es.energy_source_id
    WHERE es.energy_source_name = 'Wind'
      AND d.year IN (2024, 2025)
    GROUP BY d.month, d.year
),
monthly_wind_capacity AS (
    SELECT
        d.month,
        d.year,
        (
            SELECT SUM(a2.generation_capacity_mw)
            FROM dim_asset a2
            JOIN dim_date d_comm ON a2.commissioning_date_id = d_comm.date_id
            WHERE (d_comm.year < d.year OR (d_comm.year = d.year AND d_comm.month <= d.month))
              AND a2.energy_source_id = es.energy_source_id
        ) AS installed_capacity_mw
    FROM dim_date d
    CROSS JOIN (
        SELECT DISTINCT es.energy_source_id
        FROM dim_energy_source_h es
        WHERE es.energy_source_name = 'Wind'
    ) es
    WHERE d.year IN (2024, 2025)
    GROUP BY d.month, d.year, es.energy_source_id
),
monthly_wind_weather AS (
    SELECT
        d.month,
        d.year,
        AVG(fw.avg_wind_power_density_w_per_m2) AS avg_wind_power_density_w_per_m2
    FROM fact_weather_daily fw
    JOIN dim_date d ON fw.date_id = d.date_id
    WHERE d.year IN (2024, 2025)
      AND fw.area_id IN (
          SELECT DISTINCT a.area_id
          FROM dim_asset a
          JOIN dim_energy_source_h es ON a.energy_source_id = es.energy_source_id
          WHERE es.energy_source_name = 'Wind'
      )
    GROUP BY d.month, d.year
),
pivoted AS (
    SELECT
        g.month,
        g.generation_mwh AS generation_mwh_2024,
        g2.generation_mwh AS generation_mwh_2025,
        c.installed_capacity_mw AS installed_capacity_mw_2024,
        c2.installed_capacity_mw AS installed_capacity_mw_2025,
        w.avg_wind_power_density_w_per_m2 AS avg_wind_power_density_w_per_m2_2024,
        w2.avg_wind_power_density_w_per_m2 AS avg_wind_power_density_w_per_m2_2025
    FROM monthly_wind_generation g
    LEFT JOIN monthly_wind_generation g2
        ON g.month = g2.month
       AND g2.year = 2025
    LEFT JOIN monthly_wind_capacity c
        ON g.month = c.month
       AND c.year = 2024
    LEFT JOIN monthly_wind_capacity c2
        ON g.month = c2.month
       AND c2.year = 2025
    LEFT JOIN monthly_wind_weather w
        ON g.month = w.month
       AND w.year = 2024
    LEFT JOIN monthly_wind_weather w2
        ON g.month = w2.month
       AND w2.year = 2025
    WHERE g.year = 2024
)
SELECT
    month,
    generation_mwh_2024,
    generation_mwh_2025,
    generation_mwh_2025 - generation_mwh_2024 AS yoy_growth_mwh,
    installed_capacity_mw_2024,
    installed_capacity_mw_2025,
    installed_capacity_mw_2025 - installed_capacity_mw_2024 AS yoy_diff_installed_capacity_mw,
    avg_wind_power_density_w_per_m2_2024,
    avg_wind_power_density_w_per_m2_2025,
    avg_wind_power_density_w_per_m2_2025 - avg_wind_power_density_w_per_m2_2024 AS yoy_diff_avg_wind_power_density_w_per_m2
FROM pivoted
ORDER BY month;
""", language="sql", wrap_lines=True)
                with t_data:
                    st.dataframe(example4_df)
                    st.caption(tr(
    "Extrahierter DataFrame für Schritt 2",
    "Extracted DataFrame for Step 2"
))
                with t_conf:
                    st.caption(tr(
    "Die finale Visualisierung nutzte folgende Logik:",
    "The final visualisation used the following logic:"
))
                    c1,c2,c3 = st.columns(3)
                    with c1:
                        st.markdown("""
                                    ###### Numeric Column  
                                    "month"
                                    """) 
                    with c2:
                        st.markdown("""
                                    ###### Additional Columns   
                                    "yoy_growth_mwh", "yoy_diff_installed_capacity_mw", "yoy_diff_avg_wind_power_density_w_per_m2"
                                    """)
                        
                    with c3:
                        st.markdown("""
                                    ###### Details  
                                    "3 line charts"
                                    """)

        
        # ==========================================
        # SCHRITT 3: SOLAR IMPACT
        # ==========================================
        with step3_tab:
            st.markdown(tr(
                "**Fokus:** Quantifizierung der statistischen Zusammenhänge zwischen Erzeugungswachstum, Kapazitätsänderungen und Wetterindikatoren innerhalb des modellierten Datensatzes.",
                "**Focus:** Quantification of the statistical relationships between generation growth, capacity changes and weather indicators within the modelled dataset."
            ))

            st.markdown(f"""
            <div class="portfolio-prompt">
                <b>{tr("Anfrage", "Query")} 3a:</b><br>
                <i>Save the last analysis as a CTE and calculate the total correlation between growth (MWh) and a) difference in installed capacity (MW) as well as b) difference in wind_power_density. Compare these to identify if a drop in growth was caused by a drop in capacity or wind_power_density.</i>
            </div>
            """, unsafe_allow_html=True)

            example5a_df = pd.read_csv("assets/beispiel5a.csv", index_col=0)
            st.dataframe(example5a_df, hide_index=True)

            st.markdown(f"""
            <div class="portfolio-prompt">
                <b>{tr("Anfrage", "Query")} 3b:</b><br>
                <i>Repeat the same correlation calculation for solar energy. Use total solar_irradiation instead of average wind_power_density.</i>
            </div>
            """, unsafe_allow_html=True)

            example5b_df = pd.read_csv("assets/beispiel5b.csv", index_col=0)
            st.dataframe(example5b_df, hide_index=True)

            st.markdown(tr(
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    Innerhalb des modellierten Datensatzes weist die Erzeugungsentwicklung bei <b>Windenergie</b> einen stärkeren statistischen Zusammenhang mit der Windleistungsdichte als mit dem Kapazitätsausbau auf. Bei der <b>Solarenergie</b> zeigen beide Faktoren einen statistischen Zusammenhang mit der Erzeugungsentwicklung, wobei dieser beim Kapazitätsausbau etwas stärker ausfällt.
</div>
""",
"""
<div class="portfolio-insight">
    <b>Insight:</b><br>
    Within the modelled dataset, <b>wind energy</b> generation trends exhibit a stronger statistical relationship with wind power density than with capacity expansion. For <b>solar energy</b>, both factors exhibit a statistical relationship with generation trends, with capacity expansion showing a slightly stronger relationship.
</div>
"""
            ), unsafe_allow_html=True)

            st.caption(tr(
"""
Die Ergebnisse beziehen sich auf modellierte Erzeugungsdaten.
Aus den berechneten Korrelationen lassen sich keine kausalen
Zusammenhänge ableiten.
""",
"""
The results are based on modelled electricity generation data.
No causal relationships can be inferred from the
calculated correlations.
"""
            ))


            with st.expander("Details & Implementation"):
                t_sqla, t_sqlb = st.tabs(["SQL Code 3a", "SQL Code 3b"])
                with t_sqla:
                    st.code("""-- SQL 3a: Correlation Wind
WITH monthly_wind_generation AS (
    SELECT
        d.month,
        d.year,
        SUM(fg.generation_mwh) AS generation_mwh
    FROM fact_generation_daily fg
    JOIN dim_date d ON fg.date_id = d.date_id
    JOIN dim_asset a ON fg.asset_id = a.asset_id
    JOIN dim_energy_source_h es ON a.energy_source_id = es.energy_source_id
    WHERE es.energy_source_name = 'Wind'
      AND d.year IN (2024, 2025)
    GROUP BY d.month, d.year
),
monthly_wind_capacity AS (
    SELECT
        d.month,
        d.year,
        (
            SELECT SUM(a2.generation_capacity_mw)
            FROM dim_asset a2
            JOIN dim_date d_comm ON a2.commissioning_date_id = d_comm.date_id
            WHERE (d_comm.year < d.year OR (d_comm.year = d.year AND d_comm.month <= d.month))
              AND a2.energy_source_id = es.energy_source_id
        ) AS installed_capacity_mw
    FROM dim_date d
    CROSS JOIN (
        SELECT DISTINCT es.energy_source_id
        FROM dim_energy_source_h es
        WHERE es.energy_source_name = 'Wind'
    ) es
    WHERE d.year IN (2024, 2025)
    GROUP BY d.month, d.year, es.energy_source_id
),
monthly_wind_weather AS (
    SELECT
        d.month,
        d.year,
        AVG(fw.avg_wind_power_density_w_per_m2) AS avg_wind_power_density_w_per_m2
    FROM fact_weather_daily fw
    JOIN dim_date d ON fw.date_id = d.date_id
    WHERE d.year IN (2024, 2025)
      AND fw.area_id IN (
          SELECT DISTINCT a.area_id
          FROM dim_asset a
          JOIN dim_energy_source_h es ON a.energy_source_id = es.energy_source_id
          WHERE es.energy_source_name = 'Wind'
      )
    GROUP BY d.month, d.year
),
paired AS (
    SELECT
        g24.month,
        g25.generation_mwh - g24.generation_mwh AS growth_mwh,
        c25.installed_capacity_mw - c24.installed_capacity_mw AS diff_installed_capacity_mw,
        w25.avg_wind_power_density_w_per_m2 - w24.avg_wind_power_density_w_per_m2 AS diff_wind_power_density
    FROM monthly_wind_generation g24
    JOIN monthly_wind_generation g25
        ON g24.month = g25.month
       AND g24.year = 2024
       AND g25.year = 2025
    JOIN monthly_wind_capacity c24
        ON g24.month = c24.month
       AND c24.year = 2024
    JOIN monthly_wind_capacity c25
        ON g24.month = c25.month
       AND c25.year = 2025
    JOIN monthly_wind_weather w24
        ON g24.month = w24.month
       AND w24.year = 2024
    JOIN monthly_wind_weather w25
        ON g24.month = w25.month
       AND w25.year = 2025
)
SELECT
    corr(growth_mwh, diff_installed_capacity_mw) AS correlation_growth_capacity,
    corr(growth_mwh, diff_wind_power_density) AS correlation_growth_wind_power_density,
    CASE
        WHEN abs(corr(growth_mwh, diff_installed_capacity_mw)) > abs(corr(growth_mwh, diff_wind_power_density))
            THEN 'Capacity difference is more associated with growth changes'
        WHEN abs(corr(growth_mwh, diff_installed_capacity_mw)) < abs(corr(growth_mwh, diff_wind_power_density))
            THEN 'Wind power density difference is more associated with growth changes'
        ELSE 'Both factors are equally associated with growth changes'
    END AS comparison
FROM paired;
""", language="sql", wrap_lines=True)
                with t_sqlb:
                    st.code("""-- SQL 3b: Correlation Solar
WITH monthly_solar_generation AS (
    SELECT
        d.month,
        d.year,
        SUM(fg.generation_mwh) AS generation_mwh
    FROM fact_generation_daily fg
    JOIN dim_date d ON fg.date_id = d.date_id
    JOIN dim_asset a ON fg.asset_id = a.asset_id
    JOIN dim_energy_source_h es ON a.energy_source_id = es.energy_source_id
    WHERE es.energy_source_name = 'Solar'
      AND d.year IN (2024, 2025)
    GROUP BY d.month, d.year
),
monthly_solar_capacity AS (
    SELECT
        d.month,
        d.year,
        (
            SELECT SUM(a2.generation_capacity_mw)
            FROM dim_asset a2
            JOIN dim_date d_comm ON a2.commissioning_date_id = d_comm.date_id
            WHERE (d_comm.year < d.year OR (d_comm.year = d.year AND d_comm.month <= d.month))
              AND a2.energy_source_id = es.energy_source_id
        ) AS installed_capacity_mw
    FROM dim_date d
    CROSS JOIN (
        SELECT DISTINCT es.energy_source_id
        FROM dim_energy_source_h es
        WHERE es.energy_source_name = 'Solar'
    ) es
    WHERE d.year IN (2024, 2025)
    GROUP BY d.month, d.year, es.energy_source_id
),
monthly_solar_weather AS (
    SELECT
        d.month,
        d.year,
        AVG(fw.total_solar_irradiation_kwh_per_m2) AS total_solar_irradiation_kwh_per_m2
    FROM fact_weather_daily fw
    JOIN dim_date d ON fw.date_id = d.date_id
    WHERE d.year IN (2024, 2025)
      AND fw.area_id IN (
          SELECT DISTINCT a.area_id
          FROM dim_asset a
          JOIN dim_energy_source_h es ON a.energy_source_id = es.energy_source_id
          WHERE es.energy_source_name = 'Solar'
      )
    GROUP BY d.month, d.year
),
paired AS (
    SELECT
        g24.month,
        g25.generation_mwh - g24.generation_mwh AS growth_mwh,
        c25.installed_capacity_mw - c24.installed_capacity_mw AS diff_installed_capacity_mw,
        w25.total_solar_irradiation_kwh_per_m2 - w24.total_solar_irradiation_kwh_per_m2 AS diff_total_solar_irradiation
    FROM monthly_solar_generation g24
    JOIN monthly_solar_generation g25
        ON g24.month = g25.month
       AND g24.year = 2024
       AND g25.year = 2025
    JOIN monthly_solar_capacity c24
        ON g24.month = c24.month
       AND c24.year = 2024
    JOIN monthly_solar_capacity c25
        ON g24.month = c25.month
       AND c25.year = 2025
    JOIN monthly_solar_weather w24
        ON g24.month = w24.month
       AND w24.year = 2024
    JOIN monthly_solar_weather w25
        ON g24.month = w25.month
       AND w25.year = 2025
)
SELECT
    corr(growth_mwh, diff_installed_capacity_mw) AS correlation_growth_capacity,
    corr(growth_mwh, diff_total_solar_irradiation) AS correlation_growth_total_solar_irradiation,
    CASE
        WHEN abs(corr(growth_mwh, diff_installed_capacity_mw)) > abs(corr(growth_mwh, diff_total_solar_irradiation))
            THEN 'Capacity difference is more associated with growth changes'
        WHEN abs(corr(growth_mwh, diff_installed_capacity_mw)) < abs(corr(growth_mwh, diff_total_solar_irradiation))
            THEN 'Solar irradiation difference is more associated with growth changes'
        ELSE 'Both factors are equally associated with growth changes'
    END AS comparison
FROM paired;
""", language="sql", wrap_lines=True)