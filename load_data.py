import openpyxl
from datetime import datetime
from database import SessionLocal, create_tables
from models import OHLCVData
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def parse_datetime(value):
    """Try to parse datetime from different formats"""
    if isinstance(value, datetime):
        return value
    elif isinstance(value, str):
        # try common date formats
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%Y/%m/%d'
        ]
        for fmt in formats:
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        raise ValueError(f"Unable to parse datetime: {value}")
    else:
        raise ValueError(f"Invalid datetime type: {type(value)}")


def load_excel_data(filename: str = "HINDALCO_1D.xlsx"):
    logger.info(f"Loading data from {filename}...")
    
    # make sure tables exist
    create_tables()
    
    # load the excel file
    try:
        wb = openpyxl.load_workbook(filename)
        sheet = wb.active
        logger.info(f"Loaded Excel file with {sheet.max_row} rows")
    except Exception as e:
        logger.error(f"Error loading Excel file: {str(e)}")
        return
    
    db = SessionLocal()
    
    try:
        # clear old data first
        logger.info("Clearing existing data...")
        db.query(OHLCVData).delete()
        db.commit()
        
        # figure out which columns are which
        header_row = list(sheet.iter_rows(min_row=1, max_row=1, values_only=True))[0]
        header_map = {col.lower() if col else '': idx for idx, col in enumerate(header_row)}
        
        logger.info(f"Header columns: {header_row}")
        
        datetime_idx = header_map.get('datetime') or header_map.get('date') or header_map.get('time') or 0
        open_idx = header_map.get('open') or 1
        high_idx = header_map.get('high') or 2
        low_idx = header_map.get('low') or 3
        close_idx = header_map.get('close') or 4
        volume_idx = header_map.get('volume') or 5
        
        records_added = 0
        records_skipped = 0
        
        for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            try:
                if not row or all(cell is None for cell in row):
                    continue
                
                dt_value = row[datetime_idx]
                if dt_value is None:
                    logger.warning(f"Row {row_idx}: Missing datetime, skipping")
                    records_skipped += 1
                    continue
                
                dt = parse_datetime(dt_value)
                
                open_val = float(row[open_idx]) if row[open_idx] is not None else None
                high_val = float(row[high_idx]) if row[high_idx] is not None else None
                low_val = float(row[low_idx]) if row[low_idx] is not None else None
                close_val = float(row[close_idx]) if row[close_idx] is not None else None
                volume_val = int(row[volume_idx]) if row[volume_idx] is not None else 0
                
                if any(v is None for v in [open_val, high_val, low_val, close_val]):
                    logger.warning(f"Row {row_idx}: Missing price data, skipping")
                    records_skipped += 1
                    continue
                
                record = OHLCVData(
                    datetime=dt,
                    open=open_val,
                    high=high_val,
                    low=low_val,
                    close=close_val,
                    volume=volume_val
                )
                
                db.add(record)
                records_added += 1
                
                if records_added % 100 == 0:
                    db.commit()
                    logger.info(f"Committed {records_added} records...")
                
            except Exception as e:
                logger.error(f"Error processing row {row_idx}: {str(e)}")
                records_skipped += 1
                continue
        
        db.commit()
        
        logger.info(f"Data loading complete!")
        logger.info(f"Records added: {records_added}")
        logger.info(f"Records skipped: {records_skipped}")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error loading data: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    load_excel_data()
