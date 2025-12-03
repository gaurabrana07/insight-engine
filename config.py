"""
Configuration for Automated Insight Engine
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys (set via environment variables)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Use Gemini by default (free tier available)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")  # "openai" or "gemini"

# Paths
DATA_DIR = "data"
OUTPUT_DIR = "output"
CHARTS_DIR = "output/charts"
TEMPLATES_DIR = "templates"

# Processing settings
SAMPLE_SIZE = 100000  # For quick processing
CONFIDENCE_THRESHOLD = 70  # Minimum confidence for insights

# Chart settings
CHART_DPI = 150
CHART_WIDTH = 10
CHART_HEIGHT = 5

# Slide settings
MAX_INSIGHTS_PER_SLIDE = 3
MAX_SLIDES = 6
