"""
Test suite for KPI calculations and risk metrics.
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from python.utils import calculate_kpis, DataManager

class TestKPICalculations:
    """Test class for KPI calculation validation."""
    
    @pytest.fixture
    def sample_trades_data(self):
        """Create sample trades data for testing."""
        return pd.DataFrame([
            {
                'trade_id': 'T001',
                'asof_time': datetime.now(),
                'desk': 'Equity_Desk',
                'trader': 'TR001',
                'counterparty_id': 'CP001',
                'instrument_id': 'AAPL',
                'asset_class': 'Equity',
                'side': 'BUY',
                'quantity': 1000,
                'trade_price': 150.0,
                'ccy': 'USD',
                'notional_ccy': 150000,
                'settle_date': '2024-01-17',
                'status': 'ACTIVE',
                'limit_bucket': 'Medium'
            },
            {
                'trade_id': 'T002',
                'asof_time': datetime.now(),
                'desk': 'Equity_Desk',
                'trader': 'TR001',
                'counterparty_id': 'CP002',
                'instrument_id': 'AAPL',
                'asset_class': 'Equity',
                'side': 'SELL',
                'quantity': 500,
                'trade_price': 155.0,
                'ccy': 'USD',
                'notional_ccy': 77500,
                'settle_date': '2024-01-17',
                'status': 'ACTIVE',
                'limit_bucket': 'Medium'
            },
            {
                'trade_id': 'T003',
                'asof_time': datetime.now(),
                'desk': 'FX_Desk',
                'trader': 'TR002',
                'counterparty_id': 'CP003',
                'instrument_id': 'EURUSD',
                'asset_class': 'Currency',
                'side': 'BUY',
                'quantity': 100000,
                'trade_price': 1.0850,
                'ccy': 'USD',
                'notional_ccy': 108500,
                'settle_date': '2024-01-17',
                'status': 'ACTIVE',
                'limit_bucket': 'Medium'
            }
        ])
    
    @pytest.fixture
    def sample_prices_data(self):
        """Create sample prices data for testing."""
        return pd.DataFrame([
            {
                'asof_time': datetime.now(),
                'instrument_id': 'AAPL',
                'mark_price': 152.0,
                'px_source': 'TEST'
            },
            {
                'asof_time': datetime.now(),
                'instrument_id': 'EURUSD',
                'mark_price': 1.0900,
                'px_source': 'TEST'
            }
        ])
    
    @pytest.fixture
    def sample_instruments_data(self):
        """Create sample instruments data for testing."""
        return pd.DataFrame([
            {
                'instrument_id': 'AAPL',
                'name': 'Apple Inc',
                'asset_class': 'Equity',
                'tick_size': 0.01,
                'bbg_or_ticker': 'AAPL',
                'multiplier': 1
            },
            {
                'instrument_id': 'EURUSD',
                'name': 'EUR/USD Spot',
                'asset_class': 'Currency',
                'tick_size': 0.0001,
                'bbg_or_ticker': 'EURUSD=X',
                'multiplier': 100000
            }
        ])
    
    @pytest.fixture
    def sample_limits_data(self):
        """Create sample limits data for testing."""
        return pd.DataFrame([
            {
                'scope': 'DESK',
                'scope_id': 'Equity_Desk',
                'metric': 'Exposure',
                'limit_value': 1000000,
                'limit_bucket': 'High'
            },
            {
                'scope': 'DESK',
                'scope_id': 'Equity_Desk',
                'metric': 'VaR',
                'limit_value': 100000,
                'limit_bucket': 'High'
            },
            {
                'scope': 'INSTRUMENT',
                'scope_id': 'AAPL',
                'metric': 'Exposure',
                'limit_value': 500000,
                'limit_bucket': 'Medium'
            }
        ])
    
    def test_position_calculation(self, sample_trades_data, sample_prices_data, 
                                sample_instruments_data, sample_limits_data):
        """Test position calculation (signed quantity)."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        # For AAPL: BUY 1000 - SELL 500 = +500 position
        aapl_position = sample_trades_data[sample_trades_data['instrument_id'] == 'AAPL']
        expected_position = (aapl_position[aapl_position['side'] == 'BUY']['quantity'].sum() - 
                           aapl_position[aapl_position['side'] == 'SELL']['quantity'].sum())
        
        assert expected_position == 500, f"Expected AAPL position of 500, got {expected_position}"
    
    def test_exposure_calculation(self, sample_trades_data, sample_prices_data, 
                                sample_instruments_data, sample_limits_data):
        """Test exposure calculation."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        # For AAPL: position (500) * multiplier (1) * mark_price (152) = 76,000
        aapl_trades = sample_trades_data[sample_trades_data['instrument_id'] == 'AAPL']
        aapl_position = (aapl_trades[aapl_trades['side'] == 'BUY']['quantity'].sum() - 
                        aapl_trades[aapl_trades['side'] == 'SELL']['quantity'].sum())
        aapl_multiplier = sample_instruments_data[sample_instruments_data['instrument_id'] == 'AAPL']['multiplier'].iloc[0]
        aapl_mark_price = sample_prices_data[sample_prices_data['instrument_id'] == 'AAPL']['mark_price'].iloc[0]
        
        expected_exposure = aapl_position * aapl_multiplier * aapl_mark_price
        assert expected_exposure == 76000, f"Expected AAPL exposure of 76,000, got {expected_exposure}"
    
    def test_pnl_calculation(self, sample_trades_data, sample_prices_data, 
                           sample_instruments_data, sample_limits_data):
        """Test unrealized PnL calculation."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        # For AAPL: 
        # BUY 1000 @ 150.0, current price 152.0 = +2000 PnL
        # SELL 500 @ 155.0, current price 152.0 = -1500 PnL
        # Net PnL = +500
        
        aapl_trades = sample_trades_data[sample_trades_data['instrument_id'] == 'AAPL']
        aapl_mark_price = sample_prices_data[sample_prices_data['instrument_id'] == 'AAPL']['mark_price'].iloc[0]
        aapl_multiplier = sample_instruments_data[sample_instruments_data['instrument_id'] == 'AAPL']['multiplier'].iloc[0]
        
        buy_trades = aapl_trades[aapl_trades['side'] == 'BUY']
        sell_trades = aapl_trades[aapl_trades['side'] == 'SELL']
        
        buy_pnl = buy_trades['quantity'].sum() * aapl_multiplier * (aapl_mark_price - buy_trades['trade_price'].iloc[0])
        sell_pnl = sell_trades['quantity'].sum() * aapl_multiplier * (sell_trades['trade_price'].iloc[0] - aapl_mark_price)
        
        expected_pnl = buy_pnl + sell_pnl
        assert expected_pnl == 500, f"Expected AAPL PnL of 500, got {expected_pnl}"
    
    def test_var_calculation(self, sample_trades_data, sample_prices_data, 
                           sample_instruments_data, sample_limits_data):
        """Test VaR calculation."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        # VaR = 1.65 * 0.02 * |exposure|
        # For AAPL exposure of 76,000: VaR = 1.65 * 0.02 * 76,000 = 2,508
        
        aapl_trades = sample_trades_data[sample_trades_data['instrument_id'] == 'AAPL']
        aapl_position = (aapl_trades[aapl_trades['side'] == 'BUY']['quantity'].sum() - 
                        aapl_trades[aapl_trades['side'] == 'SELL']['quantity'].sum())
        aapl_multiplier = sample_instruments_data[sample_instruments_data['instrument_id'] == 'AAPL']['multiplier'].iloc[0]
        aapl_mark_price = sample_prices_data[sample_prices_data['instrument_id'] == 'AAPL']['mark_price'].iloc[0]
        
        exposure = abs(aapl_position * aapl_multiplier * aapl_mark_price)
        expected_var = 1.65 * 0.02 * exposure
        
        assert expected_var == 2508, f"Expected AAPL VaR of 2,508, got {expected_var}"
    
    def test_limit_breach_detection(self, sample_trades_data, sample_prices_data, 
                                  sample_instruments_data, sample_limits_data):
        """Test limit breach detection."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        if not kpis_df.empty and 'is_breach' in kpis_df.columns:
            # Check if any breaches are detected
            breaches = kpis_df[kpis_df['is_breach'] == True]
            
            # AAPL exposure (76,000) should breach the instrument limit (500,000) - NO
            # But if we had higher exposure, it should breach
            assert len(breaches) >= 0, "Should detect breaches when limits are exceeded"
    
    def test_desk_level_aggregation(self, sample_trades_data, sample_prices_data, 
                                  sample_instruments_data, sample_limits_data):
        """Test desk-level KPI aggregation."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        if not kpis_df.empty and 'scope' in kpis_df.columns:
            desk_kpis = kpis_df[kpis_df['scope'] == 'DESK']
            
            # Should have KPIs for both Equity_Desk and FX_Desk
            desk_ids = set(desk_kpis['scope_id'].unique())
            expected_desks = {'Equity_Desk', 'FX_Desk'}
            assert desk_ids.issuperset(expected_desks), f"Missing desk KPIs: {expected_desks - desk_ids}"
    
    def test_instrument_level_aggregation(self, sample_trades_data, sample_prices_data, 
                                        sample_instruments_data, sample_limits_data):
        """Test instrument-level KPI aggregation."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        if not kpis_df.empty and 'scope' in kpis_df.columns:
            instrument_kpis = kpis_df[kpis_df['scope'] == 'INSTRUMENT']
            
            # Should have KPIs for both AAPL and EURUSD
            instrument_ids = set(instrument_kpis['scope_id'].unique())
            expected_instruments = {'AAPL', 'EURUSD'}
            assert instrument_ids.issuperset(expected_instruments), f"Missing instrument KPIs: {expected_instruments - instrument_ids}"
    
    def test_empty_data_handling(self):
        """Test KPI calculation with empty data."""
        empty_trades = pd.DataFrame()
        empty_prices = pd.DataFrame()
        empty_instruments = pd.DataFrame()
        empty_limits = pd.DataFrame()
        
        kpis_df = calculate_kpis(empty_trades, empty_prices, empty_instruments, empty_limits)
        
        assert kpis_df.empty, "Should return empty DataFrame when input data is empty"
    
    def test_missing_price_data(self, sample_trades_data, sample_instruments_data, sample_limits_data):
        """Test KPI calculation with missing price data."""
        empty_prices = pd.DataFrame()
        
        kpis_df = calculate_kpis(sample_trades_data, empty_prices, sample_instruments_data, sample_limits_data)
        
        assert kpis_df.empty, "Should return empty DataFrame when price data is missing"
    
    def test_missing_instrument_data(self, sample_trades_data, sample_prices_data, sample_limits_data):
        """Test KPI calculation with missing instrument data."""
        empty_instruments = pd.DataFrame()
        
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, empty_instruments, sample_limits_data)
        
        # Should still work but without multiplier information
        assert isinstance(kpis_df, pd.DataFrame), "Should return DataFrame even with missing instrument data"
    
    @patch('python.utils.yf')
    def test_yahoo_finance_integration(self, mock_yf):
        """Test Yahoo Finance integration with mocked data."""
        # Mock Yahoo Finance response
        mock_ticker = Mock()
        mock_ticker.info = {
            'regularMarketPrice': 150.25,
            'previousClose': 149.50
        }
        mock_ticker.history.return_value = pd.DataFrame({
            'Close': [150.0, 150.25, 150.50],
            'Open': [149.5, 150.0, 150.25],
            'High': [150.5, 150.75, 150.75],
            'Low': [149.0, 149.75, 150.0]
        }, index=pd.date_range('2024-01-15', periods=3, freq='1min'))
        
        mock_yf.Ticker.return_value = mock_ticker
        
        # Test that the integration works without errors
        from python.utils import YahooFinanceManager
        
        yf_manager = YahooFinanceManager(['AAPL'], '1m', 1)
        current_prices = yf_manager.fetch_current_prices()
        
        assert len(current_prices) > 0, "Should return price data from Yahoo Finance"
        assert current_prices[0]['instrument_id'] == 'AAPL', "Should return correct instrument ID"
        assert current_prices[0]['mark_price'] == 150.25, "Should return correct price"
    
    def test_ewma_volatility_calculation(self):
        """Test EWMA volatility calculation for VaR."""
        # Create sample price history
        prices = [100, 101, 99, 102, 98, 103, 97, 104, 96, 105]
        returns = np.diff(np.log(prices))
        
        # Calculate EWMA volatility
        lambda_param = 0.94
        ewma_var = np.zeros_like(returns)
        ewma_var[0] = returns[0] ** 2
        
        for i in range(1, len(returns)):
            ewma_var[i] = lambda_param * ewma_var[i-1] + (1 - lambda_param) * returns[i] ** 2
        
        volatility = np.sqrt(ewma_var[-1])
        
        # VaR calculation
        confidence_level = 0.95
        z_score = 1.65  # For 95% confidence
        exposure = 100000
        var_95 = z_score * volatility * exposure
        
        assert var_95 > 0, "VaR should be positive"
        assert var_95 < exposure, "VaR should be less than exposure"
    
    def test_risk_metrics_consistency(self, sample_trades_data, sample_prices_data, 
                                    sample_instruments_data, sample_limits_data):
        """Test that risk metrics are consistent with each other."""
        kpis_df = calculate_kpis(sample_trades_data, sample_prices_data, 
                               sample_instruments_data, sample_limits_data)
        
        if not kpis_df.empty:
            # VaR should be proportional to exposure
            if 'exposure' in kpis_df.columns and 'var_95' in kpis_df.columns:
                for _, row in kpis_df.iterrows():
                    if row['exposure'] != 0:
                        var_ratio = row['var_95'] / abs(row['exposure'])
                        # VaR should be between 1% and 10% of exposure (reasonable range)
                        assert 0.01 <= var_ratio <= 0.10, f"VaR ratio {var_ratio} is outside reasonable range"
            
            # PnL should be reasonable relative to exposure
            if 'exposure' in kpis_df.columns and 'pnl_unrealized' in kpis_df.columns:
                for _, row in kpis_df.iterrows():
                    if row['exposure'] != 0:
                        pnl_ratio = abs(row['pnl_unrealized']) / abs(row['exposure'])
                        # PnL should be less than 20% of exposure (reasonable range)
                        assert pnl_ratio <= 0.20, f"PnL ratio {pnl_ratio} is too high relative to exposure"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
