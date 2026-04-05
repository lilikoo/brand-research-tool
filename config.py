from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()

# Groq API (무료)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Naver Developers
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "")

# SerpAPI
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")

# Notion
NOTION_TOKEN = os.getenv("NOTION_TOKEN", "")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "")

# Groq model (Llama 3.3 70B - 무료)
GROQ_MODEL = "llama-3.3-70b-versatile"
