# Project Samarth 

An AI-powered Question-Answering (Q&A) system that leverages open government datasets from [data.gov.in](https://data.gov.in) to answer natural-language questions about India's agricultural economy and its relationship with climate patterns.

## 📋 Overview

Project Samarth enables users to ask natural-language questions about agricultural production costs and rainfall patterns across Indian states. The system integrates two key datasets:

- **Dataset 1**: Sub-Divisional Monthly Rainfall (1901–2017) from India Meteorological Department (IMD)
- **Dataset 2**: State-wise & Crop-wise Cost of Production (C2) (2013-14 to 2017-18) from Ministry of Agriculture & Farmers Welfare (MoAFW)

The system performs intelligent analysis including trend analysis, average calculations, and correlation computations, all with full data provenance tracking.

## ✨ Features

- 🔍 **Natural Language Processing**: Parse user queries to extract entities (State, Crop, Year) and intent (trend, average, correlation)
- 📊 **Dynamic SQL Generation**: Automatically generate optimized queries based on parsed intent
- 📈 **Analytical Engine**: Compute averages, trends, and Pearson correlations between rainfall and crop costs
- 📉 **Interactive Visualizations**: Generate line charts and tables using Plotly
- 🏷️ **Provenance Tracking**: Maintain full audit trail of data sources, versions, and query logs
- 🔗 **Data Integration**: Automatically map IMD subdivisions to states and merge datasets on state-year basis

## 🏗️ Architecture

### Phase 1: Data Discovery & Integration
- **Data Ingestion**: Load and clean CSV datasets
- **State Mapping**: Map IMD subdivisions to standard state names
- **Data Transformation**: 
  - Aggregate rainfall to state-year level
  - Convert cost dataset from wide to long format
  - Parse fiscal years (2013-14 → 2014)
- **Storage**: Store in SQLite database with full provenance metadata

### Phase 2: Intelligent Q&A System
- **NLP Parser**: Extract entities and classify query intent
- **Query Generator**: Build dynamic SQL queries with appropriate JOINs and filters
- **Analytics Engine**: Perform statistical computations (AVG, trend lines, correlation)
- **Response Composer**: Synthesize results with natural language explanations
- **Visualization**: Generate interactive charts and data tables
- **Citation**: Display data source information for transparency

## 🛠️ Technology Stack

- **Backend**: Python 3.9+
- **Web Framework**: Streamlit
- **NLP**: spaCy (rule-based entity extraction)
- **Data Processing**: Pandas, NumPy
- **Database**: SQLite with SQLAlchemy
- **Visualization**: Plotly, Matplotlib
- **API Framework**: FastAPI (optional)

## 📦 Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/project-samarth.git
   cd project-samarth
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   
   On Windows:
   ```bash
   .venv\Scripts\activate
   ```
   
   On Linux/Mac:
   ```bash
   source .venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. **Place datasets in project root**
   - `Dataset1.csv` - IMD Sub-Divisional Monthly Rainfall
   - `Dataset2.csv` - MoAFW Cost of Production (C2)

## 🚀 Usage

### Starting the Application

```bash
streamlit run app/streamlit_app.py
```

The application will open in your browser at `http://localhost:8501`

### Step-by-Step Guide

1. **Load Datasets** (First Time Only)
   - In the left sidebar, click **"Load/Refresh Rainfall"** to ingest rainfall data
   - Click **"Load/Refresh Costs"** to ingest cost of production data
   - You should see success messages with row counts

2. **Ask Questions**
   Type natural-language questions in the input box, such as:
   - Cotton/Maharashtra trend: line chart with rows for 2013–2017.
   - Wheat/Punjab correlation 2013–2018: table for 2014–2017 plus a correlation value.


3. **View Results**
   - **Answer**: Natural language summary
   - **Parsed Query**: JSON showing extracted entities and intent
   - **Data Table**: Tabular results with rainfall and cost data
   - **Visualization**: Interactive line chart comparing rainfall vs. C2 costs
   - **Citations**: Data source attribution (IMD & MoAFW)

### Example Queries

| Question Type | Example Query |
|--------------|---------------|
| **Trend Analysis** | "What's the trend between rainfall and cotton C2 in Maharashtra 2013-2018?" |
| **Average Calculation** | "Average rainfall and paddy C2 in Odisha 2014-2017" |
| **Correlation Analysis** | "Correlation between rainfall and wheat C2 in Punjab 2013-2018" |
| **Simple Lookup** | "Rainfall and cotton cost in Gujarat 2015" |

## 📁 Project Structure

```
project-samarth/
│
├── app/
│   └── streamlit_app.py          # Main Streamlit application
│
├── data_ingestion/
│   ├── load_rainfall.py           # Rainfall dataset loader
│   └── load_costs.py              # Cost dataset loader
│
├── db/
│   └── schema.py                  # Database schema and connection
│
├── utils/
│   └── state_mapping.py           # IMD subdivision to state mapper
│
├── Dataset1.csv                   # IMD Rainfall dataset (place here)
├── Dataset2.csv                   # MoAFW Cost dataset (place here)
├── samarth.db                     # SQLite database (auto-generated)
│
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## 🗄️ Database Schema

The SQLite database (`samarth.db`) contains:

- **rainfall_state_year**: Annual rainfall aggregated by state and year
- **crop_cost_c2**: Cost of production (C2) by state, crop, and year
- **data_source**: Provenance metadata (dataset name, version, checksum)
- **dataset**: Dataset-to-table mapping
- **query_log**: Audit trail of all user queries

## 📊 Data Sources

1. **IMD Rainfall Data** (Dataset1.csv)
   - Source: India Meteorological Department
   - Period: 1901-2017
   - Coverage: Sub-divisional monthly rainfall across India
   - Transformation: Aggregated to state-year level

2. **MoAFW Cost Data** (Dataset2.csv)
   - Source: Ministry of Agriculture & Farmers Welfare
   - Period: 2013-14 to 2017-18 (fiscal years)
   - Coverage: State-wise and crop-wise Cost of Production (C2)
   - Transformation: Converted from wide to long format, fiscal years parsed

## 🔍 How It Works

1. **Data Ingestion**: CSV files are loaded, cleaned, and normalized
2. **State Mapping**: IMD subdivisions are mapped to standard Indian state names
3. **Data Integration**: Rainfall and cost datasets are joined on state and year
4. **Query Processing**: 
   - User question → NLP parsing → Entity extraction
   - Intent classification → SQL query generation
   - Database query → Analytics computation
5. **Response Generation**: Results are formatted with visualizations and citations

## 🎯 Supported Entities

**States**: Andhra Pradesh, Arunachal Pradesh, Assam, Bihar, Chhattisgarh, Gujarat, Haryana, Himachal Pradesh, Jammu & Kashmir, Jharkhand, Karnataka, Kerala, Madhya Pradesh, Maharashtra, Odisha, Punjab, Rajasthan, Tamil Nadu, Telangana, Uttar Pradesh, West Bengal, and more.

**Crops**: Arhar, Bajra, Barley, Cotton, Gram, Groundnut, Jowar, Maize, Masur, Moong, Paddy, Ragi, Rapeseed & Mustard, Sugarcane, Sunflower, Wheat, and more.

## ⚠️ Important Notes

- **Year Alignment**: Rainfall data ends at 2017 (calendar years). Cost data uses fiscal year ending years (2013-14 → 2014). Query results typically show 2014-2017 for matched data.
- **Data Refresh**: If you update CSV files, use the sidebar buttons to reload datasets
- **Database Reset**: Delete `samarth.db` to start fresh

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.


## 🙏 Acknowledgments

- **Data Providers**: 
  - India Meteorological Department (IMD) for rainfall data
  - Ministry of Agriculture & Farmers Welfare (MoAFW) for cost of production data
- **Platform**: Data made available through [data.gov.in](https://data.gov.in)

## 📧 Contact

For questions or issues, please open an issue on GitHub or contact the project maintainer.

---

**Note**: This project is built for educational and research purposes to demonstrate AI-powered Q&A systems over open government data.
