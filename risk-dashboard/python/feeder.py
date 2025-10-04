#!/usr/bin/env python3
"""
Real-Time Risk Dashboard Data Feeder

This script provides two modes of operation:
1. Simulated Mode: Generates random walk prices and synthetic trades
2. Yahoo Finance Mode: Fetches real market data and generates trades based on it

Usage:
    python feeder.py

Configuration is controlled via environment variables or .env file.
"""

import os
import sys
import time
import signal
import threading
from datetime import datetime, timedelta
from typing import Dict, List
import pandas as pd
from dotenv import load_dotenv

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils import (
    DataManager, PriceGenerator, TradeGenerator, 
    YahooFinanceManager, calculate_kpis, logger
)

class RiskDashboardFeeder:
    """Main feeder class for the Risk Dashboard system."""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Configuration
        self.use_yahoo = os.getenv('USE_YAHOO', '0') == '1'
        self.yf_tickers = os.getenv('YF_TICKERS', 'AAPL,MSFT,TSLA,EURUSD=X,CL=F').split(',')
        self.yf_interval = os.getenv('YF_INTERVAL', '1m')
        self.yf_lookback_days = int(os.getenv('YF_LOOKBACK', '1'))
        self.price_poll_sec = int(os.getenv('PRICE_POLL_SEC', '10'))
        self.trade_emit_sec = int(os.getenv('TRADE_EMIT_SEC', '5'))
        self.max_rows = int(os.getenv('MAX_ROWS', '10000'))
        
        # Initialize data manager
        self.data_manager = DataManager()
        
        # Load reference data
        self.instruments_df = self.data_manager.load_instruments()
        self.counterparties_df = self.data_manager.load_counterparties()
        self.limits_df = self.data_manager.load_limits()
        
        # Initialize generators
        if self.use_yahoo:
            self.yahoo_manager = YahooFinanceManager(
                self.yf_tickers, self.yf_interval, self.yf_lookback_days
            )
            # Update instruments with Yahoo tickers
            self.instruments_df = self.yahoo_manager.update_instruments_csv(self.instruments_df)
            logger.info("Initialized Yahoo Finance mode")
        else:
            self.price_generator = PriceGenerator(self.instruments_df)
            logger.info("Initialized simulation mode")
        
        self.trade_generator = TradeGenerator(self.instruments_df, self.counterparties_df)
        
        # Control flags
        self.running = False
        self.price_thread = None
        self.trade_thread = None
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        logger.info(f"Received signal {signum}, shutting down...")
        self.stop()
    
    def _cleanup_old_data(self):
        """Remove old data to prevent files from growing too large."""
        try:
            # Clean up trades
            trades_df = self.data_manager.load_trades()
            if len(trades_df) > self.max_rows:
                # Keep only the most recent trades
                trades_df = trades_df.tail(self.max_rows)
                self.data_manager.save_trades(trades_df)
                logger.info(f"Cleaned up trades, kept {len(trades_df)} most recent records")
            
            # Clean up prices
            prices_df = self.data_manager.load_prices()
            if len(prices_df) > self.max_rows:
                # Keep only the most recent prices
                prices_df = prices_df.tail(self.max_rows)
                self.data_manager.save_prices(prices_df)
                logger.info(f"Cleaned up prices, kept {len(prices_df)} most recent records")
                
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def _price_update_loop(self):
        """Main loop for price updates."""
        logger.info("Starting price update loop")
        
        while self.running:
            try:
                if self.use_yahoo:
                    # Fetch from Yahoo Finance
                    new_prices = self.yahoo_manager.fetch_current_prices()
                    if new_prices:
                        self.data_manager.append_prices(new_prices)
                        logger.info(f"Updated {len(new_prices)} prices from Yahoo Finance")
                    else:
                        logger.warning("No prices received from Yahoo Finance")
                else:
                    # Generate simulated prices
                    new_prices = self.price_generator.generate_next_prices()
                    self.data_manager.append_prices(new_prices)
                    logger.info(f"Generated {len(new_prices)} simulated prices")
                
                # Cleanup old data periodically
                if datetime.now().minute % 10 == 0:  # Every 10 minutes
                    self._cleanup_old_data()
                
            except Exception as e:
                logger.error(f"Error in price update loop: {e}")
            
            time.sleep(self.price_poll_sec)
        
        logger.info("Price update loop stopped")
    
    def _trade_generation_loop(self):
        """Main loop for trade generation."""
        logger.info("Starting trade generation loop")
        
        while self.running:
            try:
                # Get current prices for trade generation
                prices_df = self.data_manager.load_prices()
                if not prices_df.empty:
                    # Get latest prices for each instrument
                    latest_prices = prices_df.groupby('instrument_id')['mark_price'].last().to_dict()
                    
                    # Generate a trade
                    trade = self.trade_generator.generate_trade(latest_prices)
                    self.data_manager.append_trade(trade)
                    
                    logger.info(f"Generated trade {trade['trade_id']}: {trade['side']} "
                              f"{trade['quantity']} {trade['instrument_id']} @ {trade['trade_price']}")
                else:
                    logger.warning("No price data available for trade generation")
                
            except Exception as e:
                logger.error(f"Error in trade generation loop: {e}")
            
            time.sleep(self.trade_emit_sec)
        
        logger.info("Trade generation loop stopped")
    
    def _backfill_yahoo_data(self):
        """Backfill historical data from Yahoo Finance."""
        if not self.use_yahoo:
            return
        
        logger.info("Starting Yahoo Finance data backfill...")
        
        try:
            historical_data = self.yahoo_manager.fetch_historical_data()
            if not historical_data.empty:
                self.data_manager.append_prices(historical_data.to_dict('records'))
                logger.info(f"Backfilled {len(historical_data)} historical price records")
            else:
                logger.warning("No historical data received from Yahoo Finance")
                
        except Exception as e:
            logger.error(f"Error during Yahoo Finance backfill: {e}")
            logger.info("Falling back to simulation mode")
            self.use_yahoo = False
            self.price_generator = PriceGenerator(self.instruments_df)
    
    def start(self):
        """Start the feeder system."""
        logger.info("Starting Risk Dashboard Feeder")
        logger.info(f"Mode: {'Yahoo Finance' if self.use_yahoo else 'Simulation'}")
        logger.info(f"Price poll interval: {self.price_poll_sec}s")
        logger.info(f"Trade emit interval: {self.trade_emit_sec}s")
        
        self.running = True
        
        # Backfill Yahoo data if needed
        if self.use_yahoo:
            self._backfill_yahoo_data()
        
        # Start price update thread
        self.price_thread = threading.Thread(target=self._price_update_loop, daemon=True)
        self.price_thread.start()
        
        # Start trade generation thread
        self.trade_thread = threading.Thread(target=self._trade_generation_loop, daemon=True)
        self.trade_thread.start()
        
        logger.info("Feeder system started successfully")
        
        # Main loop - just wait for shutdown
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the feeder system."""
        logger.info("Stopping feeder system...")
        self.running = False
        
        # Wait for threads to finish
        if self.price_thread and self.price_thread.is_alive():
            self.price_thread.join(timeout=5)
        
        if self.trade_thread and self.trade_thread.is_alive():
            self.trade_thread.join(timeout=5)
        
        logger.info("Feeder system stopped")
    
    def calculate_and_log_kpis(self):
        """Calculate and log current KPIs."""
        try:
            trades_df = self.data_manager.load_trades()
            prices_df = self.data_manager.load_prices()
            
            if trades_df.empty or prices_df.empty:
                logger.warning("Insufficient data for KPI calculation")
                return
            
            kpis_df = calculate_kpis(trades_df, prices_df, self.instruments_df, self.limits_df)
            
            if not kpis_df.empty:
                logger.info("=== CURRENT KPIs ===")
                
                # Log exposure by desk
                if 'scope' in kpis_df.columns:
                    desk_exposure = kpis_df[kpis_df['scope'] == 'DESK']
                    if not desk_exposure.empty:
                        logger.info("Exposure by Desk:")
                        for _, row in desk_exposure.iterrows():
                            logger.info(f"  {row['scope_id']}: ${row.get('exposure', 0):,.2f}")
                
                # Log limit breaches
                if 'is_breach' in kpis_df.columns:
                    breaches = kpis_df[kpis_df['is_breach'] == True]
                    if not breaches.empty:
                        logger.warning(f"LIMIT BREACHES DETECTED: {len(breaches)}")
                        for _, breach in breaches.iterrows():
                            logger.warning(f"  {breach['scope']} {breach['scope_id']}: "
                                         f"{breach['metric']} = {breach['metric_value']:,.2f} "
                                         f"(limit: {breach['limit_value']:,.2f})")
                    else:
                        logger.info("No limit breaches detected")
                
                logger.info("==================")
            
        except Exception as e:
            logger.error(f"Error calculating KPIs: {e}")

def main():
    """Main entry point."""
    print("Risk Dashboard Data Feeder")
    print("=" * 50)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("Warning: .env file not found. Using default configuration.")
        print("Create a .env file to customize settings.")
    
    feeder = RiskDashboardFeeder()
    
    try:
        feeder.start()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
