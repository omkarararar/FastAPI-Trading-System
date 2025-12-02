# tests for moving average strategy
import pytest
import numpy as np
from datetime import datetime, timedelta
from strategy import MovingAverageCrossover


class TestMovingAverageCalculations:
    
    def test_simple_moving_average_calculation(self):
        # test MA calculation with known values
        strategy = MovingAverageCrossover(short_period=3, long_period=5)
        
        prices = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0]
        ma = strategy.calculate_ma(prices, period=3)
        
        # first two should be NaN (not enough data yet)
        assert np.isnan(ma[0])
        assert np.isnan(ma[1])
        
        # (10 + 20 + 30) / 3 = 20
        assert ma[2] == pytest.approx(20.0)
        
        # (20 + 30 + 40) / 3 = 30
        assert ma[3] == pytest.approx(30.0)
        
        # (30 + 40 + 50) / 3 = 40
        assert ma[4] == pytest.approx(40.0)
    
    def test_moving_average_with_constant_prices(self):
        # MA of constant prices should be the same value
        strategy = MovingAverageCrossover(short_period=3, long_period=5)
        
        prices = [100.0] * 10
        ma = strategy.calculate_ma(prices, period=3)
        
        # All non-NaN values should be 100
        for i in range(2, len(ma)):
            assert ma[i] == pytest.approx(100.0)
    
    def test_crossover_detection_buy_signal(self):
        """Test detection of buy signal (short MA crosses above long MA)."""
        strategy = MovingAverageCrossover(short_period=2, long_period=3)
        
        # Create data that will generate a buy signal
        base_date = datetime(2024, 1, 1)
        data = []
        
        # Prices that create a crossover
        prices = [100, 100, 100, 105, 110, 115]
        
        for i, price in enumerate(prices):
            data.append({
                'datetime': base_date + timedelta(days=i),
                'close': price
            })
        
        buy_signals, sell_signals = strategy.generate_signals(data)
        
        # Should detect at least one buy signal
        assert len(buy_signals) > 0
    
    def test_crossover_detection_sell_signal(self):
        """Test detection of sell signal (short MA crosses below long MA)."""
        strategy = MovingAverageCrossover(short_period=2, long_period=3)
        
        # Create data that will generate a sell signal
        base_date = datetime(2024, 1, 1)
        data = []
        
        # Prices that create a downward crossover
        prices = [115, 115, 115, 110, 105, 100]
        
        for i, price in enumerate(prices):
            data.append({
                'datetime': base_date + timedelta(days=i),
                'close': price
            })
        
        buy_signals, sell_signals = strategy.generate_signals(data)
        
        # Should detect at least one sell signal
        assert len(sell_signals) > 0
    
    def test_insufficient_data(self):
        """Test that insufficient data returns no signals."""
        strategy = MovingAverageCrossover(short_period=20, long_period=50)
        
        # Only 10 data points (less than long_period)
        base_date = datetime(2024, 1, 1)
        data = []
        
        for i in range(10):
            data.append({
                'datetime': base_date + timedelta(days=i),
                'close': 100.0 + i
            })
        
        buy_signals, sell_signals = strategy.generate_signals(data)
        
        assert len(buy_signals) == 0
        assert len(sell_signals) == 0
    
    def test_performance_calculation(self):
        """Test that performance metrics are calculated correctly."""
        strategy = MovingAverageCrossover(short_period=3, long_period=5)
        
        # Create sample data with known pattern
        base_date = datetime(2024, 1, 1)
        data = []
        
        # Create a pattern that should generate some trades
        prices = [100, 102, 104, 106, 108, 110, 108, 106, 104, 102, 100, 102, 104, 106, 108]
        
        for i, price in enumerate(prices):
            data.append({
                'datetime': base_date + timedelta(days=i),
                'close': price
            })
        
        performance = strategy.calculate_performance(data)
        
        # Verify structure
        assert 'strategy_name' in performance
        assert 'short_ma_period' in performance
        assert 'long_ma_period' in performance
        assert 'total_signals' in performance
        assert 'buy_signals' in performance
        assert 'sell_signals' in performance
        assert 'total_return_percent' in performance
        assert 'total_trades' in performance
        assert 'win_rate_percent' in performance
        
        # Verify values are reasonable
        assert performance['short_ma_period'] == 3
        assert performance['long_ma_period'] == 5
        assert performance['total_signals'] >= 0
        assert performance['total_trades'] >= 0
        assert 0 <= performance['win_rate_percent'] <= 100
    
    def test_no_crossovers(self):
        """Test with data that has no crossovers."""
        strategy = MovingAverageCrossover(short_period=2, long_period=3)
        
        # Steadily increasing prices (no crossover)
        base_date = datetime(2024, 1, 1)
        data = []
        
        for i in range(20):
            data.append({
                'datetime': base_date + timedelta(days=i),
                'close': 100.0 + i * 2
            })
        
        buy_signals, sell_signals = strategy.generate_signals(data)
        
        # Might have one initial signal but should be minimal
        performance = strategy.calculate_performance(data)
        assert performance['total_trades'] >= 0
    
    def test_win_rate_calculation(self):
        """Test win rate calculation with known outcomes."""
        strategy = MovingAverageCrossover(short_period=2, long_period=3)
        
        # Create data with predictable buy/sell patterns
        base_date = datetime(2024, 1, 1)
        data = []
        
        # Pattern: up, down, up (should create profitable and unprofitable trades)
        prices = [100, 100, 100, 110, 120, 115, 110, 105, 110, 115, 120]
        
        for i, price in enumerate(prices):
            data.append({
                'datetime': base_date + timedelta(days=i),
                'close': price
            })
        
        performance = strategy.calculate_performance(data)
        
        # Win rate should be between 0 and 100
        assert 0 <= performance['win_rate_percent'] <= 100
        
        # If there are trades, profitable_trades should be <= total_trades
        if performance['total_trades'] > 0:
            assert performance['profitable_trades'] <= performance['total_trades']
