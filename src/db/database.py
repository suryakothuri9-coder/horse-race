from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime

Base = declarative_base()

class Race(Base):
    __tablename__ = 'races'
    
    id = Column(String, primary_key=True)  # custom ID: YYYYMMDD_TRACK_RACENUM
    sport = Column(String)  # 'horse' or 'greyhound'
    course = Column(String)
    off_time = Column(DateTime)
    race_name = Column(String)
    distance = Column(String)
    grade = Column(String) # For dogs (A1, A2) or horses (Group 1, Class 4)
    going = Column(String) # Track condition (Good, Soft, Fast)
    
    runners = relationship("Runner", back_populates="race")

class Runner(Base):
    __tablename__ = 'runners'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    race_id = Column(String, ForeignKey('races.id'))
    
    name = Column(String)
    number = Column(Integer) # Cloth number or Trap number
    trainer = Column(String)
    jockey = Column(String, nullable=True) # Horses only
    weight_lbs = Column(Integer, nullable=True) # Horses only
    trap = Column(Integer, nullable=True) # Dogs only
    
    # Form Stats (The "Insight" Data)
    form_string = Column(String) # "1-2-1-0"
    last_run_days = Column(Integer) # Days since last race
    speed_rating = Column(Float, nullable=True)
    official_rating = Column(Integer, nullable=True) # OR
    top_speed = Column(Integer, nullable=True) # TS
    age = Column(Integer, nullable=True)
    sex = Column(String, nullable=True) # G, M, F, C, H
    forecast_price = Column(Float, nullable=True) # e.g. 5.5 for 11/2
    
    # Prediction (Our AI output)
    predicted_rank = Column(Integer, nullable=True)
    win_probability = Column(Float, nullable=True)
    insight_text = Column(String, nullable=True) # "Best speed on soft ground"

    race = relationship("Race", back_populates="runners")

# Setup generic DB connection (SQLite for now)
engine = create_engine('sqlite:///race_data.db')
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
