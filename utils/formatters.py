"""
Response formatting utilities for the Property Analysis MCP Server.

Provides functions to format data as Markdown or JSON with consistent styling.
"""

import json
from typing import Any, Dict, List, Optional, Union
from datetime import datetime
from config import CHARACTER_LIMIT, ResponseFormat


def format_currency(value: Optional[float], include_cents: bool = False) -> str:
    """Format a number as currency."""
    if value is None:
        return "N/A"
    if include_cents:
        return f"${value:,.2f}"
    return f"${value:,.0f}"


def format_percentage(value: Optional[float], decimals: int = 1) -> str:
    """Format a decimal as percentage."""
    if value is None:
        return "N/A"
    return f"{value * 100:.{decimals}f}%"


def format_number(value: Optional[Union[int, float]], decimals: int = 0) -> str:
    """Format a number with thousand separators."""
    if value is None:
        return "N/A"
    if decimals == 0:
        return f"{int(value):,}"
    return f"{value:,.{decimals}f}"


def format_date(date_value: Optional[Union[str, datetime]], format_str: str = "%Y-%m-%d") -> str:
    """Format a date value."""
    if date_value is None:
        return "N/A"
    if isinstance(date_value, str):
        try:
            date_value = datetime.fromisoformat(date_value.replace('Z', '+00:00'))
        except:
            return date_value
    if isinstance(date_value, datetime):
        return date_value.strftime(format_str)
    return str(date_value)


def truncate_response(content: str, include_truncation_msg: bool = True) -> str:
    """Truncate response if it exceeds CHARACTER_LIMIT."""
    if len(content) <= CHARACTER_LIMIT:
        return content
    
    truncate_at = CHARACTER_LIMIT - 300 if include_truncation_msg else CHARACTER_LIMIT
    truncated = content[:truncate_at]
    
    if include_truncation_msg:
        msg = (
            f"\n\n---\n**Response Truncated**\n"
            f"The response was truncated from {len(content):,} to {truncate_at:,} characters. "
            f"Try using filters or reducing the scope to see complete results."
        )
        truncated += msg
    
    return truncated


def format_property_summary_markdown(property_data: Dict[str, Any]) -> str:
    """Format property data as a concise markdown summary."""
    lines = [f"## {property_data.get('address', 'Property')}"]
    
    if price := property_data.get('price'):
        lines.append(f"**Price:** {format_currency(price)}")
    
    if beds := property_data.get('bedrooms'):
        baths = property_data.get('bathrooms', 'N/A')
        sqft = format_number(property_data.get('square_feet'))
        lines.append(f"**Size:** {beds} bed, {baths} bath, {sqft} sqft")
    
    if prop_type := property_data.get('property_type'):
        lines.append(f"**Type:** {prop_type.replace('_', ' ').title()}")
    
    if year := property_data.get('year_built'):
        lines.append(f"**Built:** {year}")
    
    if lot := property_data.get('lot_size_sqft'):
        lines.append(f"**Lot:** {format_number(lot)} sqft")
    
    return "\n".join(lines)


def format_financial_metrics_markdown(metrics: Dict[str, Any]) -> str:
    """Format financial metrics as markdown."""
    lines = ["### Financial Metrics"]
    
    if roi := metrics.get('roi'):
        lines.append(f"- **ROI:** {format_percentage(roi, 2)}")
    
    if cap_rate := metrics.get('cap_rate'):
        lines.append(f"- **Cap Rate:** {format_percentage(cap_rate, 2)}")
    
    if cash_flow := metrics.get('monthly_cash_flow'):
        lines.append(f"- **Monthly Cash Flow:** {format_currency(cash_flow, True)}")
    
    if coc := metrics.get('cash_on_cash_return'):
        lines.append(f"- **Cash-on-Cash Return:** {format_percentage(coc, 2)}")
    
    if mortgage := metrics.get('monthly_payment'):
        lines.append(f"- **Monthly Payment:** {format_currency(mortgage, True)}")
    
    return "\n".join(lines)


def format_json_response(data: Any, indent: int = 2) -> str:
    """Format data as JSON string."""
    return json.dumps(data, indent=indent, default=str)


def format_response(data: Any, response_format: ResponseFormat) -> str:
    """Format response based on requested format."""
    if response_format == ResponseFormat.JSON:
        return format_json_response(data)
    
    if isinstance(data, str):
        return data
    
    return format_json_response(data)


def create_pagination_footer(total: int, count: int, offset: int, has_more: bool) -> str:
    """Create a markdown footer with pagination info."""
    footer = f"\n---\n"
    footer += f"Showing {count} of {total:,} results (offset: {offset})"
    if has_more:
        footer += f"\n*Use offset={offset + count} to see more results*"
    return footer


def format_confidence_score(score: float) -> str:
    """Format a confidence score (0-1) with description."""
    if score >= 0.9:
        return f"{format_percentage(score)} (Very High Confidence)"
    elif score >= 0.75:
        return f"{format_percentage(score)} (High Confidence)"
    elif score >= 0.6:
        return f"{format_percentage(score)} (Moderate Confidence)"
    elif score >= 0.4:
        return f"{format_percentage(score)} (Low Confidence)"
    else:
        return f"{format_percentage(score)} (Very Low Confidence)"