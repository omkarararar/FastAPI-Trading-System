from typing import List, Dict, Tuple
import numpy as np


class MovingAverageCrossover:
    """Simple moving average crossover strategy"""
    
    def __init__(self, short_period: int = 20, long_period: int = 50):
        self.short_period = short_period
        self.long_period = long_period
    
    def calculate_ma(self, prices: List[float], period: int) -> np.ndarray:
        """Calculate simple moving average using numpy"""
        prices_array = np.array(prices)
        ma = np.convolve(prices_array, np.ones(period)/period, mode='valid')
        # pad with NaN for initial period where we don't have enough data
        padding = np.full(period - 1, np.nan)
        return np.concatenate([padding, ma])
    
    def generate_signals(self, data: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        # need enough data for long MA
        if len(data) < self.long_period:
            return [], []
        
        closes = [float(d['close']) for d in data]
        short_ma = self.calculate_ma(closes, self.short_period)
        long_ma = self.calculate_ma(closes, self.long_period)
        
        buy_signals = []
        sell_signals = []
        
        # detect crossovers
        for i in range(self.long_period, len(data)):
            # skip if we have NaN values
            if np.isnan(short_ma[i]) or np.isnan(long_ma[i]):
                continue
            if np.isnan(short_ma[i-1]) or np.isnan(long_ma[i-1]):
                continue
            
            # buy when short MA crosses above long MA
            if short_ma[i-1] <= long_ma[i-1] and short_ma[i] > long_ma[i]:
                buy_signals.append({
                    'datetime': data[i]['datetime'],
                    'price': closes[i],
                    'short_ma': float(short_ma[i]),
                    'long_ma': float(long_ma[i])
                })
            
            elif short_ma[i-1] >= long_ma[i-1] and short_ma[i] < long_ma[i]:
                sell_signals.append({
                    'datetime': data[i]['datetime'],
                    'price': closes[i],
                    'short_ma': float(short_ma[i]),
                    'long_ma': float(long_ma[i])
                })
        
        return buy_signals, sell_signals
    
    def calculate_performance(self, data: List[Dict]) -> Dict:
        buy_signals, sell_signals = self.generate_signals(data)
        
        trades = []
        position = None
        
        all_signals = []
        for signal in buy_signals:
            all_signals.append(('buy', signal))
        for signal in sell_signals:
            all_signals.append(('sell', signal))
        
        all_signals.sort(key=lambda x: x[1]['datetime'])
        
        for signal_type, signal in all_signals:
            if signal_type == 'buy' and position is None:
                position = signal['price']
            elif signal_type == 'sell' and position is not None:
                profit_percent = ((signal['price'] - position) / position) * 100
                trades.append({
                    'entry': position,
                    'exit': signal['price'],
                    'profit_percent': profit_percent
                })
                position = None
        
        total_trades = len(trades)
        profitable_trades = len([t for t in trades if t['profit_percent'] > 0])
        win_rate = (profitable_trades / total_trades * 100) if total_trades > 0 else 0.0
        total_return = sum(t['profit_percent'] for t in trades) if trades else 0.0
        
        max_drawdown = None
        if trades:
            cumulative_returns = []
            cumulative = 0
            for trade in trades:
                cumulative += trade['profit_percent']
                cumulative_returns.append(cumulative)
            
            peak = cumulative_returns[0]
            max_dd = 0
            for ret in cumulative_returns:
                if ret > peak:
                    peak = ret
                dd = peak - ret
                if dd > max_dd:
                    max_dd = dd
            max_drawdown = -max_dd if max_dd > 0 else 0.0
        
        return {
            'strategy_name': 'Moving Average Crossover',
            'short_ma_period': self.short_period,
            'long_ma_period': self.long_period,
            'total_signals': len(buy_signals) + len(sell_signals),
            'buy_signals': len(buy_signals),
            'sell_signals': len(sell_signals),
            'total_return_percent': round(total_return, 2),
            'total_trades': total_trades,
            'profitable_trades': profitable_trades,
            'win_rate_percent': round(win_rate, 2),
            'max_drawdown_percent': round(max_drawdown, 2) if max_drawdown is not None else None
        }
