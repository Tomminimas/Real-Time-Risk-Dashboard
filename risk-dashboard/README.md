# Real-Time Risk Management Dashboard

A comprehensive real-time risk management system built with Python, Excel, and Tableau for monitoring trade risks, PnL, exposure, and limit breaches across trading desks.

## 🎯 Objectives

- **Real-time monitoring** of trade risks, PnL, exposure, and limit breaches
- **Multi-level drilldowns** by desk, trader, instrument, and counterparty
- **Dual data sources**: Simulated data and real market prices from Yahoo Finance
- **Production-ready** with KPI calculations, logging, and automated refresh
- **Comprehensive testing** and documentation

## 📁 Repository Structure

```
risk-dashboard/
├── data/
│   ├── seed/                    # Reference data
│   │   ├── instruments.csv      # Financial instruments
│   │   ├── counterparties.csv   # Counterparty information
│   │   └── limits.csv          # Risk limits
│   └── live/                   # Real-time data
│       ├── trades_live.csv     # Live trade data
│       └── prices_live.csv     # Live price data
├── excel/
│   ├── RiskDataModel.xlsx      # Excel workbook with Power Query
│   ├── PowerQuery_M_Code.txt   # Power Query M code
│   └── Excel_Formulas.txt      # Excel formulas and functions
├── python/
│   ├── feeder.py               # Main data feeder application
│   ├── utils.py                # Utility functions and classes
│   └── requirements.txt        # Python dependencies
├── tableau/
│   ├── RealTimeRisk.twbx       # Tableau workbook
│   ├── datasource.tdsx         # Tableau datasource
│   ├── Tableau_Calculated_Fields.txt  # Calculated field definitions
│   └── Dashboard_Specifications.txt   # Dashboard specifications
├── ops/
│   ├── refresh_tabcmd.sh       # Unix/Linux refresh script
│   ├── refresh_windows.ps1     # Windows refresh script
│   └── env.example             # Environment configuration template
├── tests/
│   ├── test_schemas.py         # Data schema validation tests
│   └── test_kpis.py            # KPI calculation tests
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Excel 2016+ with Power Query
- Tableau Desktop 2020.1+
- Tableau Server (optional, for automated refresh)

### 1. Setup Python Environment

```bash
# Navigate to the project directory
cd risk-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r python/requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp ops/env.example .env

# Edit configuration (see Configuration section below)
nano .env
```

### 3. Run in Simulation Mode

```bash
# Start the data feeder
python python/feeder.py
```

The system will generate simulated market data and trades. Check the `data/live/` directory for updated CSV files.

### 4. Run with Yahoo Finance Data

```bash
# Edit .env file
USE_YAHOO=1
YF_TICKERS=AAPL,MSFT,TSLA,EURUSD=X,CL=F

# Start the data feeder
python python/feeder.py
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Data Source Configuration
USE_YAHOO=0                    # 1 for Yahoo Finance, 0 for simulation
YF_TICKERS=AAPL,MSFT,TSLA     # Comma-separated ticker symbols
YF_INTERVAL=1m                 # Data interval (1m, 5m, 15m, 1h, 1d)
YF_LOOKBACK=1d                 # Historical data lookback period

# Timing Configuration
PRICE_POLL_SEC=10              # Price update frequency (seconds)
TRADE_EMIT_SEC=5               # Trade generation frequency (seconds)

# Data Management
MAX_ROWS=10000                 # Maximum rows in live data files

# Tableau Configuration (for automated refresh)
TABLEAU_SERVER_URL=https://your-tableau-server.com
TABLEAU_USERNAME=your_username
TABLEAU_PASSWORD=your_password
TABLEAU_SITE_ID=your_site_id
```

### Yahoo Finance Tickers

Supported ticker formats:
- **Stocks**: `AAPL`, `MSFT`, `TSLA`
- **Forex**: `EURUSD=X`, `GBPUSD=X`, `USDJPY=X`
- **Futures**: `CL=F` (Crude Oil), `GC=F` (Gold), `ES=F` (S&P 500)

## 📊 Data Model

### Core Tables

#### trades_live.csv
| Column | Type | Description |
|--------|------|-------------|
| trade_id | Text | Unique trade identifier |
| asof_time | DateTime | Trade execution time |
| desk | Text | Trading desk name |
| trader | Text | Trader identifier |
| counterparty_id | Text | Counterparty identifier |
| instrument_id | Text | Financial instrument identifier |
| asset_class | Text | Asset class (Equity, Currency, etc.) |
| side | Text | Trade side (BUY/SELL) |
| quantity | Number | Trade quantity |
| trade_price | Number | Trade execution price |
| ccy | Text | Currency code |
| notional_ccy | Number | Notional amount in currency |
| settle_date | Date | Settlement date |
| status | Text | Trade status |
| limit_bucket | Text | Risk limit bucket |

#### prices_live.csv
| Column | Type | Description |
|--------|------|-------------|
| asof_time | DateTime | Price timestamp |
| instrument_id | Text | Financial instrument identifier |
| mark_price | Number | Current market price |
| px_source | Text | Price source (YAHOO, SIMULATION, MANUAL) |

### Reference Tables

- **instruments.csv**: Instrument definitions with multipliers and tick sizes
- **counterparties.csv**: Counterparty information with credit ratings
- **limits.csv**: Risk limits by scope (desk, trader, counterparty, instrument)

## 🧮 KPI Calculations

### Core Risk Metrics

#### Position
```
Position = Σ(signed_quantity)
where signed_quantity = quantity if side = 'BUY' else -quantity
```

#### Exposure
```
Exposure = Position × Multiplier × Mark_Price
```

#### Unrealized PnL
```
PnL_Unrealized = Position × Multiplier × (Mark_Price - Trade_Price)
```

#### Value at Risk (VaR)
```
VaR_95% = 1.65 × σ × |Exposure|
where σ = 0.02 (simplified volatility)
```

#### Limit Breach Detection
```
Breach_Flag = (|metric_value| > limit_value)
```

### Excel Implementation

The Excel workbook includes:
- **Power Query connections** to live CSV files
- **Named ranges** for data tables
- **Formula-based KPI calculations**
- **Pivot tables** for analysis
- **Conditional formatting** for alerts

### Tableau Implementation

Tableau calculated fields mirror Excel formulas with additional features:
- **Dynamic parameters** for risk scenarios
- **Time-based calculations** (rolling averages, trends)
- **Advanced aggregations** (LOD expressions)
- **Interactive filtering** and drill-downs

## 📈 Excel Setup

### 1. Import Data with Power Query

1. Open Excel and create a new workbook
2. Go to **Data** → **Get Data** → **From File** → **From Text/CSV**
3. Import the following files:
   - `data/live/trades_live.csv`
   - `data/live/prices_live.csv`
   - `data/seed/instruments.csv`
   - `data/seed/counterparties.csv`
   - `data/seed/limits.csv`

### 2. Create Power Query Transformations

Copy the M code from `excel/PowerQuery_M_Code.txt` into Power Query Editor:

1. **PQ_Staging**: Combines all data sources
2. **Model_Trades**: Normalized trades with joins
3. **Model_Prices**: Latest prices with joins

### 3. Add KPI Calculations

Use the formulas from `excel/Excel_Formulas.txt` to create:
- Position calculations
- Exposure calculations
- PnL calculations
- VaR calculations
- Limit breach flags

### 4. Create Named Ranges

Create the following named ranges:
- `tbl_KPIs`: KPI data range
- `tbl_TradesWide`: Trades data range
- `tbl_PricesHist`: Prices data range

### 5. Set Up Refresh

1. Go to **Data** → **Refresh All**
2. Enable **Refresh data when opening the file**
3. Set refresh interval in **Data** → **Properties**

## 📊 Tableau Setup

### 1. Create Data Connections

1. Open Tableau Desktop
2. Connect to **Text file** data source
3. Connect to the CSV files in `data/live/` and `data/seed/`
4. Set up relationships between tables

### 2. Create Calculated Fields

Copy the calculated field definitions from `tableau/Tableau_Calculated_Fields.txt`:

1. **Position**: `SUM(IF [Side] = "BUY" THEN [Quantity] ELSE -[Quantity] END)`
2. **Exposure**: `[Position] * [Multiplier] * [Mark Price]`
3. **PnL Unrealized**: `[Position] * [Multiplier] * ([Mark Price] - [Trade Price])`
4. **VaR 95%**: `1.65 * 0.02 * ABS([Exposure])`

### 3. Build Dashboards

Follow the specifications in `tableau/Dashboard_Specifications.txt`:

1. **Overview**: Portfolio KPIs and breach monitoring
2. **Limits & Breaches**: Detailed limit analysis
3. **Trader/Desk Drilldown**: Performance analysis
4. **Counterparty Risk**: Exposure and concentration
5. **Instrument Detail**: Price charts and trade ladder
6. **Stress Testing**: Scenario analysis
7. **Regulatory Reporting**: Compliance metrics

### 4. Set Up Extract Refresh

1. Create data extract with incremental refresh
2. Set refresh schedule based on `asof_time`
3. Use the provided refresh scripts for automation

## 🔄 Automated Refresh

### Unix/Linux

```bash
# Make script executable
chmod +x ops/refresh_tabcmd.sh

# Run refresh
./ops/refresh_tabcmd.sh refresh

# Check status
./ops/refresh_tabcmd.sh status

# Publish datasource
./ops/refresh_tabcmd.sh publish datasource.tdsx
```

### Windows

```powershell
# Run refresh
.\ops\refresh_windows.ps1 refresh

# Check status
.\ops\refresh_windows.ps1 status

# Publish datasource
.\ops\refresh_windows.ps1 publish datasource.tdsx
```

### Scheduling

#### Cron (Unix/Linux)
```bash
# Refresh every 5 minutes
*/5 * * * * /path/to/risk-dashboard/ops/refresh_tabcmd.sh refresh

# Refresh every hour
0 * * * * /path/to/risk-dashboard/ops/refresh_tabcmd.sh refresh
```

#### Task Scheduler (Windows)
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., every 5 minutes)
4. Set action to run PowerShell script

## 🧪 Testing

### Run Test Suite

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_schemas.py -v
python -m pytest tests/test_kpis.py -v

# Run with coverage
python -m pytest tests/ --cov=python --cov-report=html
```

### Test Coverage

The test suite includes:

#### Schema Validation (`test_schemas.py`)
- CSV file structure validation
- Data type validation
- Required field validation
- Data consistency checks
- Business rule validation

#### KPI Calculations (`test_kpis.py`)
- Position calculation accuracy
- Exposure calculation accuracy
- PnL calculation accuracy
- VaR calculation accuracy
- Limit breach detection
- Yahoo Finance integration (mocked)

### Test Data

Tests use deterministic sample data to ensure:
- Consistent results across runs
- Accurate KPI calculations
- Proper error handling
- Edge case coverage

## 📋 Governance

### Data Dictionary

| Field | Type | Description | Source | Business Rules |
|-------|------|-------------|--------|----------------|
| trade_id | Text | Unique trade identifier | System | Must be unique, format: T### |
| asof_time | DateTime | Trade execution time | System | Must be valid timestamp |
| desk | Text | Trading desk name | Reference | Must exist in desk list |
| trader | Text | Trader identifier | Reference | Must exist in trader list |
| counterparty_id | Text | Counterparty identifier | Reference | Must exist in counterparties |
| instrument_id | Text | Instrument identifier | Reference | Must exist in instruments |
| asset_class | Text | Asset classification | Reference | Must be valid asset class |
| side | Text | Trade direction | User | Must be BUY or SELL |
| quantity | Number | Trade quantity | User | Must be positive |
| trade_price | Number | Execution price | Market | Must be positive |
| ccy | Text | Currency code | Reference | Must be valid ISO code |
| notional_ccy | Number | Notional amount | Calculated | quantity × price × multiplier |
| settle_date | Date | Settlement date | System | Must be future date |
| status | Text | Trade status | System | Must be valid status |
| limit_bucket | Text | Risk bucket | System | Must be High/Medium/Low |

### KPI Definitions

#### Position
- **Definition**: Net quantity held in an instrument
- **Calculation**: Sum of signed quantities (BUY = +, SELL = -)
- **Unit**: Contract units
- **Update Frequency**: Real-time

#### Exposure
- **Definition**: Dollar value of position
- **Calculation**: Position × Multiplier × Mark Price
- **Unit**: Currency (USD)
- **Update Frequency**: Real-time

#### Unrealized PnL
- **Definition**: Mark-to-market profit/loss
- **Calculation**: Position × Multiplier × (Mark Price - Trade Price)
- **Unit**: Currency (USD)
- **Update Frequency**: Real-time

#### Value at Risk (VaR)
- **Definition**: Potential loss at 95% confidence level
- **Calculation**: 1.65 × Volatility × |Exposure|
- **Unit**: Currency (USD)
- **Update Frequency**: Real-time

#### Limit Breach
- **Definition**: Exceedance of risk limits
- **Calculation**: |Metric Value| > Limit Value
- **Unit**: Boolean (True/False)
- **Update Frequency**: Real-time

### Data Quality Rules

1. **Completeness**: All required fields must be populated
2. **Accuracy**: Prices must be within reasonable ranges
3. **Consistency**: Related data must be consistent across tables
4. **Timeliness**: Data must be updated within defined intervals
5. **Validity**: All values must conform to defined formats

## 🔧 Troubleshooting

### Common Issues

#### Python Feeder Issues

**Issue**: Yahoo Finance data not updating
```bash
# Check internet connection
ping finance.yahoo.com

# Verify ticker symbols
python -c "import yfinance as yf; print(yf.Ticker('AAPL').info['regularMarketPrice'])"

# Check rate limits
# Yahoo Finance has rate limits, reduce polling frequency
```

**Issue**: CSV files not updating
```bash
# Check file permissions
ls -la data/live/

# Check disk space
df -h

# Check Python process
ps aux | grep feeder.py
```

**Issue**: Memory usage growing
```bash
# Check MAX_ROWS setting in .env
# Reduce if files are growing too large
MAX_ROWS=5000
```

#### Excel Issues

**Issue**: Power Query not refreshing
1. Check data source paths
2. Verify file permissions
3. Clear Power Query cache
4. Check for circular references

**Issue**: Formulas returning errors
1. Verify named ranges exist
2. Check data types in source files
3. Ensure all required columns are present

#### Tableau Issues

**Issue**: Extract not refreshing
1. Check Tableau Server connection
2. Verify refresh schedule
3. Check extract size limits
4. Review Tableau Server logs

**Issue**: Calculated fields not working
1. Verify field names match exactly
2. Check data types
3. Test formulas in calculated field editor
4. Review error messages in Tableau

### Performance Optimization

#### Data Management
- **File Size**: Monitor CSV file sizes, implement cleanup
- **Refresh Frequency**: Balance real-time needs with performance
- **Data Retention**: Archive old data periodically

#### Excel Optimization
- **Power Query**: Use incremental refresh where possible
- **Formulas**: Minimize volatile functions
- **Pivot Tables**: Use data model for large datasets

#### Tableau Optimization
- **Extracts**: Use incremental refresh
- **Calculations**: Optimize calculated fields
- **Filters**: Use context filters for performance
- **Data Sources**: Minimize data source connections

### Monitoring and Alerts

#### System Health Checks
```bash
# Check Python feeder status
ps aux | grep feeder.py

# Check file update times
ls -la data/live/

# Check log files
tail -f risk_dashboard.log

# Check disk usage
df -h
```

#### Data Quality Monitoring
- **File Size Growth**: Monitor CSV file sizes
- **Update Frequency**: Verify data is updating
- **Data Completeness**: Check for missing records
- **Price Reasonableness**: Validate price ranges

#### Alert Configuration
Set up alerts for:
- Limit breaches
- Data feed failures
- System errors
- Performance issues

## 📞 Support

### Documentation
- **README.md**: This file
- **Code Comments**: Inline documentation
- **Test Files**: Example usage and validation
- **Configuration Files**: Environment setup

### Contact Information
- **Technical Issues**: Check logs and troubleshooting section
- **Feature Requests**: Document in issue tracker
- **Data Questions**: Refer to data dictionary

### Version History
- **v1.0**: Initial release with simulation mode
- **v1.1**: Added Yahoo Finance integration
- **v1.2**: Enhanced Tableau dashboards
- **v1.3**: Added stress testing capabilities

## 📄 License

This project is provided as-is for educational and demonstration purposes. Please ensure compliance with all applicable regulations and obtain necessary licenses for production use.

## ⚠️ Disclaimer

This system is for demonstration purposes only. For production use:
- Implement proper security measures
- Add comprehensive error handling
- Include audit trails
- Ensure regulatory compliance
- Perform thorough testing
- Implement backup and recovery procedures

The authors are not responsible for any financial losses or regulatory issues arising from the use of this system.
