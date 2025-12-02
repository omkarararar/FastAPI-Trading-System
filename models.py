from sqlalchemy import Column, Integer, BigInteger, Numeric, DateTime, Index
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class OHLCVData(Base):
    __tablename__ = "ohlcv_data"
    
    # basic fields
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    datetime = Column(DateTime, nullable=False, index=True)  # indexed for faster queries
    open = Column(Numeric(10, 2), nullable=False)
    high = Column(Numeric(10, 2), nullable=False)
    low = Column(Numeric(10, 2), nullable=False)
    close = Column(Numeric(10, 2), nullable=False)
    volume = Column(BigInteger, nullable=False)
    
    # add index for descending datetime queries
    __table_args__ = (
        Index('idx_datetime_desc', datetime.desc()),
    )
