"""
Utility functions for the Risk Dashboard system.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import os
from typing import Dict, List, Optional, Tuple
import yfinance as yf

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('risk_dashboard.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DataManager:
    """Manages data operations for the risk dashboard."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.seed_dir = os.path.join(data_dir, "seed")
        self.live_dir = os.path.join(data_dir, "live")
        
    def load_instruments(self) -> pd.DataFrame:
        """Load instruments from seed data."""
        try:
            df = pd.read_csv(os.path.join(self.seed_dir, "instruments.csv"))
            logger.info(f"Loaded {len(df)} instruments")
            return df
        except Exception as e:
            logger.error(f"Error loading instruments: {e}")
            return pd.DataFrame()
    
    def load_counterparties(self) -> pd.DataFrame:
        """Load counterparties from seed data."""
        try:
            df = pd.read_csv(os.path.join(self.seed_dir, "counterparties.csv"))
            logger.info(f"Loaded {len(df)} counterparties")
            return df
        except Exception as e:
            logger.error(f"Error loading counterparties: {e}")
            return pd.DataFrame()
    
    def load_limits(self) -> pd.DataFrame:
        """Load limits from seed data."""
        try:
            df = pd.read_csv(os.path.join(self.seed_dir, "limits.csv"))
            logger.info(f"Loaded {len(df)} limits")
            return df
        except Exception as e:
            logger.error(f"Error loading limits: {e}")
            return pd.DataFrame()
    
    def load_trades(self) -> pd.DataFrame:
        """Load live trades data."""
        try:
            file_path = os.path.join(self.live_dir, "trades_live.csv")
            if os.path.exists(file_path):
                df = pd.read_csv(file_path)
                df['asof_time'] = pd.to_datetime(df['asof_time'])
                logger.info(f"Loaded {len(df)} trades")
                return df
            else:
                logger.warning("Trades file not found, returning empty DataFrame")
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error loading trades: {e}")
            return pd.DataFrame()
    
    def load_prices(self) -> pd.DataFrame:
        """Load live prices data."""
        try:
            file_path = os.path.join(self.live_dir, "prices_live.csv")
            if os.path.exists(file_path):
                df = pd.read_csv(file_path)
                df['asof_time'] = pd.to_datetime(df['asof_time'])
                logger.info(f"Loaded {len(df)} prices")
                return df
            else:
                logger.warning("Prices file not found, returning empty DataFrame")
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error loading prices: {e}")
            return pd.DataFrame()
    
    def save_trades(self, df: pd.DataFrame) -> None:
        """Save trades data to CSV."""
        try:
            file_path = os.path.join(self.live_dir, "trades_live.csv")
            df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(df)} trades to {file_path}")
        except Exception as e:
            logger.error(f"Error saving trades: {e}")
    
    def save_prices(self, df: pd.DataFrame) -> None:
        """Save prices data to CSV."""
        try:
            file_path = os.path.join(self.live_dir, "prices_live.csv")
            df.to_csv(file_path, index=False)
            logger.info(f"Saved {len(df)} prices to {file_path}")
        except Exception as e:
            logger.error(f"Error saving prices: {e}")
    
    def append_trade(self, trade_data: Dict) -> None:
        """Append a single trade to the trades file."""
        try:
            trades_df = self.load_trades()
            new_trade = pd.DataFrame([trade_data])
            trades_df = pd.concat([trades_df, new_trade], ignore_index=True)
            self.save_trades(trades_df)
        except Exception as e:
            logger.error(f"Error appending trade: {e}")
    
    def append_prices(self, prices_data: List[Dict]) -> None:
        """Append new prices to the prices file."""
        try:
            prices_df = self.load_prices()
            new_prices = pd.DataFrame(prices_data)
            prices_df = pd.concat([prices_df, new_prices], ignore_index=True)
            self.save_prices(prices_df)
        except Exception as e:
            logger.error(f"Error appending prices: {e}")

class PriceGenerator:
    """Generates realistic price data for simulation."""
    
    def __init__(self, instruments_df: pd.DataFrame):
        self.instruments_df = instruments_df
        self.price_history = {}
        self._initialize_prices()
    
    def _initialize_prices(self):
        """Initialize starting prices for each instrument."""
        for _, instrument in self.instruments_df.iterrows():
            instrument_id = instrument['instrument_id']
            if instrument['asset_class'] == 'Equity':
                base_price = np.random.uniform(50, 500)
            elif instrument['asset_class'] == 'Currency':
                base_price = np.random.uniform(0.8, 1.5)
            elif instrument['asset_class'] == 'Commodity':
                base_price = np.random.uniform(20, 300)
            elif instrument['asset_class'] == 'Interest Rate':
                base_price = np.random.uniform(100, 150)
            else:
                base_price = np.random.uniform(100, 1000)
            
            self.price_history[instrument_id] = [base_price]
    
    def generate_next_prices(self) -> List[Dict]:
        """Generate next set of prices using random walk."""
        current_time = datetime.now()
        new_prices = []
        
        for _, instrument in self.instruments_df.iterrows():
            instrument_id = instrument['instrument_id']
            current_price = self.price_history[instrument_id][-1]
            
            # Generate random walk with different volatilities by asset class
            if instrument['asset_class'] == 'Equity':
                volatility = 0.02  # 2% daily volatility
            elif instrument['asset_class'] == 'Currency':
                volatility = 0.01  # 1% daily volatility
            elif instrument['asset_class'] == 'Commodity':
                volatility = 0.03  # 3% daily volatility
            else:
                volatility = 0.015  # 1.5% daily volatility
            
            # Random walk with drift
            drift = np.random.normal(0, volatility)
            new_price = current_price * (1 + drift)
            
            # Apply tick size
            tick_size = instrument['tick_size']
            new_price = round(new_price / tick_size) * tick_size
            
            # Ensure positive prices
            new_price = max(new_price, tick_size)
            
            self.price_history[instrument_id].append(new_price)
            
            new_prices.append({
                'asof_time': current_time,
                'instrument_id': instrument_id,
                'mark_price': new_price,
                'px_source': 'SIMULATION'
            })
        
        return new_prices

class TradeGenerator:
    """Generates realistic trade data for simulation."""
    
    def __init__(self, instruments_df: pd.DataFrame, counterparties_df: pd.DataFrame):
        self.instruments_df = instruments_df
        self.counterparties_df = counterparties_df
        self.trade_counter = 1000  # Start from T1000
        
        # Define desks and traders
        self.desks = ['Equity_Desk', 'FX_Desk', 'Commodity_Desk', 'Interest_Rate_Desk']
        self.traders = ['TR001', 'TR002', 'TR003', 'TR004', 'TR005']
        
    def generate_trade(self, current_prices: Dict[str, float]) -> Dict:
        """Generate a single trade."""
        # Select random instrument
        instrument = self.instruments_df.sample(1).iloc[0]
        instrument_id = instrument['instrument_id']
        current_price = current_prices.get(instrument_id, 100.0)
        
        # Select random counterparty
        counterparty = self.counterparties_df.sample(1).iloc[0]
        
        # Generate trade parameters
        side = np.random.choice(['BUY', 'SELL'])
        
        # Quantity based on asset class
        if instrument['asset_class'] == 'Equity':
            quantity = np.random.randint(100, 5000)
        elif instrument['asset_class'] == 'Currency':
            quantity = np.random.randint(10000, 1000000)
        elif instrument['asset_class'] == 'Commodity':
            quantity = np.random.randint(1, 100)
        else:
            quantity = np.random.randint(10, 1000)
        
        # Add small slippage to current price
        slippage = np.random.uniform(-0.001, 0.001)  # ±0.1% slippage
        trade_price = current_price * (1 + slippage)
        trade_price = round(trade_price / instrument['tick_size']) * instrument['tick_size']
        
        # Calculate notional
        notional = quantity * instrument['multiplier'] * trade_price
        
        # Determine limit bucket based on notional
        if notional > 1000000:
            limit_bucket = 'High'
        elif notional > 100000:
            limit_bucket = 'Medium'
        else:
            limit_bucket = 'Low'
        
        self.trade_counter += 1
        
        return {
            'trade_id': f'T{self.trade_counter:03d}',
            'asof_time': datetime.now(),
            'desk': np.random.choice(self.desks),
            'trader': np.random.choice(self.traders),
            'counterparty_id': counterparty['counterparty_id'],
            'instrument_id': instrument_id,
            'asset_class': instrument['asset_class'],
            'side': side,
            'quantity': quantity,
            'trade_price': trade_price,
            'ccy': 'USD',
            'notional_ccy': notional,
            'settle_date': (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d'),
            'status': 'ACTIVE',
            'limit_bucket': limit_bucket
        }

class YahooFinanceManager:
    """Manages Yahoo Finance data fetching."""
    
    def __init__(self, tickers: List[str], interval: str = '1m', lookback_days: int = 1):
        self.tickers = tickers
        self.interval = interval
        self.lookback_days = lookback_days
        self.last_prices = {}
        
    def fetch_historical_data(self) -> pd.DataFrame:
        """Fetch historical data for backfill."""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=self.lookback_days)
            
            all_data = []
            
            for ticker in self.tickers:
                try:
                    yf_ticker = yf.Ticker(ticker)
                    hist = yf_ticker.history(
                        start=start_date,
                        end=end_date,
                        interval=self.interval
                    )
                    
                    if not hist.empty:
                        for timestamp, row in hist.iterrows():
                            all_data.append({
                                'asof_time': timestamp,
                                'instrument_id': ticker,
                                'mark_price': row['Close'],
                                'px_source': 'YAHOO'
                            })
                            self.last_prices[ticker] = row['Close']
                    
                    logger.info(f"Fetched {len(hist)} records for {ticker}")
                    
                except Exception as e:
                    logger.error(f"Error fetching data for {ticker}: {e}")
                    continue
            
            return pd.DataFrame(all_data)
            
        except Exception as e:
            logger.error(f"Error in fetch_historical_data: {e}")
            return pd.DataFrame()
    
    def fetch_current_prices(self) -> List[Dict]:
        """Fetch current prices for all tickers."""
        current_time = datetime.now()
        new_prices = []
        
        for ticker in self.tickers:
            try:
                yf_ticker = yf.Ticker(ticker)
                info = yf_ticker.info
                
                if 'regularMarketPrice' in info:
                    price = info['regularMarketPrice']
                elif 'previousClose' in info:
                    price = info['previousClose']
                else:
                    logger.warning(f"No price data available for {ticker}")
                    continue
                
                new_prices.append({
                    'asof_time': current_time,
                    'instrument_id': ticker,
                    'mark_price': price,
                    'px_source': 'YAHOO'
                })
                
                self.last_prices[ticker] = price
                
            except Exception as e:
                logger.error(f"Error fetching current price for {ticker}: {e}")
                continue
        
        return new_prices
    
    def update_instruments_csv(self, instruments_df: pd.DataFrame) -> pd.DataFrame:
        """Update instruments.csv with Yahoo Finance tickers."""
        try:
            # Get existing instruments
            existing_tickers = set(instruments_df['bbg_or_ticker'].tolist())
            
            # Add new tickers
            new_instruments = []
            for ticker in self.tickers:
                if ticker not in existing_tickers:
                    # Infer asset class from ticker
                    if '=X' in ticker:
                        asset_class = 'Currency'
                        tick_size = 0.0001
                        multiplier = 100000
                    elif '=F' in ticker:
                        asset_class = 'Commodity'
                        tick_size = 0.01
                        multiplier = 1000
                    else:
                        asset_class = 'Equity'
                        tick_size = 0.01
                        multiplier = 1
                    
                    new_instruments.append({
                        'instrument_id': ticker,
                        'name': ticker,
                        'asset_class': asset_class,
                        'tick_size': tick_size,
                        'bbg_or_ticker': ticker,
                        'multiplier': multiplier
                    })
            
            if new_instruments:
                new_df = pd.DataFrame(new_instruments)
                instruments_df = pd.concat([instruments_df, new_df], ignore_index=True)
                logger.info(f"Added {len(new_instruments)} new instruments from Yahoo Finance")
            
            return instruments_df
            
        except Exception as e:
            logger.error(f"Error updating instruments CSV: {e}")
            return instruments_df

def calculate_kpis(trades_df: pd.DataFrame, prices_df: pd.DataFrame, 
                  instruments_df: pd.DataFrame, limits_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate KPIs for the risk dashboard."""
    try:
        if trades_df.empty or prices_df.empty:
            return pd.DataFrame()
        
        # Merge trades with prices and instruments
        trades_with_prices = trades_df.merge(
            prices_df.groupby('instrument_id')['mark_price'].last().reset_index(),
            on='instrument_id',
            how='left'
        )
        
        trades_with_instruments = trades_with_prices.merge(
            instruments_df[['instrument_id', 'multiplier']],
            on='instrument_id',
            how='left'
        )
        
        # Calculate signed quantity
        trades_with_instruments['signed_qty'] = trades_with_instruments.apply(
            lambda x: x['quantity'] if x['side'] == 'BUY' else -x['quantity'], axis=1
        )
        
        # Calculate KPIs by various dimensions
        kpi_data = []
        
        # By instrument
        instrument_kpis = trades_with_instruments.groupby('instrument_id').agg({
            'signed_qty': 'sum',  # Position
            'quantity': lambda x: abs(x).sum(),  # Total quantity
            'trade_price': 'mean',
            'mark_price': 'first',
            'multiplier': 'first'
        }).reset_index()
        
        instrument_kpis['exposure'] = (
            instrument_kpis['signed_qty'] * 
            instrument_kpis['multiplier'] * 
            instrument_kpis['mark_price']
        )
        
        instrument_kpis['pnl_unrealized'] = (
            instrument_kpis['signed_qty'] * 
            instrument_kpis['multiplier'] * 
            (instrument_kpis['mark_price'] - instrument_kpis['trade_price'])
        )
        
        # Add scope information
        instrument_kpis['scope'] = 'INSTRUMENT'
        instrument_kpis['scope_id'] = instrument_kpis['instrument_id']
        
        kpi_data.extend(instrument_kpis.to_dict('records'))
        
        # By desk
        desk_kpis = trades_with_instruments.groupby('desk').agg({
            'signed_qty': 'sum',
            'quantity': lambda x: abs(x).sum(),
            'trade_price': 'mean',
            'mark_price': 'mean',
            'multiplier': 'mean'
        }).reset_index()
        
        desk_kpis['exposure'] = (
            desk_kpis['signed_qty'] * 
            desk_kpis['multiplier'] * 
            desk_kpis['mark_price']
        )
        
        desk_kpis['pnl_unrealized'] = (
            desk_kpis['signed_qty'] * 
            desk_kpis['multiplier'] * 
            (desk_kpis['mark_price'] - desk_kpis['trade_price'])
        )
        
        desk_kpis['scope'] = 'DESK'
        desk_kpis['scope_id'] = desk_kpis['desk']
        
        kpi_data.extend(desk_kpis.to_dict('records'))
        
        # Calculate VaR (simplified EWMA)
        for kpi in kpi_data:
            exposure = abs(kpi['exposure'])
            # Simplified VaR calculation (1.65 * 0.02 * exposure)
            kpi['var_95'] = 1.65 * 0.02 * exposure
        
        # Check limit breaches
        kpi_df = pd.DataFrame(kpi_data)
        if not kpi_df.empty and not limits_df.empty:
            breach_data = []
            for _, kpi in kpi_df.iterrows():
                scope_limits = limits_df[
                    (limits_df['scope'] == kpi['scope']) & 
                    (limits_df['scope_id'] == kpi['scope_id'])
                ]
                
                for _, limit in scope_limits.iterrows():
                    metric_value = kpi.get(limit['metric'].lower(), 0)
                    is_breach = abs(metric_value) > limit['limit_value']
                    
                    breach_data.append({
                        'scope': kpi['scope'],
                        'scope_id': kpi['scope_id'],
                        'metric': limit['metric'],
                        'metric_value': metric_value,
                        'limit_value': limit['limit_value'],
                        'is_breach': is_breach,
                        'limit_bucket': limit['limit_bucket']
                    })
            
            breach_df = pd.DataFrame(breach_data)
            return breach_df
        
        return kpi_df
        
    except Exception as e:
        logger.error(f"Error calculating KPIs: {e}")
        return pd.DataFrame()
