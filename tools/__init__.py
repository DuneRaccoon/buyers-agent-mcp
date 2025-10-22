"""Property analysis tools for the MCP server."""

from .discovery import (
    property_search,
    property_details,
    property_history
)
from .financial import (
    calculate_mortgage,
    analyze_investment_potential,
    generate_comparable_sales,
    estimate_property_value
)
from .comprehensive import analyze_property_comprehensive

__all__ = [
    'property_search',
    'property_details',
    'property_history',
    'calculate_mortgage',
    'analyze_investment_potential',
    'generate_comparable_sales',
    'estimate_property_value',
    'analyze_property_comprehensive'
]
