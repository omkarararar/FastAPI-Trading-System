# tests for input validation
import pytest
from datetime import datetime
from pydantic import ValidationError
from schemas import OHLCVCreate


class TestOHLCVValidation:
    
    def test_valid_ohlcv_data(self):
        # should accept valid data
        valid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": 500.50,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        ohlcv = OHLCVCreate(**valid_data)
        
        assert ohlcv.open == 500.50
        assert ohlcv.high == 510.75
        assert ohlcv.low == 495.25
        assert ohlcv.close == 505.00
        assert ohlcv.volume == 1000000
    
    def test_negative_price_rejected(self):
        # negative prices should fail
        invalid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": -500.50,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        with pytest.raises(ValidationError) as exc_info:
            OHLCVCreate(**invalid_data)
        
        assert "open" in str(exc_info.value)
    
    def test_zero_price_rejected(self):
        # zero prices aren't allowed either
        invalid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": 0,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        with pytest.raises(ValidationError) as exc_info:
            OHLCVCreate(**invalid_data)
        
        assert "open" in str(exc_info.value)
    
    def test_high_less_than_low_rejected(self):
        # high can't be less than low
        invalid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": 500.50,
            "high": 490.00,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        with pytest.raises(ValidationError) as exc_info:
            OHLCVCreate(**invalid_data)
        
        assert "high must be >= low" in str(exc_info.value)
    
    def test_missing_required_field(self):
        # all fields are required
        invalid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": 500.50,
            "high": 510.75,
            "close": 505.00,
            "volume": 1000000
        }
        
        with pytest.raises(ValidationError) as exc_info:
            OHLCVCreate(**invalid_data)
        
        assert "low" in str(exc_info.value)
    
    def test_invalid_data_type(self):
        # strings aren't valid for prices
        invalid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": "not a number",
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        with pytest.raises(ValidationError) as exc_info:
            OHLCVCreate(**invalid_data)
        
        assert "open" in str(exc_info.value)
    
    def test_negative_volume_rejected(self):
        # volume can't be negative
        invalid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": 500.50,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": -1000000
        }
        
        with pytest.raises(ValidationError) as exc_info:
            OHLCVCreate(**invalid_data)
        
        assert "volume" in str(exc_info.value)
    
    def test_zero_volume_accepted(self):
        # zero volume is okay though
        valid_data = {
            "datetime": datetime(2024, 1, 1, 9, 15, 0),
            "open": 500.50,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 0
        }
        
        ohlcv = OHLCVCreate(**valid_data)
        assert ohlcv.volume == 0
