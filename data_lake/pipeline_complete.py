"""
Pipeline complet - Version sans MinIO (disque plein)
"""
import sys
sys.path.append('.')

from scrapers.rss.rss_scraper import RSSScraper
from processors.cleaner.text_cleaner import TextCleaner
from processors.language.lang_detector import LanguageDetector
import json
import os
from datetime import datetime, timezone

print("="*60)
print("🚀 PIPELINE COMPLET - Version sans MinIO")
print("="*60)

# 1. Scraper
print("\n📡 ÉTAPE 1: Scraping RSS")
scraper = RSSScraper()
articles_bronze = scraper.run()

print("\n⏭️ ÉTAPE 2: MinIO désactivé (disque plein)")

# 3. Nettoyage → Silver
print("\n🧹 ÉTAPE 3: Nettoyage Bronze → Silver")
cleaner = TextCleaner()
silver_articles = []
for article in articles_bronze:
    silver = cleaner.process_article(article)
    valid, msg = cleaner.validate_silver(silver)
    if valid:
        silver_articles.append(silver)
    else:
        print(f"   ⚠️ Rejeté: {msg}")

print(f"   ✅ {len(silver_articles)} articles silver valides")

# 4. Filtrage par langue
print("\n🌍 ÉTAPE 4: Filtrage par langue")
detector = LanguageDetector(target_languages=['en'])
kept_articles, rejected = detector.filter_batch(silver_articles)

# 5. Sauvegarde finale
print("\n💾 ÉTAPE 5: Sauvegarde des articles silver")
os.makedirs("data/silver", exist_ok=True)
timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M-%S")
filename = f"data/silver/final_articles_{timestamp}.json"

with open(filename, "w", encoding='utf-8') as f:
    json.dump(kept_articles, f, ensure_ascii=False, indent=2)

print(f"\n📁 Fichier sauvegardé: {filename}")

print("\n" + "="*60)
print(f"🎯 RÉSULTAT FINAL: {len(kept_articles)} articles sur {len(articles_bronze)} bruts")
print("="*60)