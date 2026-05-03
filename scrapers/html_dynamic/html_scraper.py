"""
MODULE 2 - HTML Scraper Amélioré
Scrape des sites IA/Tech avec extraction intelligente
"""
import requests
from bs4 import BeautifulSoup
import hashlib
import json
import os
import time
import re
from datetime import datetime
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse

HTML_SOURCES = {
    "BAIR Blog": {
        "base_url": "https://bair.berkeley.edu",
        "articles_list": "https://bair.berkeley.edu/blog/",
        "article_selector": ".post",
        "title_selector": "h1",
        "content_selector": ".post-content",
        "link_selector": "a[href*='/blog/']"
    },
    "Distill Pub": {
        "base_url": "https://distill.pub",
        "articles_list": "https://distill.pub/",
        "article_selector": "article",
        "title_selector": "h1",
        "content_selector": ".content",
        "link_selector": "a[href*='/']"
    }
}
class ImprovedHTMLScraper:
    def __init__(self, output_dir: str = "data/bronze/html"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def get_article_links(self, source_name: str, config: dict, limit: int = 5) -> List[str]:
        """Récupère les URLs des articles depuis la page liste"""
        print(f"🔍 Récupération des liens depuis {source_name}...")
        
        try:
            response = self.session.get(config["articles_list"], timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            
            links = []
            link_selector = config.get("link_selector", "a")
            
            for a in soup.select(link_selector):
                href = a.get("href", "")
                if not href or href.startswith("#") or href.startswith("javascript:"):
                    continue
                
                full_url = urljoin(config["base_url"], href)
                parsed = urlparse(full_url)
                
                # Filtrer les liens pertinents
                if self._is_article_link(full_url, source_name):
                    if full_url not in links:
                        links.append(full_url)
                
                if len(links) >= limit * 2:  # On prend plus pour filtrer
                    break
            
            # Nettoyer et dédupliquer
            unique_links = []
            for link in links:
                if link not in unique_links and not self._is_homepage(link, config["base_url"]):
                    unique_links.append(link)
            
            unique_links = unique_links[:limit]
            print(f"   ✅ {len(unique_links)} liens trouvés")
            return unique_links
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
            return []
    
    def _is_article_link(self, url: str, source_name: str) -> bool:
        """Détermine si un lien est un article (pas une page catégorie)"""
        exclude_patterns = [
            "category", "tag", "author", "page", "search", 
            "feed", "rss", "xml", "json", "wp-", "admin",
            "login", "signup", "contact", "about", "privacy"
        ]
        url_lower = url.lower()
        
        for pattern in exclude_patterns:
            if pattern in url_lower:
                return False
        
        include_patterns = ["blog", "post", "article", "news", "story"]
        return any(p in url_lower for p in include_patterns) or len(url.split("/")) > 4
    
    def _is_homepage(self, url: str, base_url: str) -> bool:
        """Vérifie si c'est la page d'accueil"""
        parsed_url = urlparse(url)
        parsed_base = urlparse(base_url)
        return parsed_url.path in ["", "/", "/index.html", "/index.php"]
    
    def extract_main_content(self, soup: BeautifulSoup, config: dict) -> str:
        """Extraction intelligente du contenu principal"""
        # Méthode 1: Utiliser le sélecteur configuré
        content_selector = config.get("content_selector", "article, .post, .content, main")
        content_tag = soup.select_one(content_selector)
        
        if content_tag:
            return str(content_tag)
        
        # Méthode 2: Trouver la plus grande div de texte
        candidates = soup.find_all(["div", "article", "section", "main"])
        best_candidate = None
        best_text_len = 0
        
        for candidate in candidates:
            text = candidate.get_text(strip=True)
            text_len = len(text)
            if 500 < text_len < 50000 and text_len > best_text_len:
                # Vérifier que ce n'est pas un menu ou footer
                if not self._is_boilerplate(candidate):
                    best_candidate = candidate
                    best_text_len = text_len
        
        if best_candidate:
            return str(best_candidate)
        
        # Méthode 3: Fallback - retourner tout le body
        body = soup.find("body")
        return str(body) if body else str(soup)
    
    def _is_boilerplate(self, tag) -> bool:
        """Détecte si un tag est du contenu générique (menu, footer, etc.)"""
        boilerplate_classes = ["nav", "menu", "sidebar", "footer", "header", "navigation", "navbar", "breadcrumb"]
        classes = tag.get("class", [])
        for cls in classes:
            if any(bp in cls.lower() for bp in boilerplate_classes):
                return True
        return False
    
    def scrape_article(self, url: str, source_name: str, config: dict) -> Optional[Dict]:
        """Scrape un article avec extraction améliorée"""
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            
            # Supprimer les éléments indésirables
            for unwanted in soup.select("script, style, nav, footer, header, .nav, .sidebar, .menu, iframe, .advertisement"):
                unwanted.decompose()
            
            # Titre
            title = self._extract_title(soup, config)
            
            # Contenu HTML (version améliorée)
            raw_html = self.extract_main_content(soup, config)
            
            # Métadonnées enrichies
            article_id = hashlib.md5(url.encode()).hexdigest()
            author = self._extract_author(soup)
            published_date = self._extract_date(soup)
            description = self._extract_meta_description(soup)
            keywords = self._extract_keywords(soup)
            
            article = {
                "article_id": article_id,
                "title": title,
                "content": raw_html,
                "raw_html": True,
                "url": url,
                "source": source_name,
                "source_type": "html",
                "author": author,
                "published_date": published_date,
                "description": description,
                "keywords": keywords,
                "category": self._detect_category(title + " " + description),
                "scraped_at": datetime.utcnow().isoformat() + "Z"
            }
            return article
            
        except Exception as e:
            print(f"   ⚠️ Erreur sur {url[:60]}...: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup, config: dict) -> str:
        """Extrait le titre de l'article"""
        # Essayer le sélecteur configuré
        title_tag = soup.select_one(config.get("title_selector", "h1"))
        if title_tag:
            return title_tag.get_text(strip=True)
        
        # Essayer les balises standard
        for selector in ["h1", "h1.entry-title", ".post-title", ".article-title", "title"]:
            tag = soup.select_one(selector)
            if tag:
                text = tag.get_text(strip=True)
                if len(text) > 3 and len(text) < 500:
                    return text
        
        return "No title found"
    
    def _extract_author(self, soup: BeautifulSoup) -> str:
        """Extrait l'auteur"""
        selectors = [
            '[rel="author"]', '.author', '.byline', '.writer',
            '.post-author', '.article-author', 'meta[name="author"]'
        ]
        for sel in selectors:
            if sel.startswith('meta'):
                tag = soup.select_one(sel)
                if tag and tag.get("content"):
                    return tag["content"]
            else:
                elem = soup.select_one(sel)
                if elem:
                    return elem.get_text(strip=True)
        return "Unknown"
    
    def _extract_date(self, soup: BeautifulSoup) -> str:
        """Extrait la date de publication"""
        selectors = [
            'time', '[datetime]', '.published', '.date',
            '.post-date', '.article-date', 'meta[property="article:published_time"]'
        ]
        for sel in selectors:
            if sel.startswith('meta'):
                tag = soup.select_one(sel)
                if tag and tag.get("content"):
                    return tag["content"]
            else:
                elem = soup.select_one(sel)
                if elem:
                    if elem.get("datetime"):
                        return elem["datetime"]
                    text = elem.get_text(strip=True)
                    if text:
                        return text
        return datetime.utcnow().isoformat() + "Z"
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extrait la meta description"""
        meta = soup.find("meta", attrs={"name": "description"})
        if meta and meta.get("content"):
            return meta["content"][:500]
        meta = soup.find("meta", attrs={"property": "og:description"})
        if meta and meta.get("content"):
            return meta["content"][:500]
        return ""
    
    def _extract_keywords(self, soup: BeautifulSoup) -> str:
        """Extrait les mots-clés"""
        meta = soup.find("meta", attrs={"name": "keywords"})
        if meta and meta.get("content"):
            return meta["content"]
        return ""
    
    def _detect_category(self, text: str) -> str:
        """Détecte la catégorie de l'article"""
        text_lower = text.lower()
        categories = {
            "LLM": ["gpt", "llm", "large language", "chatgpt", "bard", "claude", "gemini", "llama"],
            "Computer Vision": ["vision", "image", "cnn", "diffusion", "stable diffusion", "dall-e"],
            "AI Ethics": ["ethics", "bias", "safety", "alignment", "responsible", "fairness"],
            "Hardware": ["gpu", "chip", "nvidia", "amd", "hardware", "tpu", "processor"],
            "Robotics": ["robot", "automation", "drone", "physical ai", "manipulation"],
            "NLP": ["nlp", "transformer", "bert", "sentiment", "language model"]
        }
        for cat, keywords in categories.items():
            if any(kw in text_lower for kw in keywords):
                return cat
        return "General AI"
    
    def save_article(self, article: Dict):
        """Sauvegarde l'article en local"""
        date_str = datetime.utcnow().strftime("%Y-%m-%d")
        filename = f"{self.output_dir}/{article['article_id']}_{date_str}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)
        return filename
    
    def run(self, limit_per_source: int = 3):
        """Exécute le scraping HTML"""
        print("\n" + "="*60)
        print("🌐 SCRAPING HTML AMÉLIORÉ - Module 2")
        print("="*60)
        
        all_articles = []
        
        for source_name, config in HTML_SOURCES.items():
            print(f"\n📌 Source: {source_name}")
            
            links = self.get_article_links(source_name, config, limit_per_source)
            
            for idx, url in enumerate(links):
                print(f"   📄 [{idx+1}/{len(links)}] Scraping...")
                article = self.scrape_article(url, source_name, config)
                
                if article:
                    filename = self.save_article(article)
                    print(f"      💾 Sauvegardé: {article['title'][:50]}...")
                    all_articles.append(article)
                else:
                    print(f"      ❌ Échec du scraping")
                
                time.sleep(2)  # Pause respectueuse
        
        print("\n" + "="*60)
        print(f"🏁 SCRAPING TERMINÉ! {len(all_articles)} articles récupérés")
        print("="*60)
        
        return all_articles

if __name__ == "__main__":
    scraper = ImprovedHTMLScraper()
    scraper.run(limit_per_source=2)  # Limite à 2 articles par source pour test