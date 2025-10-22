"""
Configuration and constants for the Property Analysis MCP Server.

This module manages API keys, application settings, and constants used throughout
the server implementation.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from enum import Enum


# Character limit for responses to prevent overwhelming the LLM context
CHARACTER_LIMIT = 25000

# Default pagination settings
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Cache expiration times (in seconds)
CACHE_TTL_PROPERTY_DETAILS = 86400  # 24 hours
CACHE_TTL_MARKET_DATA = 3600  # 1 hour
CACHE_TTL_NEIGHBORHOOD_DATA = 43200  # 12 hours
CACHE_TTL_RISK_DATA = 604800  # 7 days
CACHE_TTL_COMPARABLE_SALES = 3600  # 1 hour

# Rate limiting (requests per minute)
RATE_LIMIT_ZILLOW = 10
RATE_LIMIT_DOMAIN = 30
RATE_LIMIT_CENSUS = 60
RATE_LIMIT_SCRAPER = 5

# API endpoints
ZILLOW_API_BASE = "https://api.zillow.com/v1"
DOMAIN_API_BASE = "https://api.domain.com.au/v1"
REALTOR_API_BASE = "https://realtor-com4.p.rapidapi.com"
CENSUS_API_BASE = "https://api.census.gov/data"
WALKSCORE_API_BASE = "https://api.walkscore.com/score"
FEMA_API_BASE = "https://hazards.fema.gov/gis/nfhl/rest/services"
FBI_CRIME_API_BASE = "https://api.usa.gov/crime/fbi/cde"

# Machine Learning model settings
AVM_MODEL_PATH = "ml_models/saved_models/avm_model.joblib"
FORECAST_MODEL_PATH = "ml_models/saved_models/forecast_model.joblib"
MIN_TRAINING_SAMPLES = 100
MODEL_RETRAIN_INTERVAL_DAYS = 30

# Geographic search defaults
DEFAULT_SEARCH_RADIUS_MILES = 1.0
MAX_SEARCH_RADIUS_MILES = 10.0

# Financial analysis defaults
DEFAULT_INTEREST_RATE = 0.07  # 7%
DEFAULT_DOWN_PAYMENT_PERCENT = 20.0
DEFAULT_LOAN_TERM_YEARS = 30
DEFAULT_PROPERTY_TAX_RATE = 0.012  # 1.2%
DEFAULT_INSURANCE_RATE = 0.005  # 0.5% of home value
DEFAULT_MAINTENANCE_RATE = 0.01  # 1% of home value annually
DEFAULT_HOA_FEE_MONTHLY = 0.0
DEFAULT_VACANCY_RATE = 0.05  # 5%
DEFAULT_PROPERTY_MGMT_FEE = 0.08  # 8% of rent

# Risk assessment thresholds
FLOOD_RISK_THRESHOLD = 0.01  # 1% annual flood risk
EARTHQUAKE_RISK_THRESHOLD = 0.02  # 2% in 50 years
WILDFIRE_RISK_THRESHOLD = "Moderate"
CLIMATE_RISK_THRESHOLD = 5  # Out of 10

# Scoring weights (used if user doesn't provide custom weights)
DEFAULT_SCORING_WEIGHTS = {
    "financial": 0.35,
    "location": 0.30,
    "market": 0.20,
    "risk": 0.15
}

# Sub-category weights for scoring
FINANCIAL_WEIGHTS = {
    "roi": 0.25,
    "cash_flow": 0.25,
    "appreciation_potential": 0.20,
    "total_return": 0.15,
    "affordability": 0.15
}

LOCATION_WEIGHTS = {
    "schools": 0.30,
    "walkability": 0.20,
    "crime_safety": 0.25,
    "amenities": 0.15,
    "employment": 0.10
}

MARKET_WEIGHTS = {
    "price_trend": 0.30,
    "inventory_level": 0.20,
    "days_on_market": 0.25,
    "price_competitiveness": 0.25
}

RISK_WEIGHTS = {
    "natural_disaster": 0.35,
    "climate_change": 0.25,
    "environmental": 0.20,
    "legal_zoning": 0.20
}


class PropertyType(str, Enum):
    """Valid property types for search and analysis."""
    SINGLE_FAMILY = "single_family"
    CONDO = "condo"
    TOWNHOUSE = "townhouse"
    MULTI_FAMILY = "multi_family"
    LAND = "land"
    MANUFACTURED = "manufactured"
    APARTMENT = "apartment"


class ResponseFormat(str, Enum):
    """Output format for tool responses."""
    MARKDOWN = "markdown"
    JSON = "json"


class DetailLevel(str, Enum):
    """Level of detail for responses."""
    CONCISE = "concise"
    DETAILED = "detailed"


class AnalysisType(str, Enum):
    """Type of property analysis to perform."""
    INVESTMENT = "investment"
    PRIMARY_RESIDENCE = "primary_residence"
    VACATION_HOME = "vacation_home"
    FLIP = "flip"


class MarketCondition(str, Enum):
    """Market condition classifications."""
    STRONG_BUYERS = "strong_buyers"
    BUYERS = "buyers"
    BALANCED = "balanced"
    SELLERS = "sellers"
    STRONG_SELLERS = "strong_sellers"


class RiskLevel(str, Enum):
    """Risk level classifications."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    SEVERE = "severe"


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Create a .env file in the project root with your API keys.
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Required API keys
    domain_api_key: Optional[str] = None
    
    # Optional but recommended API keys
    zillow_api_key: Optional[str] = None
    walkscore_api_key: Optional[str] = None
    google_places_api_key: Optional[str] = None
    rapidapi_key: Optional[str] = None  # For Realtor.com and others
    
    # Advanced/paid API keys
    attom_api_key: Optional[str] = None
    housecanary_api_key: Optional[str] = None
    firststreet_api_key: Optional[str] = None
    corelogic_api_key: Optional[str] = None
    
    # Scraping service keys (optional)
    scraper_api_key: Optional[str] = None
    bright_data_username: Optional[str] = None
    bright_data_password: Optional[str] = None
    
    # Database settings
    database_url: str = "sqlite+aiosqlite:///property_analysis.db"
    
    # Redis cache (optional)
    redis_url: Optional[str] = None
    enable_caching: bool = True
    
    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = "property_analysis_mcp.log"
    
    # Feature flags
    enable_ml_predictions: bool = True
    enable_web_scraping: bool = False  # Set to True if you have scraping configured
    enable_advanced_analytics: bool = True
    
    def has_zillow_access(self) -> bool:
        """Check if Zillow API access is configured."""
        return self.zillow_api_key is not None
    
    def has_domain_access(self) -> bool:
        """Check if Domain.com.au API access is configured."""
        return self.domain_api_key is not None
    
    def has_walkscore_access(self) -> bool:
        """Check if Walk Score API access is configured."""
        return self.walkscore_api_key is not None
    
    def has_premium_access(self) -> bool:
        """Check if any premium data sources are configured."""
        return any([
            self.attom_api_key,
            self.housecanary_api_key,
            self.firststreet_api_key,
            self.corelogic_api_key
        ])


# Global settings instance
settings = Settings()