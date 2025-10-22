"""
Property Analysis MCP Server

A comprehensive MCP server providing AI agents with advanced property investment
analysis capabilities through data-driven, objective analysis tools.
"""

from mcp.server.fastmcp import FastMCP

# Import models
from models import (
    PropertySearchInput,
    PropertyDetailsInput,
    PropertyHistoryInput,
    MortgageCalculationInput,
    InvestmentAnalysisInput,
    ComparableSalesInput,
    PropertyValuationInput,
    ComprehensiveAnalysisInput
)

# Import tools
from tools.discovery import property_search, property_details, property_history
from tools.financial import (
    calculate_mortgage,
    analyze_investment_potential,
    generate_comparable_sales,
    estimate_property_value
)
from tools.comprehensive import analyze_property_comprehensive

# Initialize MCP server
mcp = FastMCP("property_analysis_mcp")


# ============================================================================
# PROPERTY DISCOVERY TOOLS
# ============================================================================

@mcp.tool(
    name="property_search",
    annotations={
        "title": "Search Properties",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def tool_property_search(params: PropertySearchInput) -> str:
    """
    Search for properties based on location and criteria.
    
    This tool searches multiple property listing sources (Zillow, Redfin, Domain.com.au)
    and returns matching properties with key details. Results include price, size,
    property type, and basic characteristics. Use pagination for large result sets.
    
    Args:
        params: PropertySearchInput containing location, filters, and pagination options
    
    Returns:
        Formatted list of properties with pagination info
    
    Example usage:
        - "Find 3-bedroom homes in Austin under $500k"
        - "Search for condos in downtown Seattle between $300k-$600k"
    """
    return await property_search(params)


@mcp.tool(
    name="property_details",
    annotations={
        "title": "Get Property Details",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def tool_property_details(params: PropertyDetailsInput) -> str:
    """
    Get comprehensive details for a specific property.
    
    Returns detailed information including property characteristics, tax assessment,
    sales history, ownership records, and current market position.
    
    Args:
        params: PropertyDetailsInput with address and detail preferences
    
    Returns:
        Detailed property information
    
    Example usage:
        - "Get details for 123 Main St, Austin, TX 78701"
    """
    return await property_details(params)


@mcp.tool(
    name="property_history",
    annotations={
        "title": "Get Property History",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def tool_property_history(params: PropertyHistoryInput) -> str:
    """
    Get historical data for a property including past sales and price changes.
    
    Returns sales history, price changes over time, appreciation rates, and
    ownership changes.
    
    Args:
        params: PropertyHistoryInput with address and time range
    
    Returns:
        Historical property data with sales events and appreciation metrics
    """
    return await property_history(params)


# ============================================================================
# FINANCIAL ANALYSIS TOOLS
# ============================================================================

@mcp.tool(
    name="calculate_mortgage",
    annotations={
        "title": "Calculate Mortgage Payments",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def tool_calculate_mortgage(params: MortgageCalculationInput) -> str:
    """
    Calculate mortgage payments and total costs with detailed breakdown.
    
    Provides complete mortgage calculation including principal & interest, property
    taxes, insurance, HOA fees, and PMI. Shows monthly payment breakdown and
    lifetime costs over the loan term.
    
    Args:
        params: MortgageCalculationInput with loan parameters
    
    Returns:
        Detailed mortgage breakdown with monthly payments and lifetime costs
    
    Example usage:
        - "Calculate mortgage for $450k house with 15% down"
    """
    return await calculate_mortgage(params)


@mcp.tool(
    name="analyze_investment_potential",
    annotations={
        "title": "Analyze Investment Potential",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def tool_analyze_investment_potential(params: InvestmentAnalysisInput) -> str:
    """
    Comprehensive investment analysis including ROI, cash flow, and appreciation.
    
    Analyzes property as an investment including rental income potential, cash-on-cash
    return, cap rate, NOI, and projected appreciation. Calculates total return over
    holding period.
    
    Args:
        params: InvestmentAnalysisInput with property address and investment parameters
    
    Returns:
        Comprehensive investment analysis with ROI, cash flow, and projections
    
    Example usage:
        - "Analyze investment potential for 123 Main St at $450k purchase price"
    """
    return await analyze_investment_potential(params)


@mcp.tool(
    name="generate_comparable_sales",
    annotations={
        "title": "Generate Comparable Sales Analysis",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def tool_generate_comparable_sales(params: ComparableSalesInput) -> str:
    """
    Generate comparable sales analysis (CMA) for property valuation.
    
    Finds recently sold properties similar to the subject property and makes
    adjustments for differences. Provides price per square foot comparisons
    and estimated value range.
    
    Args:
        params: ComparableSalesInput with search parameters
    
    Returns:
        List of comparable properties with adjustments and value estimate
    
    Example usage:
        - "Find comparable sales for this property within 1 mile"
    """
    return await generate_comparable_sales(params)


@mcp.tool(
    name="estimate_property_value",
    annotations={
        "title": "Estimate Property Value",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def tool_estimate_property_value(params: PropertyValuationInput) -> str:
    """
    Estimate property value using multiple valuation methods (AVM).
    
    Uses comparable sales approach, cost approach, income approach, and ML models
    to estimate property value. Provides confidence scores and weighted average.
    
    Args:
        params: PropertyValuationInput with address and valuation methods
    
    Returns:
        Value estimates from each method with confidence scores
    
    Example usage:
        - "What's the estimated value of this property?"
    """
    return await estimate_property_value(params)


# ============================================================================
# COMPREHENSIVE ANALYSIS TOOL
# ============================================================================

@mcp.tool(
    name="analyze_property_comprehensive",
    annotations={
        "title": "Comprehensive Property Analysis",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def tool_analyze_property_comprehensive(params: ComprehensiveAnalysisInput) -> str:
    """
    Perform comprehensive analysis combining all analysis types.
    
    This is the most thorough analysis tool. It combines property details, financial
    analysis, market intelligence, neighborhood data, risk assessment, and investment
    projections into one complete report.
    
    Args:
        params: ComprehensiveAnalysisInput with address and analysis preferences
    
    Returns:
        Complete property analysis report with all metrics and recommendations
    
    Example usage:
        - "Give me a comprehensive analysis of 123 Main St for investment"
    """
    return await analyze_property_comprehensive(params)


# ============================================================================
# SERVER STARTUP
# ============================================================================

if __name__ == "__main__":
    # Run the MCP server using stdio transport (default for Claude Desktop)
    mcp.run()
