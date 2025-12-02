# FastAPI Trading System

A simple trading system I built using FastAPI and PostgreSQL. It implements a Moving Average Crossover strategy to analyze stock data.

## What's Inside

- REST API built with FastAPI
- PostgreSQL database for storing OHLCV data
- Moving Average Crossover strategy with performance metrics
- Docker setup for easy deployment
- Unit tests (33 test cases)
- Input validation with Pydantic

## Getting Started

### Docker Setup (easiest way)

```bash
# start everything
docker-compose up --build -d

# load your data
docker-compose exec api python load_data.py

# check it out
# Interactive Docs: http://localhost:8000/docs
# API: http://localhost:8000
```

### Running Locally

**Backend:**
```bash
# install stuff
pip install -r requirements.txt

# Update .env with your PostgreSQL credentials
# DATABASE_URL=postgresql://user:password@localhost:5432/trading_db

# Load data
python load_data.py

# Run application
uvicorn main:app --reload
```

**Frontend Dashboard:**
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Access dashboard at http://localhost:3000
```


## API Endpoints

### GET /data
Fetch all OHLCV records with pagination.

**Query Parameters:**
- `skip` (int): Records to skip (default: 0)
- `limit` (int): Max records to return (default: 1000)

**Example:**
```bash
curl http://localhost:8000/data?limit=10
```

### POST /data
Add a new OHLCV record.

**Request Body:**
```json
{
  "datetime": "2024-01-01T09:15:00",
  "open": 500.50,
  "high": 510.75,
  "low": 495.25,
  "close": 505.00,
  "volume": 1000000
}
```

**Validation Rules:**
- All prices must be positive
- `high` ≥ `low`, `open`, `close`
- `low` ≤ `open`, `close`
- `volume` ≥ 0

**Example:**
```bash
curl -X POST http://localhost:8000/data \
  -H "Content-Type: application/json" \
  -d '{"datetime":"2024-01-01T09:15:00","open":500,"high":510,"low":495,"close":505,"volume":1000000}'
```

### GET /strategy/performance
Calculate Moving Average Crossover strategy performance.

**Query Parameters:**
- `short_period` (int): Short MA period (default: 20)
- `long_period` (int): Long MA period (default: 50)

**Response:**
```json
{
  "strategy_name": "Moving Average Crossover",
  "short_ma_period": 20,
  "long_ma_period": 50,
  "total_signals": 15,
  "buy_signals": 8,
  "sell_signals": 7,
  "total_return_percent": 12.5,
  "total_trades": 7,
  "profitable_trades": 5,
  "win_rate_percent": 71.43,
  "max_drawdown_percent": -5.2
}
```

**Example:**
```bash
curl http://localhost:8000/strategy/performance?short_period=20&long_period=50
```

## Trading Strategy

**Moving Average Crossover:**
- **Buy Signal**: Short-term MA crosses above long-term MA
- **Sell Signal**: Short-term MA crosses below long-term MA

**Performance Metrics:**
- Total signals and trades
- Win rate percentage
- Total return percentage
- Maximum drawdown

## Testing

```bash
# Install test dependencies
pip install pytest pytest-cov httpx

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=. --cov-report=term-missing
```

**Test Suite:**
- `test_validation.py` - Input validation (12 tests)
- `test_strategy.py` - Moving Average calculations (10 tests)
- `test_api.py` - API endpoints (11 tests)

## Database Schema

**ohlcv_data Table:**

| Column   | Type          | Description         |
|----------|---------------|---------------------|
| id       | Integer       | Primary key         |
| datetime | DateTime      | Timestamp (indexed) |
| open     | Numeric(10,2) | Opening price       |
| high     | Numeric(10,2) | Highest price       |
| low      | Numeric(10,2) | Lowest price        |
| close    | Numeric(10,2) | Closing price       |
| volume   | BigInteger    | Trading volume      |

## Project Structure

```
FastAPI Trading System/
├── main.py                 # FastAPI application
├── models.py              # SQLAlchemy ORM models
├── schemas.py             # Pydantic validation schemas
├── database.py            # Database connection
├── config.py              # Configuration management
├── strategy.py            # Moving Average strategy
├── load_data.py           # Excel data loader
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── .env                  # Environment variables
├── .gitignore            # Git ignore rules
├── frontend/             # Vue.js dashboard
│   ├── src/
│   │   ├── App.vue       # Main Vue component
│   │   ├── main.js       # Entry point
│   │   └── style.css     # Styles
│   ├── public/
│   │   └── tradicon.ico  # Favicon
│   ├── index.html        # HTML template
│   ├── package.json      # Node dependencies
│   └── vite.config.js    # Vite configuration
└── tests/                # Test suite
    ├── test_validation.py
    ├── test_strategy.py
    └── test_api.py
```

## Environment Variables

```bash
DATABASE_URL=postgresql://trading_user:trading_pass@postgres:5432/trading_db
APP_NAME=FastAPI Trading System
DEBUG=True
```

## Technology Stack

- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - SQL toolkit and ORM
- **PostgreSQL** - Relational database
- **Pydantic** - Data validation
- **Docker** - Containerization
- **pytest** - Testing framework
- **NumPy** - Numerical computations

## Stop Services

```bash
docker-compose down
```

## License

MIT
