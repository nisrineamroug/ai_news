"""
MODULE 4 - TOI (Khadija) - CORRIGÉ & AMÉLIORÉ
Nettoyage des articles - Bronze vers Silver
"""
import re
from bs4 import BeautifulSoup
from typing import Dict, Tuple
import html
from datetime import datetime, timezone

class TextCleaner:
    def __init__(self):
        self.min_word_count = 50
    
    def clean_html(self, raw_html: str) -> str:
        """Supprime toutes les balises HTML et extrait le texte"""
        if not raw_html:
            return ""
        
        if not raw_html.strip().startswith("<"):
            return raw_html
        
        try:
            soup = BeautifulSoup(raw_html, "html.parser")
            
            # Supprimer les éléments indésirables
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            
            text = soup.get_text()
            text = re.sub(r'\s+', ' ', text)
            return text.strip()
        except:
            text = re.sub(r'<[^>]+>', ' ', raw_html)
            text = html.unescape(text)
            return re.sub(r'\s+', ' ', text).strip()
    
    def normalize_text(self, text: str) -> str:
        """Normalisation du texte"""
        if not text:
            return ""
        text = re.sub(r'[^\w\s\.\,\!\?\-\'\"]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def remove_boilerplate(self, text: str) -> str:
        """Supprime les textes génériques"""
        patterns = [
            r'subscribe to our newsletter',
            r'click here to subscribe',
            r'cookie policy',
            r'privacy policy',
            r'terms of service',
            r'all rights reserved',
            r'© 20\d{2}'
        ]
        for pattern in patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        return text
    
    def extract_metadata(self, text: str) -> Dict:
        words = text.split()
        word_count = len(words)
        return {
            "word_count": word_count,
            "char_count": len(text),
            "is_valid": word_count >= self.min_word_count
        }
    
    # ========== NOUVELLES MÉTHODES AMÉLIORÉES ==========
    
    def extract_article_text(self, html_content: str) -> str:
        """Extraction intelligente du texte principal d'un article"""
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, "html.parser")
        
        # Supprimer les éléments indésirables
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", 
                         "iframe", "noscript", "meta", "link", "button", "form"]):
            tag.decompose()
        
        # Essayer de trouver le contenu principal avec des sélecteurs communs
        content_selectors = [
            "article", ".post-content", ".entry-content", ".article-content",
            ".post-body", ".content", "main", ".blog-post", ".post"
        ]
        
        main_content = None
        for selector in content_selectors:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        if not main_content:
            # Trouver la div avec le plus de texte
            candidates = soup.find_all(["div", "section"])
            best = None
            best_len = 0
            for candidate in candidates:
                text = candidate.get_text(strip=True)
                if 300 < len(text) < 50000 and len(text) > best_len:
                    best = candidate
                    best_len = len(text)
            main_content = best if best else soup
        
        return str(main_content)
    
    def clean_article_complete(self, bronze_article: Dict) -> Dict:
        """Version complète du nettoyage avec extraction intelligente"""
        raw_content = bronze_article.get("content", "")
        
        # Extraction intelligente du contenu
        if bronze_article.get("raw_html", False):
            content_html = self.extract_article_text(raw_content)
        else:
            content_html = raw_content
        
        # Nettoyage HTML
        clean_text = self.clean_html(content_html)
        clean_text = self.normalize_text(clean_text)
        clean_text = self.remove_boilerplate(clean_text)
        
        # Métadonnées
        metadata = self.extract_metadata(clean_text)
        
        return {
            "article_id": bronze_article.get("article_id", ""),
            "title": self.normalize_text(bronze_article.get("title", "")),
            "clean_content": clean_text,
            "url": bronze_article.get("url", ""),
            "source": bronze_article.get("source", ""),
            "source_type": bronze_article.get("source_type", "unknown"),
            "author": bronze_article.get("author", "Unknown"),
            "published_date": bronze_article.get("published_date", ""),
            "description": bronze_article.get("description", ""),
            "keywords": bronze_article.get("keywords", ""),
            "word_count": metadata["word_count"],
            "is_valid": metadata["is_valid"],
            "processed_at": self._get_timestamp()
        }
    
    # ========== MÉTHODE PRINCIPALE ==========
    
    def process_article(self, bronze_article: Dict) -> Dict:
        """Transforme un article Bronze → Silver (version améliorée)"""
        return self.clean_article_complete(bronze_article)
    
    def _get_timestamp(self) -> str:
        """Retourne un timestamp UTC (sans warning)"""
        return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    
    def validate_silver(self, silver_article: Dict) -> Tuple[bool, str]:
        if not silver_article.get("clean_content"):
            return False, "Contenu vide"
        if not silver_article["is_valid"]:
            return False, f"Trop court ({silver_article['word_count']} mots)"
        if not silver_article.get("title"):
            return False, "Titre manquant"
        if len(silver_article["title"]) < 3:
            return False, "Titre trop court"
        return True, "Valide"

if __name__ == "__main__":
    cleaner = TextCleaner()
    
    # Test 1: Article simple
    test_article = {
        "article_id": "test123",
        "title": "  GPT-5: The Future of AI  ",
        "content": "<p>This is a <b>test</b> article about AI.</p><script>alert('hi')</script>",
        "url": "https://test.com",
        "source": "Test",
        "source_type": "test",
        "author": "John",
        "raw_html": False
    }
    
    print("="*50)
    print("🧪 TEST DU MODULE 4 AMÉLIORÉ")
    print("="*50)
    
    silver = cleaner.process_article(test_article)
    print("\n📄 Article Silver:")
    print(f"   Titre: {silver['title']}")
    print(f"   Contenu nettoyé: {silver['clean_content']}")
    print(f"   Mots: {silver['word_count']}")
    print(f"   Valide: {silver['is_valid']}")
    
    valid, msg = cleaner.validate_silver(silver)
    print(f"\n✅ Validation: {valid} - {msg}")
    
    # Test 2: Article HTML avec contenu réel simulé
    print("\n" + "-"*50)
    print("🧪 TEST AVEC CONTENU HTML RICHE")
    print("-"*50)
    
    test_article_html = {
        "article_id": "test456",
        "title": "  Understanding Transformers in Deep Learning  ",
        "content": """
        <html>
            <header>Navigation Menu</header>
            <article>
                <h1>Understanding Transformers</h1>
                <p>Transformers are a type of neural network architecture that has revolutionized natural language processing.</p>
                <p>They were introduced in the paper "Attention is All You Need" by Vaswani et al. in 2017.</p>
                <p>The key innovation is the attention mechanism, which allows the model to weigh the importance of different words in a sequence.</p>
            </article>
            <footer>© 2024 All rights reserved. Subscribe to our newsletter.</footer>
        </html>
        """,
        "url": "https://example.com/transformers",
        "source": "AI Blog",
        "source_type": "html",
        "author": "Jane Doe",
        "published_date": "2024-01-15",
        "raw_html": True
    }
    
    silver2 = cleaner.process_article(test_article_html)
    print(f"\n📄 Titre: {silver2['title']}")
    print(f"   Contenu: {silver2['clean_content'][:150]}...")
    print(f"   Mots: {silver2['word_count']}")
    print(f"   Auteur: {silver2['author']}")
    
    valid2, msg2 = cleaner.validate_silver(silver2)
    print(f"   Validation: {valid2} - {msg2}")
    
    print("\n" + "="*50)
    print("✅ Module 4 corrigé et amélioré - OK!")
    print("="*50)