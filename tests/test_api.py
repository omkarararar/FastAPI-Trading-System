# tests for API endpoints
import pytest
from fastapi.testclient import TestClient
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from database import get_db
from models import Base, OHLCVData

# use sqlite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    # create fresh database for each test
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


class TestRootEndpoint:
    
    def test_root_endpoint(self):
        # root should return API info
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data


class TestDataEndpoints:
    
    def test_get_empty_data(self):
        # empty database should return empty list
        response = client.get("/data")
        
        assert response.status_code == 200
        assert response.json() == []
    
    def test_post_valid_data(self):
        # posting valid data should work
        valid_data = {
            "datetime": "2024-01-01T09:15:00",
            "open": 500.50,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        response = client.post("/data", json=valid_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["open"] == 500.50
        assert data["close"] == 505.00
        assert "id" in data
    
    def test_post_invalid_data_negative_price(self):
        # negative prices should be rejected
        invalid_data = {
            "datetime": "2024-01-01T09:15:00",
            "open": -500.50,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        response = client.post("/data", json=invalid_data)
        assert response.status_code == 422
    
    def test_get_data_after_post(self):
        # should be able to retrieve posted data
        data1 = {
            "datetime": "2024-01-01T09:15:00",
            "open": 500.50,
            "high": 510.75,
            "low": 495.25,
            "close": 505.00,
            "volume": 1000000
        }
        
        data2 = {
            "datetime": "2024-01-02T09:15:00",
            "open": 505.00,
            "high": 515.00,
            "low": 500.00,
            "close": 510.00,
            "volume": 1200000
        }
        
        client.post("/data", json=data1)
        client.post("/data", json=data2)
        
        response = client.get("/data")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


class TestStrategyEndpoint:
    
    def test_strategy_insufficient_data(self):
        # not enough data should return error
        for i in range(10):
            data = {
                "datetime": f"2024-01-{i+1:02d}T09:15:00",
                "open": 500.0,
                "high": 510.0,
                "low": 495.0,
                "close": 505.0,
                "volume": 1000000
            }
            client.post("/data", json=data)
        
        response = client.get("/strategy/performance")
        
        assert response.status_code == 400
        assert "Insufficient data" in response.json()["detail"]
    
    def test_strategy_with_sufficient_data(self):
        # with enough data, should return performance metrics
        for i in range(60):
            data = {
                "datetime": f"2024-01-{i+1:02d}T09:15:00",
                "open": 500.0 + i * 0.5,
                "high": 510.0 + i * 0.5,
                "low": 495.0 + i * 0.5,
                "close": 505.0 + i * 0.5,
                "volume": 1000000
            }
            client.post("/data", json=data)
        
        response = client.get("/strategy/performance")
        
        assert response.status_code == 200
        data = response.json()
        
        # check all the expected fields are there
        assert "strategy_name" in data
        assert "total_signals" in data
        assert "win_rate_percent" in data
        assert data["short_ma_period"] == 20
        assert data["long_ma_period"] == 50
