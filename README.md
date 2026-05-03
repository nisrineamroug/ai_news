# AI News Scraper - Projet Big Data

## Architecture
- Scraping RSS + HTML
- Data Lake: MinIO
- Processing: Python
- Orchestration: Airflow
- Data Warehouse: PostgreSQL
- Dashboard: Streamlit

## Structure
- Modules 1-5: Khadija (Scraping, Data Lake, Nettoyage)
- Modules 6-10: Collègue (Analytics, Airflow, Dashboard)

## Démarrer
1. docker-compose up -d
2. pip install -r requirements.txt
3. python data_lake/pipeline.py
