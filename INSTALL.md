# Installation Guide

## Prerequisites

- **Python 3.10 or higher**
- **Git** (for cloning)
- **API keys** for data sources (see Configuration section)

## Quick Start

### 1. Clone or Navigate to the Repository

```bash
cd /Users/benjaminherro/github/buyers-agent-mcp
```

### 2. Run the Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create a virtual environment
- Install all dependencies
- Create a `.env` file from the template

### 3. Configure API Keys

Edit the `.env` file with your API keys:

```bash
nano .env  # or use your preferred editor
```

**Minimum required:**
- `DOMAIN_API_KEY` - Get from [Domain.com.au Developer Portal](https://developer.domain.com.au/)

**Recommended (optional):**
- `ZILLOW_API_KEY` - For US property data
- `WALKSCORE_API_KEY` - For walkability scores
- `GOOGLE_PLACES_API_KEY` - For amenities data

### 4. Test the Installation

```bash
source venv/bin/activate  # Activate virtual environment
python test_server.py
```

You should see all tests pass ✅

### 5. Run the Server

```bash
python server.py
```

The server will start and listen on stdio (standard input/output) for MCP protocol messages.

## Manual Installation

If you prefer to install manually:

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Verify Installation

```bash
python test_server.py
```

## Configuration

### Required API Keys

#### Domain.com.au (Free Tier Available)
1. Sign up at https://developer.domain.com.au/
2. Create a new application
3. Copy your API key
4. Add to `.env`: `DOMAIN_API_KEY=your_key_here`

### Optional API Keys

#### Zillow (Paid)
- Website: https://www.zillow.com/howto/api/APIOverview.htm
- Cost: ~$1000/month
- Add to `.env`: `ZILLOW_API_KEY=your_key_here`

#### Walk Score (Paid)
- Website: https://www.walkscore.com/professional/api.php
- Cost: ~$500/month
- Add to `.env`: `WALKSCORE_API_KEY=your_key_here`

#### Google Places (Paid with Free Tier)
- Website: https://developers.google.com/maps/documentation/places/web-service
- Cost: Pay-as-you-go with $200/month free credit
- Add to `.env`: `GOOGLE_PLACES_API_KEY=your_key_here`

## Integrating with Claude Desktop

### 1. Configure Claude Desktop

Edit your Claude Desktop configuration file:

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

Add the MCP server:

```json
{
  "mcpServers": {
    "property-analysis": {
      "command": "python",
      "args": [
        "/Users/benjaminherro/github/buyers-agent-mcp/server.py"
      ],
      "env": {
        "PYTHONPATH": "/Users/benjaminherro/github/buyers-agent-mcp"
      }
    }
  }
}
```

### 2. Restart Claude Desktop

The property analysis tools should now be available in Claude Desktop!

## Troubleshooting

### Import Errors

If you see import errors, ensure:
1. Virtual environment is activated
2. All dependencies are installed: `pip install -r requirements.txt`
3. You're running Python 3.10+: `python --version`

### API Key Errors

If tools fail with "API key not configured":
1. Check `.env` file exists
2. Verify API keys are set correctly
3. Restart the server after changing `.env`

### Missing Dependencies

If specific packages are missing:

```bash
pip install package-name
```

Common optional dependencies:
- `prophet` - For time series forecasting
- `selenium` - For web scraping
- `playwright` - For advanced scraping

### Permission Denied on setup.sh

```bash
chmod +x setup.sh
```

### Server Won't Start

1. Check for Python syntax errors:
   ```bash
   python -m py_compile server.py
   ```

2. Run the test suite:
   ```bash
   python test_server.py
   ```

3. Check logs (if LOG_FILE is set in .env)

## Updating

To update to the latest version:

```bash
git pull
pip install -r requirements.txt --upgrade
python test_server.py
```

## Uninstalling

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv

# Remove database (if created)
rm property_analysis.db

# Remove logs (if created)
rm *.log
```

## Next Steps

- Read the [README.md](README.md) for usage examples
- Explore available tools in [tools/](tools/) directory
- Check [config.py](config.py) for configuration options
- Read [models.py](models.py) to understand input parameters

## Getting Help

- Check existing GitHub issues
- Review API documentation for data sources
- Run `python test_server.py` to diagnose issues
- Check the MCP protocol documentation at https://modelcontextprotocol.io
