"""
Pipeline complet: HTML Scraper → MinIO → Nettoyage amélioré → Langue
"""
import sys
sys.path.append('.')

from scrapers.html_dynamic.html_scraper import ImprovedHTMLScraper
from data_lake.minio_client import MinIODataLake
from processors.cleaner.text_cleaner import TextCleaner
from processors.language.lang_detector import LanguageDetector
import json
import os
from datetime import datetime, timezone

print("="*60)
print("🚀 PIPELINE HTML COMPLET - Module 2 + Améliorations")
print("="*60)

# 1. Scraper HTML
print("\n📡 ÉTAPE 1: Scraping HTML")
scraper = ImprovedHTMLScraper()
articles_bronze = scraper.run(limit_per_source=2)

# 2. Sauvegarde dans MinIO
print("\n💾 ÉTAPE 2: Sauvegarde dans MinIO")
lake = MinIODataLake()
lake.save_articles_batch(articles_bronze, source_type="html")

# 3. Nettoyage amélioré
print("\n🧹 ÉTAPE 3: Nettoyage amélioré")
cleaner = TextCleaner()
silver_articles = []

for article in articles_bronze:
    silver = cleaner.process_article(article)
    valid, msg = cleaner.validate_silver(silver)
    if valid:
        silver_articles.append(silver)
        print(f"   ✅ {silver['title'][:40]}... ({silver['word_count']} mots)")
    else:
        print(f"   ⚠️ Rejeté: {msg}")

print(f"\n   📊 {len(silver_articles)}/{len(articles_bronze)} articles valides")

# 4. Filtrage langue
print("\n🌍 ÉTAPE 4: Filtrage par langue")
detector = LanguageDetector(target_languages=['en'])
kept_articles, rejected = detector.filter_batch(silver_articles)

# 5. Sauvegarde finale
print("\n💾 ÉTAPE 5: Sauvegarde finale")
os.makedirs("data/silver", exist_ok=True)
from datetime import timezone
timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M-%S")
filename = f"data/silver/html_articles_{timestamp}.json"

with open(filename, "w", encoding='utf-8') as f:
    json.dump(kept_articles, f, ensure_ascii=False, indent=2)

print(f"\n📁 Fichier sauvegardé: {filename}")

print("\n" + "="*60)
print(f"🎯 RÉSULTAT FINAL: {len(kept_articles)} articles HTML valides")
print("="*60)

# Afficher un résumé
if kept_articles:
    print("\n📊 RÉSUMÉ DES ARTICLES:")
    for article in kept_articles:
        print(f"   - {article['title'][:50]}... ({article['source']}) - {article['word_count']} mots")