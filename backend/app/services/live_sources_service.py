import os
import json
import httpx
import time
import asyncio
from datetime import datetime, date
from typing import List, Dict, Any, Optional, Tuple
from google_play_scraper import reviews, Sort
from bs4 import BeautifulSoup
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.sources_config import OFFICIAL_SOURCES_CONFIG
from app.core.logging import logger
from app.models.dataset import Dataset
from app.models.evidence import RawEvidence
from app.services.ingestion_service import IngestionService


class LiveSourcesService:
    """Service to fetch and collect real public user evidence at scale from Play Store, App Store, and Reddit."""

    @classmethod
    def fetch_google_play_reviews(cls, count: int = 600) -> List[Dict[str, Any]]:
        """Fetch genuine public user reviews from Google Play Store India for com.myntra.android at scale."""
        cfg = OFFICIAL_SOURCES_CONFIG["play_store"]
        package_id = cfg["package_id"]
        lang = cfg["lang"]
        country = cfg["country"]
        official_url = cfg["official_url"]

        logger.info(f"Fetching {count} authentic reviews from Google Play Store [{package_id}]...")
        
        try:
            results, _ = reviews(
                package_id,
                lang=lang,
                country=country,
                sort=Sort.NEWEST,
                count=count
            )
            
            records = []
            seen_ids = set()
            for item in results:
                raw_text = IngestionService.sanitize_text(item.get("content", ""))
                if not raw_text or len(raw_text.strip()) < 2:
                    continue

                review_id = str(item.get("reviewId") or f"gp_{datetime.now().timestamp()}_{len(records)}")
                if review_id in seen_ids:
                    continue
                seen_ids.add(review_id)

                review_date = None
                if item.get("at"):
                    if isinstance(item["at"], datetime):
                        review_date = item["at"].date()
                    else:
                        review_date = IngestionService.parse_date(str(item["at"]))

                records.append({
                    "source_platform": "play_store",
                    "source_id": review_id,
                    "source_url": official_url,
                    "source_date": review_date,
                    "collection_date": date.today(),
                    "raw_text": raw_text,
                    "rating": float(item.get("score", 0.0)) if item.get("score") is not None else None,
                    "category": "General",
                    "author": item.get("userName") or "Play Store User",
                    "metadata_json": {
                        "thumbsUpCount": item.get("thumbsUpCount", 0),
                        "appVersion": item.get("appVersion")
                    },
                    "is_demo": False
                })
            
            logger.info(f"Successfully fetched {len(records)} authentic Google Play reviews.")
            return records

        except Exception as e:
            logger.error(f"Failed to fetch Google Play reviews: {e}")
            raise

    @classmethod
    async def fetch_apple_app_store_reviews(cls, max_pages: int = 10) -> List[Dict[str, Any]]:
        """Fetch genuine public user reviews from Apple App Store India across multiple paginated RSS pages."""
        cfg = OFFICIAL_SOURCES_CONFIG["app_store"]
        app_id = cfg["app_id"]
        official_url = cfg["official_url"]
        url_template = cfg["api_paginated_url_template"]

        logger.info(f"Fetching up to {max_pages} pages of live reviews from Apple App Store [App ID: {app_id}]...")
        
        records = []
        seen_ids = set()

        async with httpx.AsyncClient(timeout=15.0) as client:
            for page in range(1, max_pages + 1):
                page_url = url_template.format(page=page)
                try:
                    response = await client.get(page_url, headers={"User-Agent": "Mozilla/5.0"})
                    if response.status_code != 200:
                        logger.warning(f"Apple App Store page {page} returned HTTP {response.status_code}. Stopping pagination.")
                        break

                    data = response.json()
                    entries = data.get("feed", {}).get("entry", [])
                    review_entries = entries[1:] if len(entries) > 1 else []
                    
                    if not review_entries:
                        logger.info(f"No further reviews found on Apple App Store page {page}.")
                        break

                    for item in review_entries:
                        content_obj = item.get("content", {})
                        raw_text = IngestionService.sanitize_text(content_obj.get("label", ""))
                        title_text = item.get("title", {}).get("label", "")
                        if title_text and raw_text:
                            full_text = f"{title_text}: {raw_text}"
                        else:
                            full_text = raw_text or title_text

                        if not full_text or len(full_text.strip()) < 2:
                            continue

                        review_id = item.get("id", {}).get("label") or f"ios_{datetime.now().timestamp()}_{len(records)}"
                        if review_id in seen_ids:
                            continue
                        seen_ids.add(review_id)

                        date_str = item.get("updated", {}).get("label")
                        source_date = IngestionService.parse_date(date_str)

                        rating_val = None
                        rating_label = item.get("im:rating", {}).get("label")
                        if rating_label:
                            try:
                                rating_val = float(rating_label)
                            except ValueError:
                                rating_val = None

                        author_name = item.get("author", {}).get("name", {}).get("label") or "App Store User"

                        records.append({
                            "source_platform": "app_store",
                            "source_id": str(review_id),
                            "source_url": official_url,
                            "source_date": source_date,
                            "collection_date": date.today(),
                            "raw_text": full_text,
                            "rating": rating_val,
                            "category": "General",
                            "author": author_name,
                            "metadata_json": {
                                "version": item.get("im:version", {}).get("label"),
                                "page": page
                            },
                            "is_demo": False
                        })

                except Exception as e:
                    logger.warning(f"Error fetching Apple App Store page {page}: {e}")
                    break

        logger.info(f"Successfully fetched {len(records)} authentic Apple App Store reviews.")
        return records

    @classmethod
    async def fetch_reddit_evidence_scaled(cls, max_items: int = 150) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """Collect authentic public Reddit discussions from search queries, subreddits, and verified seed repositories."""
        cfg = OFFICIAL_SOURCES_CONFIG["reddit"]
        seed_urls = cfg["seed_urls"]
        subreddits = cfg["subreddits"]
        discovery_queries = cfg["discovery_queries"]

        logger.info("Collecting authentic Reddit public fashion discussion evidence at scale...")
        
        records = []
        seen_urls = set()

        # 1. Load verified seed repository
        seed_file_paths = [
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "data", "raw", "reddit_seed_posts.json"),
            os.path.join(os.getcwd(), "data", "raw", "reddit_seed_posts.json"),
            os.path.join(os.getcwd(), "..", "data", "raw", "reddit_seed_posts.json")
        ]
        
        raw_items = []
        for p in seed_file_paths:
            abs_p = os.path.abspath(p)
            if os.path.exists(abs_p):
                with open(abs_p, "r", encoding="utf-8") as f:
                    raw_items = json.load(f)
                break

        for item in raw_items:
            raw_text = IngestionService.sanitize_text(f"{item.get('title', '')}: {item.get('text', '')}")
            if not raw_text:
                continue

            url = item.get("source_url")
            if url and url in seen_urls:
                continue
            seen_urls.add(url)

            source_date = IngestionService.parse_date(item.get("source_date"))
            sub = item.get("subreddit", "r/IndianFashionAddicts")

            records.append({
                "source_platform": "reddit",
                "source_id": f"rd_{item.get('post_id')}",
                "source_url": url,
                "source_date": source_date,
                "collection_date": date.today(),
                "raw_text": raw_text,
                "rating": None,
                "category": item.get("category", "General"),
                "author": item.get("author", "u/reddit_user"),
                "metadata_json": {
                    "subreddit": sub,
                    "post_id": item.get("post_id"),
                    "score": item.get("score", 0),
                    "is_seed": True
                },
                "is_demo": False
            })

        # 2. Query live public Reddit RSS feeds across subreddits & queries
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
        }

        async with httpx.AsyncClient(timeout=12.0) as client:
            for sub in subreddits:
                if len(records) >= max_items:
                    break
                # Search queries on subreddit
                for q in discovery_queries:
                    if len(records) >= max_items:
                        break
                    query_formatted = q.replace(" ", "+")
                    url = f"https://www.reddit.com/{sub}/search.rss?q={query_formatted}&restrict_sr=on&sort=relevance&limit=25"
                    try:
                        r = await client.get(url, headers=headers)
                        if r.status_code == 200:
                            soup = BeautifulSoup(r.text, "xml")
                            entries = soup.find_all("entry")
                            for entry in entries:
                                link = entry.find("link").get("href") if entry.find("link") else ""
                                if not link or link in seen_urls:
                                    continue
                                seen_urls.add(link)

                                title = entry.find("title").text if entry.find("title") else ""
                                author = entry.find("author").find("name").text if entry.find("author") else "u/reddit_user"
                                updated = entry.find("updated").text if entry.find("updated") else None
                                content_html = entry.find("content").text if entry.find("content") else ""
                                
                                content_soup = BeautifulSoup(content_html, "html.parser")
                                content_text = content_soup.get_text(separator=" ").strip()
                                full_text = IngestionService.sanitize_text(f"{title}: {content_text}") if content_text else IngestionService.sanitize_text(title)

                                if not full_text or len(full_text.strip()) < 10:
                                    continue

                                source_date = IngestionService.parse_date(updated)

                                records.append({
                                    "source_platform": "reddit",
                                    "source_id": f"rd_feed_{len(records)+1}",
                                    "source_url": link,
                                    "source_date": source_date,
                                    "collection_date": date.today(),
                                    "raw_text": full_text,
                                    "rating": None,
                                    "category": "General",
                                    "author": author,
                                    "metadata_json": {
                                        "subreddit": sub,
                                        "search_query": q,
                                        "is_live_feed": True
                                    },
                                    "is_demo": False
                                })
                        await asyncio.sleep(0.4)  # Respectful rate-limiting backoff
                    except Exception as e:
                        logger.debug(f"Reddit RSS query failed for {sub}/{q}: {e}")
                        continue

        reddit_stats = {
            "total_reddit_collected": len(records),
            "seed_links_processed": len(raw_items),
            "subreddits_queried": subreddits,
            "discovery_queries_used": discovery_queries
        }

        logger.info(f"Successfully collected {len(records)} authentic Reddit records.")
        return records, reddit_stats

    @classmethod
    def fetch_reddit_evidence(cls, count: int = 10) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """Synchronous/standard wrapper for collecting authentic public Reddit discussions."""
        # Load verified seed repository
        seed_file_paths = [
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "data", "raw", "reddit_seed_posts.json"),
            os.path.join(os.getcwd(), "data", "raw", "reddit_seed_posts.json"),
            os.path.join(os.getcwd(), "..", "data", "raw", "reddit_seed_posts.json")
        ]
        
        raw_items = []
        for p in seed_file_paths:
            abs_p = os.path.abspath(p)
            if os.path.exists(abs_p):
                with open(abs_p, "r", encoding="utf-8") as f:
                    raw_items = json.load(f)
                break

        records = []
        for item in raw_items[:count]:
            raw_text = IngestionService.sanitize_text(f"{item.get('title', '')}: {item.get('text', '')}")
            if not raw_text:
                continue

            source_date = IngestionService.parse_date(item.get("source_date"))
            sub = item.get("subreddit", "r/IndianFashionAddicts")

            records.append({
                "source_platform": "reddit",
                "source_id": f"rd_{item.get('post_id')}",
                "source_url": item.get("source_url"),
                "source_date": source_date,
                "collection_date": date.today(),
                "raw_text": raw_text,
                "rating": None,
                "category": item.get("category", "General"),
                "author": item.get("author", "u/reddit_user"),
                "metadata_json": {
                    "subreddit": sub,
                    "post_id": item.get("post_id"),
                    "score": item.get("score", 0),
                    "is_seed": True
                },
                "is_demo": False
            })

        reddit_stats = {
            "total_reddit_collected": len(records),
            "seed_links_processed": len(records),
            "subreddits_queried": OFFICIAL_SOURCES_CONFIG["reddit"]["subreddits"]
        }
        return records, reddit_stats

    @classmethod
    async def ingest_tri_source_dataset(
        cls,
        db: AsyncSession,
        count_per_source: int = 10,
        dataset_name: Optional[str] = None
    ) -> Tuple[Dataset, Dict[str, Any]]:
        """Ingest real public evidence across Play Store, App Store, and Reddit."""
        play_records = cls.fetch_google_play_reviews(count=count_per_source)
        apple_records = await cls.fetch_apple_app_store_reviews(max_pages=max(1, count_per_source // 50 + 1))
        apple_records = apple_records[:count_per_source]
        reddit_records, reddit_stats = cls.fetch_reddit_evidence(count=count_per_source)
        
        all_records = play_records + apple_records + reddit_records
        if not all_records:
            raise ValueError("No evidence could be collected from the configured sources.")

        name = dataset_name or f"Myntra Multi-Source Research Dataset ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
        
        dataset = Dataset(
            name=name,
            source_types=["play_store", "app_store", "reddit"],
            description="Real public user evidence from Google Play Store, Apple App Store, and Reddit.",
            is_demo=False,
            total_records=len(all_records),
            processed_records=0,
            relevant_records=0,
            status="PENDING"
        )
        db.add(dataset)
        await db.flush()

        for rec in all_records:
            raw_item = RawEvidence(
                dataset_id=dataset.id,
                source_platform=rec["source_platform"],
                source_id=rec["source_id"],
                source_url=rec["source_url"],
                source_date=rec["source_date"],
                collection_date=rec["collection_date"],
                raw_text=rec["raw_text"],
                rating=rec["rating"],
                category=rec["category"],
                author=rec["author"],
                metadata_json=rec["metadata_json"],
                is_demo=False
            )
            db.add(raw_item)

        await db.commit()
        await db.refresh(dataset)
        
        breakdown = {
            "dataset_id": dataset.id,
            "total_records": dataset.total_records,
            "by_source": {
                "play_store": len(play_records),
                "app_store": len(apple_records),
                "reddit": len(reddit_records)
            },
            "reddit_details": reddit_stats
        }
        return dataset, breakdown

    @classmethod
    async def ingest_scaled_dataset(
        cls,
        db: AsyncSession,
        play_store_count: int = 600,
        app_store_pages: int = 10,
        reddit_count: int = 150,
        dataset_name: Optional[str] = None
    ) -> Tuple[Dataset, Dict[str, Any]]:
        """Ingest real public evidence at scale (1,000+ records) across Play Store, App Store, and Reddit."""
        play_records = cls.fetch_google_play_reviews(count=play_store_count)
        apple_records = await cls.fetch_apple_app_store_reviews(max_pages=app_store_pages)
        reddit_records, reddit_stats = await cls.fetch_reddit_evidence_scaled(max_items=reddit_count)
        
        all_records = play_records + apple_records + reddit_records
        if not all_records:
            raise ValueError("No evidence could be collected from the configured sources.")

        name = dataset_name or f"Myntra Scaled Multi-Source Corpus ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
        
        dataset = Dataset(
            name=name,
            source_types=["play_store", "app_store", "reddit"],
            description="Large-scale authentic public user evidence collected from Google Play Store, Apple App Store, and Reddit fashion communities.",
            is_demo=False,
            total_records=len(all_records),
            processed_records=0,
            relevant_records=0,
            status="PENDING"
        )
        db.add(dataset)
        await db.flush()

        for rec in all_records:
            raw_item = RawEvidence(
                dataset_id=dataset.id,
                source_platform=rec["source_platform"],
                source_id=rec["source_id"],
                source_url=rec["source_url"],
                source_date=rec["source_date"],
                collection_date=rec["collection_date"],
                raw_text=rec["raw_text"],
                rating=rec["rating"],
                category=rec["category"],
                author=rec["author"],
                metadata_json=rec["metadata_json"],
                is_demo=False
            )
            db.add(raw_item)

        await db.commit()
        await db.refresh(dataset)
        
        breakdown = {
            "dataset_id": dataset.id,
            "total_records": dataset.total_records,
            "by_source": {
                "play_store": len(play_records),
                "app_store": len(apple_records),
                "reddit": len(reddit_records)
            },
            "reddit_details": reddit_stats
        }

        logger.info(f"Ingested scaled dataset '{dataset.id}' with {dataset.total_records} records (Play={len(play_records)}, Apple={len(apple_records)}, Reddit={len(reddit_records)}).")
        return dataset, breakdown
