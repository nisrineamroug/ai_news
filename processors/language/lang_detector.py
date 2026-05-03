"""
MODULE 5 - TOI (Khadija)
Détection de langue et filtrage
"""
from langdetect import detect
from langdetect.lang_detect_exception import LangDetectException
from typing import Dict, Tuple

class LanguageDetector:
    def __init__(self, target_languages: list = None):
        self.target_languages = target_languages or ['en', 'fr']
    
    def detect_language(self, text: str) -> Tuple[str, float]:
        if not text or len(text.strip()) < 20:
            return "unknown", 0.0
        try:
            sample = text[:500]
            lang = detect(sample)
            confidence = 0.8 if len(sample) > 100 else 0.5
            return lang, confidence
        except LangDetectException:
            return "unknown", 0.0
    
    def is_target_language(self, text: str) -> Tuple[bool, str]:
        lang, confidence = self.detect_language(text)
        is_accepted = lang in self.target_languages and confidence > 0.5
        return is_accepted, lang
    
    def filter_article(self, silver_article: Dict) -> Tuple[bool, Dict]:
        text_to_analyze = silver_article.get("title", "") + " " + silver_article.get("clean_content", "")
        is_accepted, detected_lang = self.is_target_language(text_to_analyze)
        
        silver_article["detected_language"] = detected_lang
        silver_article["language_accepted"] = is_accepted
        
        return is_accepted, silver_article
    
    def filter_batch(self, silver_articles: list) -> Tuple[list, list]:
        kept = []
        rejected = []
        for article in silver_articles:
            is_accepted, enriched = self.filter_article(article)
            if is_accepted:
                kept.append(enriched)
            else:
                rejected.append(enriched)
        print(f"🌍 Filtrage langue: {len(kept)} gardés, {len(rejected)} rejetés")
        return kept, rejected

if __name__ == "__main__":
    detector = LanguageDetector(target_languages=['en', 'fr'])
    
    test_articles = [
        {"title": "GPT-5 Released", "clean_content": "OpenAI announced the release of GPT-5 with revolutionary capabilities that will change the world of artificial intelligence forever."},
        {"title": "Le futur de l'IA", "clean_content": "L'intelligence artificielle transforme notre quotidien et va révolutionner tous les secteurs d'activité dans les années à venir."},
        {"title": "テスト記事", "clean_content": "これはテストですこれはテストですこれはテストです"},
    ]
    
    for article in test_articles:
        is_accepted, enriched = detector.filter_article(article)
        print(f"Titre: {article['title'][:30]} → Accepté: {is_accepted} (Langue: {enriched.get('detected_language')})")