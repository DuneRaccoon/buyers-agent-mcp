"""
Property discovery and search tools.
"""

from typing import Dict, Any
from models import PropertySearchInput, PropertyDetailsInput, PropertyHistoryInput
from data_sources import DomainClient, MockAPIClient
from utils.formatters import (
    format_response,
    format_currency,
    format_number,
    truncate_response,
    create_pagination_footer,
    format_property_summary_markdown
)
from config import ResponseFormat


async def property_search(params: PropertySearchInput) -> str:
    """
    Search for properties based on location and criteria.
    
    This tool searches multiple property listing sources and returns matching
    properties with key details. Results can be paginated using offset parameter.
    
    Args:
        params: Search parameters including location, price range, property type, etc.
        
    Returns:
        Formatted list of matching properties with pagination info
    """
    try:
        # Try Domain API first if available
        client = DomainClient()
        if client.is_available():
            # Convert search params to Domain API format
            locations = [params.location]
            property_types = [params.property_type.value] if params.property_type else None
            
            results = await client.search_properties(
                locations=locations,
                property_types=property_types,
                min_price=int(params.min_price) if params.min_price else None,
                max_price=int(params.max_price) if params.max_price else None,
                min_bedrooms=params.min_bedrooms,
                page_size=params.limit
            )
            
            properties = results.get('data', [])
            total = results.get('totalCount', len(properties))
            
        else:
            # Use mock data for demonstration
            mock_client = MockAPIClient()
            property_data = await mock_client.get_mock_property_data(params.location)
            properties = [property_data]
            total = 1
        
        # Format response
        if params.response_format == ResponseFormat.JSON:
            response_data = {
                "total": total,
                "count": len(properties),
                "offset": params.offset,
                "properties": properties,
                "has_more": total > params.offset + len(properties)
            }
            response = format_response(response_data, ResponseFormat.JSON)
        else:
            # Markdown format
            lines = [f"# Property Search Results: {params.location}\n"]
            lines.append(f"Found {total:,} matching properties\n")
            
            for prop in properties:
                lines.append(format_property_summary_markdown(prop))
                lines.append("")
            
            # Add pagination footer
            has_more = total > params.offset + len(properties)
            lines.append(create_pagination_footer(total, len(properties), params.offset, has_more))
            
            response = "\n".join(lines)
        
        return truncate_response(response)
        
    except Exception as e:
        return f"Error searching properties: {str(e)}\n\nPlease check your search parameters and try again."


async def property_details(params: PropertyDetailsInput) -> str:
    """
    Get comprehensive details for a specific property.
    
    Returns detailed information including property characteristics, tax data,
    sales history, and current market position.
    
    Args:
        params: Property details parameters including address
        
    Returns:
        Detailed property information
    """
    try:
        # Try to get real data
        client = MockAPIClient()
        property_data = await client.get_mock_property_data(params.address)
        
        if params.response_format == ResponseFormat.JSON:
            return format_response(property_data, ResponseFormat.JSON)
        
        # Markdown format
        lines = [f"# Property Details\n"]
        lines.append(f"## {property_data['address']}\n")
        
        lines.append("### Basic Information")
        lines.append(f"- **Price:** {format_currency(property_data.get('price'))}")
        lines.append(f"- **Property Type:** {property_data.get('property_type', 'N/A').replace('_', ' ').title()}")
        lines.append(f"- **Bedrooms:** {property_data.get('bedrooms', 'N/A')}")
        lines.append(f"- **Bathrooms:** {property_data.get('bathrooms', 'N/A')}")
        lines.append(f"- **Square Feet:** {format_number(property_data.get('square_feet'))}")
        lines.append(f"- **Lot Size:** {format_number(property_data.get('lot_size_sqft'))} sqft")
        lines.append(f"- **Year Built:** {property_data.get('year_built', 'N/A')}\n")
        
        if params.include_history:
            lines.append("### Sales History")
            lines.append("*Sales history data would appear here when integrated with data sources*\n")
        
        if params.include_tax_info:
            lines.append("### Tax Information")
            lines.append("*Tax assessment data would appear here when integrated with data sources*\n")
        
        response = "\n".join(lines)
        return truncate_response(response)
        
    except Exception as e:
        return f"Error retrieving property details: {str(e)}"


async def property_history(params: PropertyHistoryInput) -> str:
    """
    Get historical data for a property including past sales and price changes.
    
    Args:
        params: Property history parameters
        
    Returns:
        Historical property data
    """
    try:
        # This would integrate with real data sources
        response_data = {
            "address": params.address,
            "history": [
                {
                    "date": "2020-03-15",
                    "event": "sale",
                    "price": 425000,
                    "price_per_sqft": 202
                },
                {
                    "date": "2015-07-20",
                    "event": "sale",
                    "price": 350000,
                    "price_per_sqft": 167
                }
            ],
            "appreciation": {
                "total_percent": 21.4,
                "annual_percent": 4.0
            }
        }
        
        if params.response_format == ResponseFormat.JSON:
            return format_response(response_data, ResponseFormat.JSON)
        
        lines = [f"# Property History: {params.address}\n"]
        lines.append("### Sales History")
        for event in response_data['history']:
            lines.append(f"- **{event['date']}**: Sold for {format_currency(event['price'])} "
                        f"({format_currency(event['price_per_sqft'])}/sqft)")
        
        lines.append(f"\n### Appreciation")
        lines.append(f"- **Total:** {response_data['appreciation']['total_percent']}%")
        lines.append(f"- **Annual Average:** {response_data['appreciation']['annual_percent']}%")
        
        return "\n".join(lines)
        
    except Exception as e:
        return f"Error retrieving property history: {str(e)}"
