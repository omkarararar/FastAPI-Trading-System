from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from database import get_db, create_tables
from models import OHLCVData
from schemas import OHLCVCreate, OHLCVResponse, StrategyPerformance
from strategy import MovingAverageCrossover
from config import get_settings
import logging

# setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

# initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="A FastAPI trading system with PostgreSQL and Moving Average strategy",
    version="1.0.0"
)

# enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Vue dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    # create tables when app starts
    logger.info("Creating database tables...")
    create_tables()
    logger.info("Database tables created successfully")


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to FastAPI Trading System",
        "version": "1.0.0",
        "endpoints": {
            "GET /data": "Fetch all OHLCV records",
            "POST /data": "Add new OHLCV record",
            "GET /strategy/performance": "Get Moving Average strategy performance",
            "GET /docs": "Interactive API documentation"
        }
    }


@app.get("/data", response_model=List[OHLCVResponse], tags=["Data"])
async def get_all_data(
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    try:
        data = db.query(OHLCVData).order_by(OHLCVData.datetime.asc()).offset(skip).limit(limit).all()
        logger.info(f"Retrieved {len(data)} records from database")
        return data
    except Exception as e:
        logger.error(f"Error fetching data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching data: {str(e)}"
        )


@app.post("/data", response_model=OHLCVResponse, status_code=status.HTTP_201_CREATED, tags=["Data"])
async def create_data(
    ohlcv: OHLCVCreate,
    db: Session = Depends(get_db)
):
    try:
        db_ohlcv = OHLCVData(
            datetime=ohlcv.datetime,
            open=ohlcv.open,
            high=ohlcv.high,
            low=ohlcv.low,
            close=ohlcv.close,
            volume=ohlcv.volume
        )
        
        db.add(db_ohlcv)
        db.commit()
        db.refresh(db_ohlcv)
        
        logger.info(f"Created new OHLCV record for {ohlcv.datetime}")
        return db_ohlcv
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error creating data: {str(e)}"
        )


@app.get("/strategy/performance", response_model=StrategyPerformance, tags=["Strategy"])
async def get_strategy_performance(
    short_period: int = 20,
    long_period: int = 50,
    db: Session = Depends(get_db)
):
    try:
        data = db.query(OHLCVData).order_by(OHLCVData.datetime.asc()).all()
        
        if len(data) < long_period:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient data. Need at least {long_period} records, got {len(data)}"
            )
        
        data_list = [
            {
                'datetime': record.datetime,
                'close': float(record.close)
            }
            for record in data
        ]
        
        strategy = MovingAverageCrossover(short_period=short_period, long_period=long_period)
        performance = strategy.calculate_performance(data_list)
        
        logger.info(f"Calculated strategy performance: {performance['total_trades']} trades")
        return performance
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating strategy performance: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating strategy performance: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
