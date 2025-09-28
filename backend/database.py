"""
Database configuration and connection management for PostgreSQL
"""
import os
from databases import Database
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database URL from environment
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/investment_advisor"
)

# Create database instance for async operations
database = Database(DATABASE_URL)

# Create SQLAlchemy engine for sync operations (if needed)
engine = create_engine(DATABASE_URL)

# Create SessionLocal class for sync operations (if needed)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create MetaData instance
metadata = MetaData()

# Create Base class for models
Base = declarative_base()

async def connect_db():
    """Connect to the database"""
    await database.connect()

async def disconnect_db():
    """Disconnect from the database"""
    await database.disconnect()