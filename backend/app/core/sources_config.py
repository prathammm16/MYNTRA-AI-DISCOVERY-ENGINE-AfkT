"""Centralized configuration for verified official Myntra public data sources with scaled pagination parameters."""

from typing import Dict, Any, List


OFFICIAL_SOURCES_CONFIG: Dict[str, Any] = {
    "play_store": {
        "platform_name": "Google Play Store",
        "package_id": "com.myntra.android",
        "official_url": "https://play.google.com/store/apps/details?id=com.myntra.android&hl=en_IN",
        "country": "in",
        "lang": "en",
        "default_target_count": 600,
        "max_target_count": 2000,
        "description": "Official Myntra Fashion Shopping App on Google Play Store India"
    },
    "app_store": {
        "platform_name": "Apple App Store",
        "app_id": "907394059",
        "storefront": "in",
        "official_url": "https://apps.apple.com/in/app/myntra-fashion-shopping-app/id907394059",
        "api_base_url": "https://itunes.apple.com/in/rss/customerreviews/id=907394059/sortBy=mostRecent/json",
        "api_paginated_url_template": "https://itunes.apple.com/in/rss/customerreviews/page={page}/id=907394059/sortBy=mostRecent/json",
        "default_max_pages": 10,
        "description": "Official Myntra Fashion Shopping App on Apple App Store India (up to 10 RSS pages / ~500 reviews)"
    },
    "reddit": {
        "platform_name": "Reddit",
        "subreddits": [
            "r/IndianFashionAddicts",
            "r/TwoXIndia",
            "r/MyntraSucks",
            "r/IndianBeautyDeals",
            "r/IndianStreetwear"
        ],
        "seed_urls": [
            "https://www.reddit.com/r/MyntraSucks/comments/1pemstf/myntra_doesnt_want_me_to_wishlist_the_products/",
            "https://www.reddit.com/r/IndianFashionAddicts/comments/1k4auep/",
            "https://www.reddit.com/r/IndianFashionAddicts/comments/15qphmi/",
            "https://www.reddit.com/r/IndianFashionAddicts/comments/1foesjo/",
            "https://www.reddit.com/r/IndianFashionAddicts/comments/1fjtfv1/",
            "https://www.reddit.com/r/IndianFashionAddicts/comments/1jejtm7/"
        ],
        "discovery_queries": [
            "myntra wishlist",
            "myntra saved for later",
            "myntra buy later",
            "myntra purchase hesitation",
            "myntra size fit issue",
            "myntra fitting issue",
            "myntra product quality",
            "myntra return size issue",
            "online fashion shopping size uncertainty India",
            "fashion shopping purchase decision India",
            "fashion shopping comparison before buying",
            "online fashion shopping reviews before purchase"
        ],
        "description": "Public fashion shopping and wishlist friction discussions across Indian fashion communities."
    }
}
