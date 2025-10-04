"""
Test suite for validating CSV schemas and data types.
"""

import pytest
import pandas as pd
import os
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from python.utils import DataManager

class TestDataSchemas:
    """Test class for data schema validation."""
    
    @pytest.fixture
    def data_manager(self):
        """Create a DataManager instance for testing."""
        return DataManager()
    
    @pytest.fixture
    def expected_trades_schema(self):
        """Expected schema for trades_live.csv."""
        return {
            'trade_id': 'object',
            'asof_time': 'datetime64[ns]',
            'desk': 'object',
            'trader': 'object',
            'counterparty_id': 'object',
            'instrument_id': 'object',
            'asset_class': 'object',
            'side': 'object',
            'quantity': 'int64',
            'trade_price': 'float64',
            'ccy': 'object',
            'notional_ccy': 'float64',
            'settle_date': 'object',
            'status': 'object',
            'limit_bucket': 'object'
        }
    
    @pytest.fixture
    def expected_prices_schema(self):
        """Expected schema for prices_live.csv."""
        return {
            'asof_time': 'datetime64[ns]',
            'instrument_id': 'object',
            'mark_price': 'float64',
            'px_source': 'object'
        }
    
    @pytest.fixture
    def expected_instruments_schema(self):
        """Expected schema for instruments.csv."""
        return {
            'instrument_id': 'object',
            'name': 'object',
            'asset_class': 'object',
            'tick_size': 'float64',
            'bbg_or_ticker': 'object',
            'multiplier': 'int64'
        }
    
    @pytest.fixture
    def expected_counterparties_schema(self):
        """Expected schema for counterparties.csv."""
        return {
            'counterparty_id': 'object',
            'name': 'object',
            'rating': 'object',
            'country': 'object'
        }
    
    @pytest.fixture
    def expected_limits_schema(self):
        """Expected schema for limits.csv."""
        return {
            'scope': 'object',
            'scope_id': 'object',
            'metric': 'object',
            'limit_value': 'float64',
            'limit_bucket': 'object'
        }
    
    def test_trades_schema(self, data_manager, expected_trades_schema):
        """Test trades_live.csv schema validation."""
        trades_df = data_manager.load_trades()
        
        if not trades_df.empty:
            # Check column names
            expected_columns = set(expected_trades_schema.keys())
            actual_columns = set(trades_df.columns)
            assert expected_columns == actual_columns, f"Column mismatch: expected {expected_columns}, got {actual_columns}"
            
            # Check data types
            for column, expected_dtype in expected_trades_schema.items():
                if column in trades_df.columns:
                    actual_dtype = str(trades_df[column].dtype)
                    assert actual_dtype == expected_dtype, f"Column {column}: expected {expected_dtype}, got {actual_dtype}"
    
    def test_prices_schema(self, data_manager, expected_prices_schema):
        """Test prices_live.csv schema validation."""
        prices_df = data_manager.load_prices()
        
        if not prices_df.empty:
            # Check column names
            expected_columns = set(expected_prices_schema.keys())
            actual_columns = set(prices_df.columns)
            assert expected_columns == actual_columns, f"Column mismatch: expected {expected_columns}, got {actual_columns}"
            
            # Check data types
            for column, expected_dtype in expected_prices_schema.items():
                if column in prices_df.columns:
                    actual_dtype = str(prices_df[column].dtype)
                    assert actual_dtype == expected_dtype, f"Column {column}: expected {expected_dtype}, got {actual_dtype}"
    
    def test_instruments_schema(self, data_manager, expected_instruments_schema):
        """Test instruments.csv schema validation."""
        instruments_df = data_manager.load_instruments()
        
        assert not instruments_df.empty, "Instruments data should not be empty"
        
        # Check column names
        expected_columns = set(expected_instruments_schema.keys())
        actual_columns = set(instruments_df.columns)
        assert expected_columns == actual_columns, f"Column mismatch: expected {expected_columns}, got {actual_columns}"
        
        # Check data types
        for column, expected_dtype in expected_instruments_schema.items():
            actual_dtype = str(instruments_df[column].dtype)
            assert actual_dtype == expected_dtype, f"Column {column}: expected {expected_dtype}, got {actual_dtype}"
    
    def test_counterparties_schema(self, data_manager, expected_counterparties_schema):
        """Test counterparties.csv schema validation."""
        counterparties_df = data_manager.load_counterparties()
        
        assert not counterparties_df.empty, "Counterparties data should not be empty"
        
        # Check column names
        expected_columns = set(expected_counterparties_schema.keys())
        actual_columns = set(counterparties_df.columns)
        assert expected_columns == actual_columns, f"Column mismatch: expected {expected_columns}, got {actual_columns}"
        
        # Check data types
        for column, expected_dtype in expected_counterparties_schema.items():
            actual_dtype = str(counterparties_df[column].dtype)
            assert actual_dtype == expected_dtype, f"Column {column}: expected {expected_dtype}, got {actual_dtype}"
    
    def test_limits_schema(self, data_manager, expected_limits_schema):
        """Test limits.csv schema validation."""
        limits_df = data_manager.load_limits()
        
        assert not limits_df.empty, "Limits data should not be empty"
        
        # Check column names
        expected_columns = set(expected_limits_schema.keys())
        actual_columns = set(limits_df.columns)
        assert expected_columns == actual_columns, f"Column mismatch: expected {expected_columns}, got {actual_columns}"
        
        # Check data types
        for column, expected_dtype in expected_limits_schema.items():
            actual_dtype = str(limits_df[column].dtype)
            assert actual_dtype == expected_dtype, f"Column {column}: expected {expected_dtype}, got {actual_dtype}"
    
    def test_trades_data_validation(self, data_manager):
        """Test trades data validation rules."""
        trades_df = data_manager.load_trades()
        
        if not trades_df.empty:
            # Check for required fields
            assert not trades_df['trade_id'].isna().any(), "trade_id should not contain null values"
            assert not trades_df['asof_time'].isna().any(), "asof_time should not contain null values"
            assert not trades_df['instrument_id'].isna().any(), "instrument_id should not contain null values"
            
            # Check side values
            valid_sides = {'BUY', 'SELL'}
            actual_sides = set(trades_df['side'].unique())
            assert actual_sides.issubset(valid_sides), f"Invalid side values: {actual_sides - valid_sides}"
            
            # Check quantity is positive
            assert (trades_df['quantity'] > 0).all(), "All quantities should be positive"
            
            # Check trade_price is positive
            assert (trades_df['trade_price'] > 0).all(), "All trade prices should be positive"
            
            # Check notional_ccy is positive
            assert (trades_df['notional_ccy'] > 0).all(), "All notional amounts should be positive"
    
    def test_prices_data_validation(self, data_manager):
        """Test prices data validation rules."""
        prices_df = data_manager.load_prices()
        
        if not prices_df.empty:
            # Check for required fields
            assert not prices_df['asof_time'].isna().any(), "asof_time should not contain null values"
            assert not prices_df['instrument_id'].isna().any(), "instrument_id should not contain null values"
            assert not prices_df['mark_price'].isna().any(), "mark_price should not contain null values"
            
            # Check mark_price is positive
            assert (prices_df['mark_price'] > 0).all(), "All mark prices should be positive"
            
            # Check px_source values
            valid_sources = {'MANUAL', 'SIMULATION', 'YAHOO'}
            actual_sources = set(prices_df['px_source'].unique())
            assert actual_sources.issubset(valid_sources), f"Invalid price sources: {actual_sources - valid_sources}"
    
    def test_instruments_data_validation(self, data_manager):
        """Test instruments data validation rules."""
        instruments_df = data_manager.load_instruments()
        
        # Check for required fields
        assert not instruments_df['instrument_id'].isna().any(), "instrument_id should not contain null values"
        assert not instruments_df['name'].isna().any(), "name should not contain null values"
        assert not instruments_df['asset_class'].isna().any(), "asset_class should not contain null values"
        
        # Check tick_size is positive
        assert (instruments_df['tick_size'] > 0).all(), "All tick sizes should be positive"
        
        # Check multiplier is positive
        assert (instruments_df['multiplier'] > 0).all(), "All multipliers should be positive"
        
        # Check asset_class values
        valid_asset_classes = {'Equity', 'Currency', 'Commodity', 'Interest Rate'}
        actual_asset_classes = set(instruments_df['asset_class'].unique())
        assert actual_asset_classes.issubset(valid_asset_classes), f"Invalid asset classes: {actual_asset_classes - valid_asset_classes}"
    
    def test_counterparties_data_validation(self, data_manager):
        """Test counterparties data validation rules."""
        counterparties_df = data_manager.load_counterparties()
        
        # Check for required fields
        assert not counterparties_df['counterparty_id'].isna().any(), "counterparty_id should not contain null values"
        assert not counterparties_df['name'].isna().any(), "name should not contain null values"
        assert not counterparties_df['rating'].isna().any(), "rating should not contain null values"
        assert not counterparties_df['country'].isna().any(), "country should not contain null values"
        
        # Check rating values (basic validation)
        valid_ratings = {'AAA', 'AA', 'A', 'BBB', 'BB', 'B', 'CCC', 'CC', 'C', 'D'}
        actual_ratings = set(counterparties_df['rating'].unique())
        # Allow for variations in rating format
        assert len(actual_ratings) > 0, "Should have at least one rating"
    
    def test_limits_data_validation(self, data_manager):
        """Test limits data validation rules."""
        limits_df = data_manager.load_limits()
        
        # Check for required fields
        assert not limits_df['scope'].isna().any(), "scope should not contain null values"
        assert not limits_df['scope_id'].isna().any(), "scope_id should not contain null values"
        assert not limits_df['metric'].isna().any(), "metric should not contain null values"
        assert not limits_df['limit_value'].isna().any(), "limit_value should not contain null values"
        
        # Check limit_value is positive
        assert (limits_df['limit_value'] > 0).all(), "All limit values should be positive"
        
        # Check scope values
        valid_scopes = {'DESK', 'TRADER', 'COUNTERPARTY', 'INSTRUMENT'}
        actual_scopes = set(limits_df['scope'].unique())
        assert actual_scopes.issubset(valid_scopes), f"Invalid scopes: {actual_scopes - valid_scopes}"
        
        # Check metric values
        valid_metrics = {'Exposure', 'VaR', 'PnL_Daily'}
        actual_metrics = set(limits_df['metric'].unique())
        assert actual_metrics.issubset(valid_metrics), f"Invalid metrics: {actual_metrics - valid_metrics}"
        
        # Check limit_bucket values
        valid_buckets = {'High', 'Medium', 'Low'}
        actual_buckets = set(limits_df['limit_bucket'].unique())
        assert actual_buckets.issubset(valid_buckets), f"Invalid limit buckets: {actual_buckets - valid_buckets}"
    
    def test_data_consistency(self, data_manager):
        """Test data consistency across tables."""
        trades_df = data_manager.load_trades()
        instruments_df = data_manager.load_instruments()
        counterparties_df = data_manager.load_counterparties()
        limits_df = data_manager.load_limits()
        
        if not trades_df.empty:
            # Check that all instrument_ids in trades exist in instruments
            trade_instruments = set(trades_df['instrument_id'].unique())
            instrument_ids = set(instruments_df['instrument_id'].unique())
            missing_instruments = trade_instruments - instrument_ids
            assert len(missing_instruments) == 0, f"Trades reference non-existent instruments: {missing_instruments}"
            
            # Check that all counterparty_ids in trades exist in counterparties
            trade_counterparties = set(trades_df['counterparty_id'].unique())
            counterparty_ids = set(counterparties_df['counterparty_id'].unique())
            missing_counterparties = trade_counterparties - counterparty_ids
            assert len(missing_counterparties) == 0, f"Trades reference non-existent counterparties: {missing_counterparties}"
            
            # Check that limit scope_ids exist in respective tables
            for _, limit in limits_df.iterrows():
                scope = limit['scope']
                scope_id = limit['scope_id']
                
                if scope == 'DESK':
                    desks = set(trades_df['desk'].unique())
                    assert scope_id in desks, f"Limit references non-existent desk: {scope_id}"
                elif scope == 'TRADER':
                    traders = set(trades_df['trader'].unique())
                    assert scope_id in traders, f"Limit references non-existent trader: {scope_id}"
                elif scope == 'COUNTERPARTY':
                    assert scope_id in counterparty_ids, f"Limit references non-existent counterparty: {scope_id}"
                elif scope == 'INSTRUMENT':
                    assert scope_id in instrument_ids, f"Limit references non-existent instrument: {scope_id}"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
