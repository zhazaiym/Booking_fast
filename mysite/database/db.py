from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import create_engine
from sqlalchemy.ext.declarative import declarative_base


from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import create_engine
from sqlalchemy.ext.declarative import declarative_base

DB_URL  = "postgresql+psycopg2://postgres:admin@localhost:5432/Booking19"

engine = create_engine(DB_URL)


SessionLocal = sessionmaker(bind=engine)


Base = declarative_base()