# RAG-NLIDB

Design, implementation and evaluation of a Retrieval-Augmented Generation (RAG) based Natural Language Interface to Databases (NLIDB), developed as part of my master's thesis.

The research prototype explores how relational databases can be queried and analysed using natural language, combining SQL generation, conversational context and interactive analytical assistance.

Following the completion of the research project, the cloud infrastructure required to operate the prototype is no longer maintained. The accompanying project presentation documents the system architecture, functionality, evaluation results and selected analytical examples.

**[Master's Thesis – Project Presentation](https://rag-nlidb.streamlit.app/)**

## Application Overview

The developed prototype enabled users to query relational databases using natural language instead of SQL. Questions were translated into executable SQL statements, with results presented alongside explanations and interactive visualizations.

The following screenshot illustrates the interface of the research prototype.

![Application Screenshot](assets/application_overview.png)

## System Architecture

The application follows a modular Retrieval-Augmented Generation architecture.

![Architecture](assets/Architektur.png)

The pipeline combines:

- Retrieval of relevant database schema
- Retrieval and reranking of SQL examples
- SQL generation using a language model
- Automatic query validation and correction
- Result interpretation and visualization

## Demonstration Dataset

To demonstrate the analytical capabilities of the NLIDB, the Renewables-Climate Mart was developed. It models the renewable energy generation portfolio of a German energy provider, combining generation asset data, historical electricity generation profiles and regional weather observations.

The data mart is documented in a separate repository, including its dimensional data model, ETL pipeline, modelling assumptions and selected analytical examples.

**Related Repository:** [Renewables-Climate Mart](https://github.com/ThAu-Tr/renewables-climate-mart)

## 📷 Example Analysis

**Question**

> Map the generation capacity across Germany. Summarize the portfolio by energy source, operator and city. Ensure TSO regions, GPS coordinates and asset counts are included for regional clustering.

**Result**

The query aggregates installed generation capacity from the asset dimension and combines it with company, energy source and geographic area information. The result is visualized by location and energy source to show the regional structure of the renewable portfolio.

![Generation Capacity Map](assets/example_capacity_map.png)

## Repository Structure

```text
.
├── assets/                 Images and demonstration assets
├── database/               DuckDB database and metadata
├── ER-Diagram/             Interactive ER diagrams
├── pages/                  Streamlit application pages
├── p0_streamlit_app.py     Application entry point
├── requirements.txt
└── packages.txt
```

## Project Presentation

The current repository maintains the Streamlit-based presentation of the completed research project. It includes the system documentation, evaluation results and interactive analytical examples without requiring the original RAG infrastructure.

To run the project presentation locally:

```bash
pip install -r requirements.txt
streamlit run p0_streamlit_app.py
```

The original interactive NLIDB application is no longer publicly operated.