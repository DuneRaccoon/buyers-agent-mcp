"""
Test script for Property Analysis MCP Server

Run this to verify the server is properly configured and can start.
"""

import sys
import asyncio


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        import config
        print("✓ config")
        
        import models
        print("✓ models")
        
        import data_sources
        print("✓ data_sources")
        
        import utils
        print("✓ utils")
        
        import tools
        print("✓ tools")
        
        import ml_models
        print("✓ ml_models")
        
        import db
        print("✓ db")
        
        from mcp.server.fastmcp import FastMCP
        print("✓ FastMCP")
        
        print("\n✅ All imports successful!\n")
        return True
        
    except ImportError as e:
        print(f"\n❌ Import error: {e}\n")
        return False


def test_config():
    """Test configuration loading."""
    print("Testing configuration...")
    
    try:
        from config import settings, CHARACTER_LIMIT, DEFAULT_PAGE_SIZE
        
        print(f"✓ Character limit: {CHARACTER_LIMIT}")
        print(f"✓ Default page size: {DEFAULT_PAGE_SIZE}")
        print(f"✓ Cache enabled: {settings.enable_caching}")
        print(f"✓ ML predictions enabled: {settings.enable_ml_predictions}")
        
        # Check API key configuration
        if settings.has_domain_access():
            print("✓ Domain API configured")
        else:
            print("⚠️  Domain API not configured (optional)")
            
        print("\n✅ Configuration loaded successfully!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Configuration error: {e}\n")
        return False


async def test_tools():
    """Test that tools can be instantiated."""
    print("Testing tools...")
    
    try:
        from tools.discovery import property_search
        from tools.financial import calculate_mortgage
        from tools.comprehensive import analyze_property_comprehensive
        
        print("✓ Discovery tools")
        print("✓ Financial tools")
        print("✓ Comprehensive analysis")
        
        print("\n✅ Tools loaded successfully!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Tools error: {e}\n")
        return False


async def test_server_initialization():
    """Test that the MCP server can be initialized."""
    print("Testing server initialization...")
    
    try:
        from server import mcp
        
        # Get list of registered tools
        print(f"✓ Server name: {mcp.name}")
        print("\n✅ Server initialized successfully!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Server initialization error: {e}\n")
        return False


async def main():
    """Run all tests."""
    print("=" * 60)
    print("Property Analysis MCP Server - Test Suite")
    print("=" * 60)
    print()
    
    results = []
    
    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Configuration", test_config()))
    results.append(("Tools", await test_tools()))
    results.append(("Server", await test_server_initialization()))
    
    # Summary
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20s} {status}")
    
    print()
    print(f"Total: {passed}/{total} tests passed")
    print()
    
    if passed == total:
        print("🎉 All tests passed! The server is ready to use.")
        print()
        print("To run the server:")
        print("  python server.py")
        print()
        return 0
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
