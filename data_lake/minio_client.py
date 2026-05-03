"""
MODULE 3 - TOI (Khadija)
Data Lake avec MinIO - Stockage des articles bruts
"""
from minio import Minio
from minio.error import S3Error
import json
import os
from datetime import datetime
from typing import Dict, List
import io

class MinIODataLake:
    def __init__(self):
        self.client = Minio(
            "localhost:9005",
            access_key="minioadmin",
            secret_key="minioadmin123",
            secure=False
        )
        self.bronze_bucket = "bronze-articles"
        self._create_bucket_if_not_exists()
    
    def _create_bucket_if_not_exists(self):
        try:
            if not self.client.bucket_exists(self.bronze_bucket):
                self.client.make_bucket(self.bronze_bucket)
                print(f"✅ Bucket '{self.bronze_bucket}' créé")
            else:
                print(f"📦 Bucket '{self.bronze_bucket}' existe déjà")
        except S3Error as e:
            print(f"❌ Erreur bucket: {e}")
    
    def save_article(self, article: Dict, source_type: str = "rss"):
        try:
            date_str = datetime.utcnow().strftime("%Y/%m/%d")
            object_path = f"{source_type}/{date_str}/{article['article_id']}.json"
            
            json_data = json.dumps(article, ensure_ascii=False, indent=2)
            json_bytes = io.BytesIO(json_data.encode('utf-8'))
            
            self.client.put_object(
                bucket_name=self.bronze_bucket,
                object_name=object_path,
                data=json_bytes,
                length=len(json_data.encode('utf-8')),
                content_type="application/json"
            )
            
            print(f"   💾 MinIO: {object_path}")
            return object_path
        except S3Error as e:
            print(f"   ❌ Erreur sauvegarde MinIO: {e}")
            return None
    
    def save_articles_batch(self, articles: List[Dict], source_type: str = "rss"):
        saved_paths = []
        for article in articles:
            path = self.save_article(article, source_type)
            if path:
                saved_paths.append(path)
        print(f"📦 {len(saved_paths)} articles sauvegardés dans MinIO")
        return saved_paths
    
    def list_articles(self, source_type: str = None, limit: int = 100):
        try:
            prefix = f"{source_type}/" if source_type else ""
            objects = self.client.list_objects(self.bronze_bucket, prefix=prefix, recursive=True)
            articles = []
            for obj in objects:
                articles.append({
                    "name": obj.object_name,
                    "size": obj.size,
                    "last_modified": obj.last_modified
                })
                if len(articles) >= limit:
                    break
            return articles
        except S3Error as e:
            print(f"❌ Erreur liste: {e}")
            return []
    
    def get_article(self, object_path: str) -> Dict:
        try:
            response = self.client.get_object(self.bronze_bucket, object_path)
            data = response.read()
            response.close()
            response.release_conn()
            return json.loads(data.decode('utf-8'))
        except S3Error as e:
            print(f"❌ Erreur lecture: {e}")
            return None
    
    def test_connection(self):
        try:
            self.client.list_buckets()
            print("✅ Connexion MinIO réussie sur localhost:9005!")
            return True
        except Exception as e:
            print(f"❌ Connexion MinIO échouée: {e}")
            return False

if __name__ == "__main__":
    lake = MinIODataLake()
    lake.test_connection()