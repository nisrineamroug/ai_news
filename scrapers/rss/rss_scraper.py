import feedparser
import hashlib
import json
import os
from datetime import datetime
import time

RSS_SOURCES = {
    "TechCrunch AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "OpenAI Blog": "https://openai.com/blog/rss.xml",
}

class RSSScraper:
    def __init__(self, output_dir: str = "data/bronze/rss"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def fetch_articles(self, source_name: str, feed_url: str, limit: int = 5):
        print(f"📰 Scraping {source_name}...")
        try:
            feed = feedparser.parse(feed_url)
            articles = []
            for entry in feed.entries[:limit]:
                article_id = hashlib.md5(entry.link.encode()).hexdigest()
                article = {
                    "article_id": article_id,
                    "title": entry.get("title", "No title"),
                    "content": entry.get("summary", ""),
                    "url": entry.link,
                    "source": source_name,
                    "source_type": "rss",
                    "scraped_at": datetime.utcnow().isoformat() + "Z"
                }
                articles.append(article)
            print(f"   ✅ {len(articles)} articles")
            return articles
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
            return []
    
    def run(self):
        print("\n🚀 DÉMARRAGE SCRAPING RSS\n")
        all_articles = []
        for name, url in RSS_SOURCES.items():
            articles = self.fetch_articles(name, url)
            all_articles.extend(articles)
            time.sleep(1)
        print(f"\n🏁 Total: {len(all_articles)} articles")
        return all_articles

if __name__ == "__main__":
    scraper = RSSScraper()
    scraper.run()