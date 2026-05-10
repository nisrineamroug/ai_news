# AI News Scraper - Enterprise Data Pipeline

A modular, production-ready news scraping and analytics platform using Python, MinIO, PostgreSQL, Apache Airflow, and FastAPI.

## Quick Start

### 1. Start Infrastructure

```bash
docker-compose up -d
```

- MinIO (port 9005, console 9006)
- PostgreSQL (port 5433)

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings if needed
```

### 4. Start FastAPI Server

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 5. (Optional) Setup Airflow

```bash
export AIRFLOW_HOME=$(pwd)/airflow
airflow db init
airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@example.com
cp backend/services/orchestration/*_dag.py $AIRFLOW_HOME/dags/
airflow scheduler &
airflow webserver --port 8080 &
```

- Airflow: http://localhost:8080

## Architecture Overview

**Medallion Data Architecture**: Bronze → Silver → Gold

| Layer      | Storage            | Purpose                               | Update       |
| ---------- | ------------------ | ------------------------------------- | ------------ |
| **Bronze** | MinIO              | Raw scraped articles                  | Hourly       |
| **Silver** | MinIO              | Cleaned, validated, language-filtered | Daily (2 AM) |
| **Gold**   | PostgreSQL + MinIO | Analytics, insights, trends           | Daily (3 AM) |

### Data Flow

```
RSS Feeds & HTML Pages
        ↓
    Scrapers (RSS + HTML)
        ↓
    Bronze Layer (MinIO) - Raw articles
        ↓
    Ingestion Service (Batch/Streaming)
        ↓
    Silver Layer (MinIO) - Clean & validated
        ↓
    Transformations (Clean HTML, Language Filter)
        ↓
    Gold Layer (PostgreSQL) - Analytics & insights
        ↓
    FastAPI REST API & Reports
```

## Project Structure

```
ai-news-scraper/
├── backend/                                  # All backend code
│   ├── main.py                              # FastAPI entry point
│   ├── services/
│   │   ├── scrapers/
│   │   │   ├── rss_scraper.py              # RSS feed scraping
│   │   │   └── html_scraper.py             # HTML page scraping
│   │   ├── ingestion.py                    # Bronze layer ingestion
│   │   ├── transformations/
│   │   │   ├── clean_html.py               # HTML cleaning & normalization
│   │   │   └── detect_language.py          # Language filtering
│   │   ├── analytics/
│   │   │   └── trends.py                   # Gold layer analytics
│   │   └── orchestration/
│   │       ├── bronze_ingestion_dag.py     # Hourly scraping
│   │       ├── silver_transformation_dag.py # Daily cleaning
│   │       └── gold_analytics_dag.py       # Daily analytics
│   ├── utils/
│   │   ├── minio_client.py                 # MinIO operations
│   │   ├── postgres_client.py              # PostgreSQL operations
│   │   └── logger.py                       # Logging
│   ├── config/
│   │   └── settings.py                     # Configuration
│   └── tests/                              # Unit & integration tests
├── docs/                                    # Documentation
├── docker-compose.yml                       # MinIO + PostgreSQL
├── requirements.txt                         # Python dependencies
├── .env.example                            # Environment template
├── README.md                               # This file
└── ARCHITECTURE.md                         # Detailed architecture guide
```

## Key Features

✅ **Modular Architecture** - Clean separation of concerns
✅ **Medallion Data Architecture** - Bronze → Silver → Gold layering
✅ **Batch & Streaming** - Hourly batch scraping, streaming-ready framework
✅ **Data Quality** - Validation, cleansing, language filtering
✅ **Analytics** - Automated trend analysis and insights
✅ **Scalable** - MinIO for distributed storage, PostgreSQL for analytics
✅ **REST API** - FastAPI with OpenAPI documentation
✅ **Orchestration** - Apache Airflow for workflow management
✅ **Logging** - Centralized logging with rotation

## Usage Examples

### API Endpoints

**Health Checks**

```bash
curl http://localhost:8000/health
curl http://localhost:8000/health/minio
curl http://localhost:8000/health/postgres
```

**Scrape Articles**

```bash
curl -X POST "http://localhost:8000/scrape" \
  -H "Content-Type: application/json" \
  -d '{"scraper_type": "both", "limit_per_source": 5}'
```

**Ingest to Bronze**

```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{"articles": [...], "source_type": "mixed"}'
```

**Clean Articles**

```bash
curl -X POST "http://localhost:8000/transform/clean" \
  -H "Content-Type: application/json" \
  -d '[{...article...}]'
```

**Filter by Language**

```bash
curl -X POST "http://localhost:8000/transform/filter-language" \
  -H "Content-Type: application/json" \
  -d '[{...article...}]'
```

**Generate Analytics**

```bash
curl -X POST "http://localhost:8000/analytics/generate" \
  -H "Content-Type: application/json" \
  -d '[{...article...}]'
```

**Get Trends from Database**

```bash
curl http://localhost:8000/analytics/trends
```

### Python Usage

```python
from backend.services.scrapers.rss_scraper import RSSScraper
from backend.services.scrapers.html_scraper import HTMLScraper
from backend.services.ingestion import IngestionService
from backend.services.transformations.clean_html import TextCleaner
from backend.services.transformations.detect_language import LanguageDetector
from backend.services.analytics.trends import AnalyticsService

# Scrape
rss_articles = RSSScraper().scrape_all(limit_per_source=5)
html_articles = HTMLScraper().scrape_all(limit_per_source=3)

# Ingest
ingestion = IngestionService()
ingestion.ingest_batch(rss_articles + html_articles)

# Clean
cleaner = TextCleaner()
silver = [cleaner.process_article(a) for a in (rss_articles + html_articles)]

# Filter by language
detector = LanguageDetector(['en', 'fr'])
kept, rejected = detector.filter_batch(silver)

# Generate analytics
analytics = AnalyticsService.generate_full_analytics(kept)
```

## Scraped Data Sources

### RSS Feeds

- TechCrunch AI
- OpenAI Blog

### HTML Pages

- BAIR Blog (Berkeley AI Research)
- Distill Pub

_Note: Add more sources in `backend/services/scrapers/rss_scraper.py` and `backend/services/scrapers/html_scraper.py`_

## Configuration

Create/edit `.env` file (template at `.env.example`):

```bash
# MinIO
MINIO_ENDPOINT=localhost:9005
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_USER=airy
POSTGRES_PASSWORD=airypass123
POSTGRES_DATABASE=ai_news_warehouse

# Scraping
RSS_LIMIT_PER_SOURCE=5
HTML_LIMIT_PER_SOURCE=3

# Filtering
TARGET_LANGUAGES=en,fr
MIN_WORD_COUNT=50
```

## Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Detailed architecture, data flow, and advanced setup
- **[docs/tasks.txt](docs/tasks.txt)** - Original project requirements
- **API Docs** - http://localhost:8000/docs (interactive Swagger UI)

## Testing

```bash
pytest backend/tests/
pytest backend/tests/test_scrapers.py -v
pytest backend/tests/test_transformations.py -v
pytest backend/tests/test_analytics.py -v
```

## Monitoring

- **Logs**: `logs/app.log` (rotating, 10MB max)
- **MinIO Console**: http://localhost:9006
- **API Documentation**: http://localhost:8000/docs
- **Airflow Dashboard**: http://localhost:8080 (if running)

## Troubleshooting

**MinIO Connection Failed**

```bash
# Check MinIO status
docker-compose ps

# Restart MinIO
docker-compose restart minio
```

**PostgreSQL Connection Failed**

```bash
# Check PostgreSQL status
docker-compose ps

# Restart PostgreSQL
docker-compose restart postgres
```

**Import Errors**

```bash
# Ensure you're in the project root
cd c:\Users\jnane\OneDrive\Desktop\ai-news-scraper

# Add to PYTHONPATH (PowerShell)
$env:PYTHONPATH += ";$(Get-Location)"

# Or (Bash)
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## Next Steps

1. ✅ Data collection (scrapers working)
2. ✅ Data lake (MinIO Bronze/Silver/Gold)
3. ✅ Batch ingestion (Airflow DAGs)
4. ⏳ Dashboard (Streamlit - future)
5. ⏳ Advanced analytics (ML, NLP - future)

## Contributing

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed development guide.

## License

MIT License - See LICENSE file for details
