from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from datetime import datetime

# Create database directory if it doesn't exist
os.makedirs("data", exist_ok=True)

SQLALCHEMY_DATABASE_URL = "sqlite:///./data/bot.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True)
    order_id = Column(String, unique=True, index=True)
    side = Column(String)
    type = Column(String)
    quantity = Column(Float)
    price = Column(Float, nullable=True)
    status = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

class BotSettings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    value = Column(String)

class StopLimitOrder(Base):
    __tablename__ = "stop_limit_orders"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String)
    side = Column(String)
    quantity = Column(Float)
    stop_price = Column(Float)
    limit_price = Column(Float)
    status = Column(String)  # PENDING, TRIGGERED, FILLED, CANCELLED
    binance_order_id = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class OCOOrder(Base):
    __tablename__ = "oco_orders"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String)
    side = Column(String)
    quantity = Column(Float)
    take_profit_price = Column(Float)
    stop_loss_price = Column(Float)
    status = Column(String)  # ACTIVE, PARTIALLY_FILLED, FILLED, CANCELLED
    binance_order_list_id = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class TWAPExecution(Base):
    __tablename__ = "twap_executions"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String)
    side = Column(String)
    total_quantity = Column(Float)
    executed_quantity = Column(Float, default=0)
    num_orders = Column(Integer)
    duration_minutes = Column(Integer)
    status = Column(String)  # RUNNING, COMPLETED, STOPPED, FAILED
    start_time = Column(DateTime)
    end_time = Column(DateTime, nullable=True)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
