"""
Pydantic models for input validation in the Property Analysis MCP Server.

All tool inputs use these models to ensure proper validation and type safety.
"""

from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import date
from config import (
    PropertyType, ResponseFormat, DetailLevel, AnalysisType,
    DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE, DEFAULT_SEARCH_RADIUS_MILES,
    MAX_SEARCH_RADIUS_MILES, DEFAULT_DOWN_PAYMENT_PERCENT,
    DEFAULT_LOAN_TERM_YEARS, DEFAULT_INTEREST_RATE, DEFAULT_SCORING_WEIGHTS
)


# Base configuration for all models
class BaseInputModel(BaseModel):
    """Base model with common configuration."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid',
        use_enum_values=True
    )


# ============================================================================
# PROPERTY DISCOVERY MODELS
# ============================================================================

class PropertySearchInput(BaseInputModel):
    """Input model for property search tool."""
    location: str = Field(
        ...,
        description="Location to search (e.g., 'Austin, TX', '78701', 'Austin, TX 78701')",
        min_length=2,
        max_length=200
    )
    property_type: Optional[PropertyType] = Field(
        default=None,
        description="Filter by property type (e.g., 'single_family', 'condo', 'townhouse')"
    )
    min_price: Optional[float] = Field(
        default=None,
        description="Minimum price in dollars",
        ge=0
    )
    max_price: Optional[float] = Field(
        default=None,
        description="Maximum price in dollars",
        ge=0
    )
    min_bedrooms: Optional[int] = Field(
        default=None,
        description="Minimum number of bedrooms",
        ge=0,
        le=20
    )
    max_bedrooms: Optional[int] = Field(
        default=None,
        description="Maximum number of bedrooms",
        ge=0,
        le=20
    )
    min_bathrooms: Optional[float] = Field(
        default=None,
        description="Minimum number of bathrooms",
        ge=0,
        le=20
    )
    min_sqft: Optional[int] = Field(
        default=None,
        description="Minimum square footage",
        ge=0
    )
    max_sqft: Optional[int] = Field(
        default=None,
        description="Maximum square footage",
        ge=0
    )
    limit: int = Field(
        default=DEFAULT_PAGE_SIZE,
        description="Maximum number of results to return",
        ge=1,
        le=MAX_PAGE_SIZE
    )
    offset: int = Field(
        default=0,
        description="Number of results to skip for pagination",
        ge=0
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for structured data"
    )


class PropertyDetailsInput(BaseInputModel):
    """Input model for getting detailed property information."""
    address: str = Field(
        ...,
        description="Full property address (e.g., '123 Main St, Austin, TX 78701')",
        min_length=5,
        max_length=300
    )
    include_history: bool = Field(
        default=True,
        description="Include sales and price history"
    )
    include_tax_info: bool = Field(
        default=True,
        description="Include tax assessment and payment info"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )
    detail_level: DetailLevel = Field(
        default=DetailLevel.DETAILED,
        description="Level of detail: 'concise' or 'detailed'"
    )


class PropertyHistoryInput(BaseInputModel):
    """Input model for property history lookup."""
    address: str = Field(
        ...,
        description="Full property address",
        min_length=5,
        max_length=300
    )
    years_back: int = Field(
        default=10,
        description="Number of years of history to retrieve",
        ge=1,
        le=50
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


# ============================================================================
# FINANCIAL ANALYSIS MODELS
# ============================================================================

class MortgageCalculationInput(BaseInputModel):
    """Input model for mortgage calculations."""
    purchase_price: float = Field(
        ...,
        description="Property purchase price in dollars",
        gt=0
    )
    down_payment_percent: float = Field(
        default=DEFAULT_DOWN_PAYMENT_PERCENT,
        description="Down payment as percentage of purchase price (e.g., 20.0 for 20%)",
        ge=0,
        le=100
    )
    interest_rate: float = Field(
        default=DEFAULT_INTEREST_RATE,
        description="Annual interest rate as decimal (e.g., 0.07 for 7%)",
        ge=0,
        le=0.30
    )
    loan_term_years: int = Field(
        default=DEFAULT_LOAN_TERM_YEARS,
        description="Loan term in years (typically 15 or 30)",
        ge=1,
        le=50
    )
    property_tax_rate: Optional[float] = Field(
        default=None,
        description="Annual property tax rate as decimal (e.g., 0.012 for 1.2%)",
        ge=0,
        le=0.10
    )
    insurance_annual: Optional[float] = Field(
        default=None,
        description="Annual homeowners insurance cost in dollars",
        ge=0
    )
    hoa_fee_monthly: Optional[float] = Field(
        default=0,
        description="Monthly HOA fees in dollars",
        ge=0
    )
    pmi_required: bool = Field(
        default=True,
        description="Whether PMI is required (typically yes if down payment < 20%)"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


class InvestmentAnalysisInput(BaseInputModel):
    """Input model for investment potential analysis."""
    address: str = Field(
        ...,
        description="Full property address",
        min_length=5,
        max_length=300
    )
    purchase_price: float = Field(
        ...,
        description="Purchase price or asking price in dollars",
        gt=0
    )
    down_payment_percent: float = Field(
        default=DEFAULT_DOWN_PAYMENT_PERCENT,
        description="Down payment percentage",
        ge=0,
        le=100
    )
    holding_period_years: int = Field(
        default=10,
        description="Expected holding period in years",
        ge=1,
        le=30
    )
    expected_rental_income: Optional[float] = Field(
        default=None,
        description="Expected monthly rental income in dollars (will be estimated if not provided)",
        ge=0
    )
    renovation_cost: Optional[float] = Field(
        default=0,
        description="Expected renovation costs in dollars",
        ge=0
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )
    detail_level: DetailLevel = Field(
        default=DetailLevel.DETAILED,
        description="Level of detail"
    )


class ComparableSalesInput(BaseInputModel):
    """Input model for comparable sales analysis."""
    address: str = Field(
        ...,
        description="Subject property address",
        min_length=5,
        max_length=300
    )
    radius_miles: float = Field(
        default=1.0,
        description="Search radius in miles for comparable properties",
        ge=0.1,
        le=MAX_SEARCH_RADIUS_MILES
    )
    months_back: int = Field(
        default=6,
        description="How many months back to look for sales",
        ge=1,
        le=24
    )
    max_comps: int = Field(
        default=10,
        description="Maximum number of comparable properties to return",
        ge=3,
        le=50
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


class PropertyValuationInput(BaseInputModel):
    """Input model for property valuation (AVM)."""
    address: str = Field(
        ...,
        description="Property address to value",
        min_length=5,
        max_length=300
    )
    valuation_methods: List[str] = Field(
        default=["comparable_sales", "cost_approach", "income_approach", "ml_model"],
        description="Valuation methods to use: 'comparable_sales', 'cost_approach', 'income_approach', 'ml_model'"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


# ============================================================================
# NEIGHBORHOOD & LOCATION MODELS
# ============================================================================

class NeighborhoodAnalysisInput(BaseInputModel):
    """Input model for neighborhood analysis."""
    location: str = Field(
        ...,
        description="Location (address, zip code, or neighborhood name)",
        min_length=2,
        max_length=200
    )
    radius_miles: float = Field(
        default=DEFAULT_SEARCH_RADIUS_MILES,
        description="Analysis radius in miles",
        ge=0.1,
        le=MAX_SEARCH_RADIUS_MILES
    )
    include_schools: bool = Field(
        default=True,
        description="Include school ratings and information"
    )
    include_crime: bool = Field(
        default=True,
        description="Include crime statistics"
    )
    include_demographics: bool = Field(
        default=True,
        description="Include demographic data"
    )
    include_amenities: bool = Field(
        default=True,
        description="Include nearby amenities"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )
    detail_level: DetailLevel = Field(
        default=DetailLevel.DETAILED,
        description="Level of detail"
    )


class SchoolRatingsInput(BaseInputModel):
    """Input model for school ratings lookup."""
    location: str = Field(
        ...,
        description="Location (address or zip code)",
        min_length=2,
        max_length=200
    )
    radius_miles: float = Field(
        default=2.0,
        description="Search radius for schools in miles",
        ge=0.1,
        le=10.0
    )
    school_types: List[str] = Field(
        default=["elementary", "middle", "high"],
        description="Types of schools to include: 'elementary', 'middle', 'high', 'private'"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


# ============================================================================
# MARKET INTELLIGENCE MODELS
# ============================================================================

class MarketTrendsInput(BaseInputModel):
    """Input model for market trends analysis."""
    location: str = Field(
        ...,
        description="Location (city, neighborhood, or zip code)",
        min_length=2,
        max_length=200
    )
    time_period_months: int = Field(
        default=12,
        description="Time period for trend analysis in months",
        ge=3,
        le=120
    )
    include_inventory: bool = Field(
        default=True,
        description="Include inventory levels and days on market"
    )
    include_price_trends: bool = Field(
        default=True,
        description="Include price trend analysis"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


class PricePredictionInput(BaseInputModel):
    """Input model for price appreciation prediction."""
    address: str = Field(
        ...,
        description="Property address",
        min_length=5,
        max_length=300
    )
    forecast_years: int = Field(
        default=5,
        description="Number of years to forecast",
        ge=1,
        le=10
    )
    confidence_interval: float = Field(
        default=0.95,
        description="Confidence interval for predictions (e.g., 0.95 for 95%)",
        ge=0.80,
        le=0.99
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


# ============================================================================
# RISK ASSESSMENT MODELS
# ============================================================================

class NaturalDisasterRiskInput(BaseInputModel):
    """Input model for natural disaster risk assessment."""
    address: str = Field(
        ...,
        description="Property address",
        min_length=5,
        max_length=300
    )
    include_flood: bool = Field(default=True, description="Include flood risk")
    include_earthquake: bool = Field(default=True, description="Include earthquake risk")
    include_wildfire: bool = Field(default=True, description="Include wildfire risk")
    include_hurricane: bool = Field(default=True, description="Include hurricane risk")
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


class ClimateRiskInput(BaseInputModel):
    """Input model for climate risk analysis."""
    address: str = Field(
        ...,
        description="Property address",
        min_length=5,
        max_length=300
    )
    forecast_years: int = Field(
        default=30,
        description="Years into future for climate projections",
        ge=10,
        le=80
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


# ============================================================================
# COMPARATIVE ANALYSIS MODELS
# ============================================================================

class ComparePropertiesInput(BaseInputModel):
    """Input model for comparing multiple properties."""
    addresses: List[str] = Field(
        ...,
        description="List of property addresses to compare (2-10 properties)",
        min_items=2,
        max_items=10
    )
    criteria_weights: Optional[Dict[str, float]] = Field(
        default=None,
        description="Custom weights for scoring criteria (financial, location, market, risk). "
                    "If not provided, default weights will be used."
    )
    include_scoring: bool = Field(
        default=True,
        description="Include comparative scoring and rankings"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )

    @field_validator('criteria_weights')
    @classmethod
    def validate_weights(cls, v: Optional[Dict[str, float]]) -> Optional[Dict[str, float]]:
        """Validate that weights sum to approximately 1.0."""
        if v is not None:
            total = sum(v.values())
            if not (0.95 <= total <= 1.05):
                raise ValueError(f"Criteria weights must sum to 1.0, got {total}")
            
            valid_criteria = {'financial', 'location', 'market', 'risk'}
            invalid = set(v.keys()) - valid_criteria
            if invalid:
                raise ValueError(f"Invalid criteria: {invalid}. Valid: {valid_criteria}")
        
        return v


class RankPropertiesInput(BaseInputModel):
    """Input model for ranking properties."""
    addresses: List[str] = Field(
        ...,
        description="List of property addresses to rank",
        min_items=2,
        max_items=50
    )
    ranking_criteria: str = Field(
        default="overall_score",
        description="Criteria for ranking: 'overall_score', 'roi', 'appreciation_potential', 'risk_adjusted_return'"
    )
    criteria_weights: Optional[Dict[str, float]] = Field(
        default=None,
        description="Custom weights for overall score calculation"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )


# ============================================================================
# COMPREHENSIVE ANALYSIS MODEL
# ============================================================================

class ComprehensiveAnalysisInput(BaseInputModel):
    """Input model for comprehensive property analysis."""
    address: str = Field(
        ...,
        description="Property address for comprehensive analysis",
        min_length=5,
        max_length=300
    )
    analysis_type: AnalysisType = Field(
        default=AnalysisType.INVESTMENT,
        description="Type of analysis: 'investment', 'primary_residence', 'vacation_home', 'flip'"
    )
    purchase_price: Optional[float] = Field(
        default=None,
        description="Intended purchase price (uses listing price if not provided)",
        gt=0
    )
    include_predictions: bool = Field(
        default=True,
        description="Include ML-based price predictions and forecasts"
    )
    include_comparables: bool = Field(
        default=True,
        description="Include comparable sales analysis"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format"
    )
    detail_level: DetailLevel = Field(
        default=DetailLevel.DETAILED,
        description="Level of detail"
    )