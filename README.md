# Real-Time Risk Management Dashboard

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Tableau](https://img.shields.io/badge/Tableau-Desktop-orange.svg)](https://tableau.com)
[![Excel](https://img.shields.io/badge/Excel-2016+-green.svg)](https://office.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)]()

A comprehensive real-time risk management dashboard system that integrates Python data processing, Excel analytics, and Tableau visualization to provide live monitoring of trade risks, PnL, exposure, and limit breaches across trading desks.

## 🎯 Overview

This system provides real-time risk monitoring capabilities with:
- **Live Data Processing**: Updates every 5-10 seconds
- **Multi-Platform Integration**: Python + Excel + Tableau
- **Comprehensive Analytics**: 50+ calculated risk metrics
- **Interactive Dashboards**: 7 specialized Tableau dashboards
- **Production Ready**: Complete testing and documentation

## 📊 Key Features

### Real-Time Risk Monitoring
- **Portfolio Exposure Tracking**: $10.8B+ portfolio monitoring
- **Risk Metrics**: Position, Exposure, PnL, VaR calculations
- **Breach Detection**: Automated limit monitoring and alerts
- **Multi-dimensional Analysis**: Desk, trader, instrument, counterparty views

### Data Sources
- **Simulation Mode**: Realistic market data generation
- **Yahoo Finance Integration**: Live market data feeds
- **Configurable Switching**: Easy mode selection via environment variables

### Interactive Dashboards
- **Overview Dashboard**: High-level portfolio KPIs and breach monitoring
- **Limits & Breaches**: Detailed limit monitoring and breach analysis
- **Trader/Desk Drilldown**: Performance analysis by trader and desk
- **Counterparty Risk**: Exposure and concentration analysis
- **Instrument Detail**: Detailed analysis of individual instruments
- **Stress Testing**: Scenario analysis and stress testing
- **Regulatory Reporting**: Compliance and regulatory reporting

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Python Data   │    │   Excel Power   │    │  Tableau        │
│   Feeder        │───▶│   Query & KPIs  │───▶│  Dashboards     │
│   (Real-time)   │    │   (Analytics)   │    │  (Visualization)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Live Data     │    │   KPI Engine    │    │   Interactive   │
│   Generation    │    │   & Formulas    │    │   Analytics     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
Real-Time-Risk-Dashboard/
├── risk-dashboard/                 # Main project directory
│   ├── python/                    # Python data feeder system
│   │   ├── feeder.py             # Main application (293 lines)
│   │   ├── utils.py              # Utility functions (513 lines)
│   │   └── requirements.txt      # Python dependencies
│   ├── excel/                    # Excel integration
│   │   ├── PowerQuery_M_Code.txt # Power Query transformations
│   │   ├── Excel_Formulas.txt    # KPI calculation formulas
│   │   └── RiskDataModel.xlsx    # Excel workbook template
│   ├── tableau/                  # Tableau dashboards
│   │   ├── Dashboard_Specifications.txt    # Dashboard layouts
│   │   ├── Tableau_Calculated_Fields.txt   # Calculated fields
│   │   ├── RealTimeRisk.twbx     # Tableau workbook
│   │   └── datasource.tdsx       # Data source configuration
│   ├── data/                     # Data files
│   │   ├── seed/                 # Reference data
│   │   │   ├── instruments.csv   # Financial instruments
│   │   │   ├── counterparties.csv # Trading counterparties
│   │   │   └── limits.csv        # Risk limits
│   │   └── live/                 # Live data
│   │       ├── trades_live.csv   # Real-time trades
│   │       └── prices_live.csv   # Real-time prices
│   ├── ops/                      # Operational scripts
│   │   ├── refresh_tabcmd.sh     # Unix/Linux refresh script
│   │   ├── refresh_windows.ps1   # Windows refresh script
│   │   └── env.example           # Environment configuration
│   ├── tests/                    # Test suite
│   │   ├── test_schemas.py       # Schema validation tests
│   │   └── test_kpis.py          # KPI calculation tests
│   └── README.md                 # Detailed documentation
├── RISK_DASHBOARD_REPORT.md      # Executive report (Markdown)
├── RISK_DASHBOARD_REPORT.html    # Executive report (PDF-ready)
└── README.md                     # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Tableau Desktop 2020.3+
- Excel 2016+ with Power Query
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Tomminimas/Real-Time-Risk-Dashboard.git
   cd Real-Time-Risk-Dashboard
   ```

2. **Install Python dependencies**
   ```bash
   cd risk-dashboard
   pip install -r python/requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp ops/env.example .env
   # Edit .env file with your configuration
   ```

4. **Run the system**
   ```bash
   python python/feeder.py
   ```

### Configuration

Edit the `.env` file to configure:
- **Data Source**: `USE_YAHOO=0` (simulation) or `USE_YAHOO=1` (Yahoo Finance)
- **Timing**: `PRICE_POLL_SEC=10`, `TRADE_EMIT_SEC=5`
- **Data Management**: `MAX_ROWS=10000`
- **Logging**: `LOG_LEVEL=INFO`

## 📊 Dashboard Features

### 1. Overview Dashboard
- **Portfolio KPIs**: Total exposure, PnL, VaR
- **Breach Monitoring**: Real-time breach detection
- **Exposure Heatmap**: Visual risk distribution
- **Interactive Filters**: Date, desk, asset class, alert level

### 2. Limits & Breaches Dashboard
- **Breach Summary**: Detailed breach analysis
- **Trend Charts**: 24-hour breach frequency
- **Utilization Metrics**: Limit usage monitoring
- **Export Functionality**: Breach reports

### 3. Trader/Desk Drilldown Dashboard
- **Performance Attribution**: PnL waterfall charts
- **Risk Analysis**: Exposure and VaR comparison
- **Activity Timeline**: Visual trade flow
- **Drill-down Capabilities**: Detailed analysis

### 4. Counterparty Risk Dashboard
- **Exposure Analysis**: By counterparty and rating
- **Concentration Monitoring**: Geographic and sector limits
- **Credit Risk Scoring**: Automated risk assessment
- **Interactive Filtering**: Rating and country filters

### 5. Instrument Detail Dashboard
- **Price Charts**: Real-time price tracking
- **Trade Ladder**: Recent trades with PnL
- **Risk Metrics**: VaR, exposure, volatility gauges
- **Market Data**: Bid, ask, volume, open interest

### 6. Stress Testing Dashboard
- **Scenario Controls**: Market shock parameters
- **Impact Analysis**: PnL and VaR impact
- **Sensitivity Analysis**: Factor sensitivity heatmaps
- **What-if Capabilities**: Scenario comparison

### 7. Regulatory Reporting Dashboard
- **Compliance Metrics**: Regulatory limit monitoring
- **Audit Trails**: Complete transaction history
- **Reporting Tools**: Automated report generation
- **Framework Alignment**: Basel III, MiFID II compliance

## 🔧 Technical Implementation

### Core Risk Metrics
- **Position**: `SUM(IF [Side] = "BUY" THEN [Quantity] ELSE -[Quantity] END)`
- **Exposure**: `[Position] * [Multiplier] * [Mark Price]`
- **PnL Unrealized**: `[Position] * [Multiplier] * ([Mark Price] - [Trade Price])`
- **VaR 95%**: `1.65 * 0.02 * ABS([Exposure])`
- **Limit Breach**: `IF ABS([Exposure]) > [Limit Value] THEN "BREACH" ELSE "OK" END`

### Data Flow
1. **Python Feeder**: Generates live trades and prices
2. **Excel Power Query**: Transforms and loads data
3. **Tableau Extract**: Refreshes with new data
4. **Dashboard Updates**: Real-time visualization

### Performance Metrics
- **Data Processing**: 5-10 second updates
- **Memory Usage**: Efficient with automatic cleanup
- **Scalability**: Configurable limits and batch processing
- **Uptime**: Robust error handling and recovery

## 🧪 Testing

### Test Suite Coverage
- **Schema Validation**: 15+ test cases
- **KPI Calculations**: 10+ test cases
- **Data Integration**: 5+ test cases
- **Error Handling**: 5+ test cases

### Running Tests
```bash
cd risk-dashboard
python -m pytest tests/ -v
```

## 📈 Business Value

### Risk Management Benefits
- **Real-time Visibility**: Immediate insight into portfolio risks
- **Limit Compliance**: Automated breach detection and alerting
- **Multi-dimensional Analysis**: Comprehensive risk views
- **Regulatory Reporting**: Compliance metrics and audit trails

### Operational Efficiency
- **Automated Data Flow**: No manual data entry required
- **Real-time Updates**: Current market conditions reflected immediately
- **Scalable Architecture**: Easy addition of new instruments and desks
- **Integrated Workflow**: Seamless Excel and Tableau integration

## 🔮 Future Enhancements

### Short-term (1-3 months)
- Additional data sources (Bloomberg, Reuters)
- Advanced risk metrics (Expected Shortfall, Stress VaR)
- Mobile dashboard optimization
- Email/SMS alert system

### Medium-term (3-6 months)
- Machine learning predictive models
- RESTful API for external systems
- Monte Carlo simulations
- Enhanced regulatory compliance

### Long-term (6-12 months)
- Cloud deployment (AWS/Azure)
- Real-time streaming (Apache Kafka)
- 3D risk visualization
- AI-powered natural language queries

## 📋 Requirements

### Python Dependencies
```
pandas>=2.0.0
numpy>=1.24.0
yfinance>=0.2.18
python-dotenv>=1.0.0
requests>=2.31.0
schedule>=1.2.0
pytest>=7.4.0
pytest-mock>=3.11.0
```

### System Requirements
- **OS**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 2GB available space
- **Network**: Internet connection for Yahoo Finance data

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Ngoc Tran**
- GitHub: [@Tomminimas](https://github.com/Tomminimas)
- Project: Real-Time Risk Management Dashboard
- Date: October 3, 2025

## 📞 Support

For support and questions:
- Create an [issue](https://github.com/Tomminimas/Real-Time-Risk-Dashboard/issues)
- Review the [documentation](risk-dashboard/README.md)
- Check the [executive report](RISK_DASHBOARD_REPORT.md)

## 🏆 Acknowledgments

- Built with Python, Excel, and Tableau
- Inspired by modern risk management practices
- Designed for production financial environments
- Comprehensive testing and documentation

---

**Status**: ✅ Production Ready  
**Last Updated**: October 3, 2025  
**Version**: 1.0.0

⭐ **Star this repository if you find it helpful!**
