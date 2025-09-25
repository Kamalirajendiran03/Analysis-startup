# database.py - Separate database configuration
import os
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Database Configuration Options
class DatabaseConfig:
    # SQLite (for development)
    SQLITE_URL = "sqlite:///./startup_predictions.db"
    
    # PostgreSQL (for production)
    POSTGRES_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://username:password@localhost:5432/startup_investment_db"
    )
    
    # MySQL (alternative)
    MYSQL_URL = os.getenv(
        "MYSQL_DATABASE_URL", 
        "mysql+pymysql://username:password@localhost:3306/startup_investment_db"
    )

# Choose your database
DATABASE_URL = DatabaseConfig.SQLITE_URL  # Change this for production

# Create engine based on database type
if "postgresql" in DATABASE_URL:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
elif "mysql" in DATABASE_URL:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
else:  # SQLite
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_database():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# models.py - Database Models
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    predictions = relationship("StartupPrediction", back_populates="user")
    portfolio = relationship("UserPortfolio", back_populates="user")

class StartupPrediction(Base):
    __tablename__ = "startup_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String(100), index=True)
    sector = Column(String(50), index=True)
    stage = Column(String(20), index=True)
    revenue = Column(Float)
    predicted_probability = Column(Float)
    risk_level = Column(String(20))
    recommendation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_successful = Column(Boolean, nullable=True)
    
    # Additional fields for better analysis
    team_size = Column(Integer, nullable=True)
    funding_raised = Column(Float, nullable=True)
    years_operating = Column(Float, nullable=True)
    market_size = Column(Float, nullable=True)
    competition_level = Column(String(20), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="predictions")

class UserPortfolio(Base):
    __tablename__ = "user_portfolios"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    startup_name = Column(String(100))
    investment_amount = Column(Float)
    investment_date = Column(DateTime, default=datetime.utcnow)
    current_valuation = Column(Float, nullable=True)
    status = Column(String(20), default="active")  # active, exited, failed
    exit_amount = Column(Float, nullable=True)
    exit_date = Column(DateTime, nullable=True)
    roi = Column(Float, nullable=True)  # Return on Investment
    
    # Relationships
    user = relationship("User", back_populates="portfolio")

class MarketData(Base):
    __tablename__ = "market_data"
    
    id = Column(Integer, primary_key=True, index=True)
    sector = Column(String(50), index=True)
    year = Column(Integer)
    success_rate = Column(Float)
    average_funding = Column(Float)
    total_startups = Column(Integer)
    successful_exits = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

# init_db.py - Database initialization script
from database import engine, Base
from models import User, StartupPrediction, UserPortfolio, MarketData
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """Initialize database with tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully!")
        return True
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        return False

def seed_sample_data():
    """Add some sample data for testing"""
    from sqlalchemy.orm import Session
    from database import SessionLocal
    
    db = SessionLocal()
    try:
        # Add sample market data
        sample_sectors = [
            {"sector": "fintech", "year": 2023, "success_rate": 0.15, "average_funding": 2500000, "total_startups": 450, "successful_exits": 68},
            {"sector": "healthtech", "year": 2023, "success_rate": 0.12, "average_funding": 3200000, "total_startups": 320, "successful_exits": 38},
            {"sector": "e-commerce", "year": 2023, "success_rate": 0.08, "average_funding": 1800000, "total_startups": 680, "successful_exits": 54},
            {"sector": "ai", "year": 2023, "success_rate": 0.18, "average_funding": 4500000, "total_startups": 280, "successful_exits": 50},
        ]
        
        for sector_data in sample_sectors:
            existing = db.query(MarketData).filter(
                MarketData.sector == sector_data["sector"], 
                MarketData.year == sector_data["year"]
            ).first()
            
            if not existing:
                market_data = MarketData(**sector_data)
                db.add(market_data)
        
        db.commit()
        logger.info("Sample data added successfully!")
        
    except Exception as e:
        logger.error(f"Error seeding sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
    seed_sample_data()