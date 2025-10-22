"""
Financial analysis tools for property investment evaluation.
"""

import math
from typing import Dict, Any
from models import (
    MortgageCalculationInput,
    InvestmentAnalysisInput,
    ComparableSalesInput,
    PropertyValuationInput
)
from config import (
    ResponseFormat,
    DEFAULT_PROPERTY_TAX_RATE,
    DEFAULT_INSURANCE_RATE,
    DEFAULT_MAINTENANCE_RATE,
    DEFAULT_VACANCY_RATE,
    DEFAULT_PROPERTY_MGMT_FEE
)
from utils.formatters import format_response, format_currency, format_percentage


async def calculate_mortgage(params: MortgageCalculationInput) -> str:
    """
    Calculate mortgage payments and total costs with detailed breakdown.
    
    Includes principal & interest, property taxes, insurance, HOA fees, and PMI if applicable.
    
    Args:
        params: Mortgage calculation parameters
        
    Returns:
        Detailed mortgage cost breakdown
    """
    try:
        # Calculate loan details
        down_payment = params.purchase_price * (params.down_payment_percent / 100)
        loan_amount = params.purchase_price - down_payment
        monthly_rate = params.interest_rate / 12
        num_payments = params.loan_term_years * 12
        
        # Monthly P&I payment
        if monthly_rate > 0:
            monthly_pi = loan_amount * (monthly_rate * (1 + monthly_rate)**num_payments) / \
                        ((1 + monthly_rate)**num_payments - 1)
        else:
            monthly_pi = loan_amount / num_payments
        
        # Property tax
        tax_rate = params.property_tax_rate if params.property_tax_rate else DEFAULT_PROPERTY_TAX_RATE
        monthly_tax = (params.purchase_price * tax_rate) / 12
        
        # Insurance
        if params.insurance_annual:
            monthly_insurance = params.insurance_annual / 12
        else:
            monthly_insurance = (params.purchase_price * DEFAULT_INSURANCE_RATE) / 12
        
        # PMI (if down payment < 20% and PMI required)
        monthly_pmi = 0
        if params.down_payment_percent < 20 and params.pmi_required:
            pmi_rate = 0.005  # 0.5% annual
            monthly_pmi = (loan_amount * pmi_rate) / 12
        
        # Total monthly payment
        total_monthly = monthly_pi + monthly_tax + monthly_insurance + params.hoa_fee_monthly + monthly_pmi
        
        # Total costs over loan term
        total_payments = total_monthly * num_payments
        total_interest = (monthly_pi * num_payments) - loan_amount
        
        result = {
            "purchase_price": params.purchase_price,
            "down_payment": down_payment,
            "loan_amount": loan_amount,
            "interest_rate": params.interest_rate,
            "loan_term_years": params.loan_term_years,
            "monthly_breakdown": {
                "principal_and_interest": monthly_pi,
                "property_tax": monthly_tax,
                "insurance": monthly_insurance,
                "hoa": params.hoa_fee_monthly,
                "pmi": monthly_pmi,
                "total": total_monthly
            },
            "lifetime_costs": {
                "total_payments": total_payments,
                "total_interest": total_interest,
                "total_principal": loan_amount
            }
        }
        
        if params.response_format == ResponseFormat.JSON:
            return format_response(result, ResponseFormat.JSON)
        
        # Markdown format
        lines = ["# Mortgage Calculation\n"]
        lines.append(f"**Purchase Price:** {format_currency(params.purchase_price)}")
        lines.append(f"**Down Payment ({params.down_payment_percent}%):** {format_currency(down_payment)}")
        lines.append(f"**Loan Amount:** {format_currency(loan_amount)}")
        lines.append(f"**Interest Rate:** {format_percentage(params.interest_rate, 2)}")
        lines.append(f"**Loan Term:** {params.loan_term_years} years\n")
        
        lines.append("## Monthly Payment Breakdown")
        lines.append(f"- **Principal & Interest:** {format_currency(monthly_pi, True)}")
        lines.append(f"- **Property Tax:** {format_currency(monthly_tax, True)}")
        lines.append(f"- **Insurance:** {format_currency(monthly_insurance, True)}")
        if params.hoa_fee_monthly > 0:
            lines.append(f"- **HOA Fee:** {format_currency(params.hoa_fee_monthly, True)}")
        if monthly_pmi > 0:
            lines.append(f"- **PMI:** {format_currency(monthly_pmi, True)}")
        lines.append(f"\n**Total Monthly Payment:** {format_currency(total_monthly, True)}\n")
        
        lines.append("## Lifetime Costs")
        lines.append(f"- **Total Payments:** {format_currency(total_payments)}")
        lines.append(f"- **Total Interest:** {format_currency(total_interest)}")
        lines.append(f"- **Total Principal:** {format_currency(loan_amount)}")
        
        return "\n".join(lines)
        
    except Exception as e:
        return f"Error calculating mortgage: {str(e)}"


async def analyze_investment_potential(params: InvestmentAnalysisInput) -> str:
    """
    Comprehensive investment analysis including ROI, cash flow, and appreciation.
    
    Analyzes the property as an investment including rental income potential,
    cash-on-cash return, cap rate, and projected appreciation.
    
    Args:
        params: Investment analysis parameters
        
    Returns:
        Detailed investment analysis with multiple metrics
    """
    try:
        # Calculate purchase costs
        down_payment = params.purchase_price * (params.down_payment_percent / 100)
        loan_amount = params.purchase_price - down_payment
        closing_costs = params.purchase_price * 0.03  # Estimate 3%
        total_initial_investment = down_payment + closing_costs + params.renovation_cost
        
        # Estimate rental income if not provided (simplified)
        if params.expected_rental_income:
            monthly_rent = params.expected_rental_income
        else:
            # Rough estimate: 1% of property value per month
            monthly_rent = params.purchase_price * 0.01
        
        # Calculate monthly costs (simplified mortgage calc)
        interest_rate = 0.07  # Default 7%
        monthly_rate = interest_rate / 12
        num_payments = 30 * 12
        monthly_pi = loan_amount * (monthly_rate * (1 + monthly_rate)**num_payments) / \
                    ((1 + monthly_rate)**num_payments - 1)
        
        monthly_tax = (params.purchase_price * DEFAULT_PROPERTY_TAX_RATE) / 12
        monthly_insurance = (params.purchase_price * DEFAULT_INSURANCE_RATE) / 12
        monthly_maintenance = (params.purchase_price * DEFAULT_MAINTENANCE_RATE) / 12
        property_mgmt = monthly_rent * DEFAULT_PROPERTY_MGMT_FEE
        
        # Annual calculations
        annual_rent = monthly_rent * 12 * (1 - DEFAULT_VACANCY_RATE)
        annual_expenses = (monthly_pi + monthly_tax + monthly_insurance + 
                          monthly_maintenance + property_mgmt) * 12
        annual_noi = annual_rent - (monthly_tax + monthly_insurance + 
                                     monthly_maintenance + property_mgmt) * 12
        annual_cash_flow = annual_rent - annual_expenses
        
        # Key metrics
        cap_rate = annual_noi / params.purchase_price if params.purchase_price > 0 else 0
        cash_on_cash = annual_cash_flow / total_initial_investment if total_initial_investment > 0 else 0
        
        # Projected appreciation (simplified: 3% annual)
        appreciation_rate = 0.03
        future_value = params.purchase_price * ((1 + appreciation_rate) ** params.holding_period_years)
        total_appreciation = future_value - params.purchase_price
        
        # Total return
        total_cash_flow = annual_cash_flow * params.holding_period_years
        total_return = total_cash_flow + total_appreciation
        total_roi = total_return / total_initial_investment if total_initial_investment > 0 else 0
        
        result = {
            "address": params.address,
            "purchase_price": params.purchase_price,
            "initial_investment": total_initial_investment,
            "monthly_metrics": {
                "rental_income": monthly_rent,
                "total_expenses": monthly_pi + monthly_tax + monthly_insurance + monthly_maintenance + property_mgmt,
                "cash_flow": (monthly_rent - (monthly_pi + monthly_tax + monthly_insurance + monthly_maintenance + property_mgmt))
            },
            "annual_metrics": {
                "gross_rent": annual_rent,
                "net_operating_income": annual_noi,
                "cash_flow": annual_cash_flow,
                "cap_rate": cap_rate,
                "cash_on_cash_return": cash_on_cash
            },
            "long_term_projections": {
                "holding_period_years": params.holding_period_years,
                "future_property_value": future_value,
                "total_appreciation": total_appreciation,
                "total_cash_flow": total_cash_flow,
                "total_return": total_return,
                "total_roi": total_roi,
                "annual_roi": total_roi / params.holding_period_years
            }
        }
        
        if params.response_format == ResponseFormat.JSON:
            return format_response(result, ResponseFormat.JSON)
        
        # Markdown format
        lines = [f"# Investment Analysis: {params.address}\n"]
        lines.append(f"**Purchase Price:** {format_currency(params.purchase_price)}")
        lines.append(f"**Initial Investment:** {format_currency(total_initial_investment)}")
        lines.append(f"**Holding Period:** {params.holding_period_years} years\n")
        
        lines.append("## Monthly Cash Flow")
        lines.append(f"- **Rental Income:** {format_currency(monthly_rent, True)}")
        lines.append(f"- **Total Expenses:** {format_currency(result['monthly_metrics']['total_expenses'], True)}")
        lines.append(f"- **Net Cash Flow:** {format_currency(result['monthly_metrics']['cash_flow'], True)}\n")
        
        lines.append("## Annual Metrics")
        lines.append(f"- **Gross Rental Income:** {format_currency(annual_rent)}")
        lines.append(f"- **Net Operating Income:** {format_currency(annual_noi)}")
        lines.append(f"- **Annual Cash Flow:** {format_currency(annual_cash_flow)}")
        lines.append(f"- **Cap Rate:** {format_percentage(cap_rate, 2)}")
        lines.append(f"- **Cash-on-Cash Return:** {format_percentage(cash_on_cash, 2)}\n")
        
        lines.append(f"## {params.holding_period_years}-Year Projections")
        lines.append(f"- **Future Property Value:** {format_currency(future_value)}")
        lines.append(f"- **Total Appreciation:** {format_currency(total_appreciation)}")
        lines.append(f"- **Total Cash Flow:** {format_currency(total_cash_flow)}")
        lines.append(f"- **Total Return:** {format_currency(total_return)}")
        lines.append(f"- **Total ROI:** {format_percentage(total_roi, 2)}")
        lines.append(f"- **Average Annual ROI:** {format_percentage(total_roi / params.holding_period_years, 2)}")
        
        return "\n".join(lines)
        
    except Exception as e:
        return f"Error analyzing investment potential: {str(e)}"


async def generate_comparable_sales(params: ComparableSalesInput) -> str:
    """
    Generate comparable sales analysis (CMA) for property valuation.
    
    Args:
        params: Comparable sales parameters
        
    Returns:
        List of comparable properties with adjustments
    """
    # Mock data for now
    comps = [
        {
            "address": "125 Main St",
            "sold_date": "2024-09-15",
            "sold_price": 445000,
            "bedrooms": 3,
            "bathrooms": 2.5,
            "square_feet": 2050,
            "price_per_sqft": 217,
            "adjustments": {"total": -5000, "reason": "Smaller lot"}
        },
        {
            "address": "140 Oak Ave",
            "sold_date": "2024-08-22",
            "sold_price": 465000,
            "bedrooms": 3,
            "bathrooms": 2.5,
            "square_feet": 2150,
            "price_per_sqft": 216,
            "adjustments": {"total": 10000, "reason": "Better condition"}
        }
    ]
    
    if params.response_format == ResponseFormat.JSON:
        return format_response({"comparables": comps}, ResponseFormat.JSON)
    
    lines = [f"# Comparable Sales Analysis\n"]
    lines.append(f"**Subject Property:** {params.address}")
    lines.append(f"**Search Radius:** {params.radius_miles} miles")
    lines.append(f"**Time Period:** Last {params.months_back} months\n")
    
    lines.append(f"## Comparable Properties ({len(comps)})\n")
    
    for i, comp in enumerate(comps, 1):
        lines.append(f"### {i}. {comp['address']}")
        lines.append(f"- **Sold Date:** {comp['sold_date']}")
        lines.append(f"- **Sold Price:** {format_currency(comp['sold_price'])}")
        lines.append(f"- **Size:** {comp['bedrooms']} bed, {comp['bathrooms']} bath, {comp['square_feet']:,} sqft")
        lines.append(f"- **Price/sqft:** {format_currency(comp['price_per_sqft'])}")
        lines.append(f"- **Adjustment:** {format_currency(comp['adjustments']['total'])} ({comp['adjustments']['reason']})\n")
    
    avg_price = sum(c['sold_price'] for c in comps) / len(comps)
    lines.append(f"## Estimated Value Range")
    lines.append(f"- **Average Comp Price:** {format_currency(avg_price)}")
    lines.append(f"- **Estimated Range:** {format_currency(avg_price * 0.95)} - {format_currency(avg_price * 1.05)}")
    
    return "\n".join(lines)


async def estimate_property_value(params: PropertyValuationInput) -> str:
    """
    Estimate property value using multiple valuation methods.
    
    Args:
        params: Property valuation parameters
        
    Returns:
        Value estimates from different methods with confidence scores
    """
    # Mock valuation data
    valuations = {
        "comparable_sales": {"value": 455000, "confidence": 0.85},
        "cost_approach": {"value": 448000, "confidence": 0.70},
        "income_approach": {"value": 462000, "confidence": 0.75},
        "ml_model": {"value": 458000, "confidence": 0.80}
    }
    
    # Calculate weighted average
    total_weight = sum(v['confidence'] for v in valuations.values())
    weighted_value = sum(v['value'] * v['confidence'] for v in valuations.values()) / total_weight
    
    if params.response_format == ResponseFormat.JSON:
        result = {
            "address": params.address,
            "valuations": valuations,
            "final_estimate": weighted_value,
            "confidence": total_weight / len(valuations)
        }
        return format_response(result, ResponseFormat.JSON)
    
    lines = [f"# Property Valuation: {params.address}\n"]
    lines.append("## Valuation Methods\n")
    
    for method, data in valuations.items():
        method_name = method.replace('_', ' ').title()
        lines.append(f"### {method_name}")
        lines.append(f"- **Estimated Value:** {format_currency(data['value'])}")
        lines.append(f"- **Confidence:** {format_percentage(data['confidence'])}\n")
    
    lines.append("## Final Estimate")
    lines.append(f"- **Weighted Average Value:** {format_currency(weighted_value)}")
    lines.append(f"- **Value Range (±5%):** {format_currency(weighted_value * 0.95)} - {format_currency(weighted_value * 1.05)}")
    
    return "\n".join(lines)
