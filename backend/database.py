import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from dotenv import load_dotenv

load_dotenv()

# Database URL configurations. Default to SQLite if Postgres url is missing.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./creatorverse.db")
if DATABASE_URL.startswith("file:"):
    DATABASE_URL = DATABASE_URL.replace("file:", "sqlite:///", 1)
elif DATABASE_URL.startswith("postgres://"):
    # Fix for Heroku/Render postgreSQL URI compatibility in SQLAlchemy
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# SQLite adjustments
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")

class CreatorProfile(Base):
    __tablename__ = "creator_profiles"
    
    id = Column(String, primary_key=True, index=True)
    userId = Column(String, ForeignKey("users.id"), unique=True)
    
    name = Column(String, nullable=True)
    niche = Column(String, nullable=True)
    contentStyle = Column(String, nullable=True)
    expertise = Column(String, nullable=True)
    personality = Column(String, nullable=True)
    audienceType = Column(String, nullable=True)
    
    # Real Metrics
    followers = Column(Integer, default=0)
    monthlyRevenue = Column(Float, default=0.0)
    engagementRate = Column(Float, default=0.0)
    growthScore = Column(Integer, default=85)
    creatorScore = Column(Integer, default=85)
    
    # Dynamic Scores
    consistencyScore = Column(Integer, default=80)
    engagementScore = Column(Integer, default=80)
    audienceQualityScore = Column(Integer, default=80)
    monetizationPotentialScore = Column(Integer, default=80)
    
    # Dynamic Insights
    insightTitle = Column(String, nullable=True)
    insightRecommendation = Column(Text, nullable=True)
    insightList = Column(Text, default="[]")
    
    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="profile")
    posts = relationship("CreatorPost", back_populates="profile", cascade="all, delete-orphan")
    personas = relationship("AudiencePersona", back_populates="profile", cascade="all, delete-orphan")
    opportunities = relationship("Opportunity", back_populates="profile", cascade="all, delete-orphan")
    simulations = relationship("Simulation", back_populates="profile", cascade="all, delete-orphan")
    brandOracle = relationship("BrandOracle", back_populates="profile", uselist=False, cascade="all, delete-orphan")
    analytics = relationship("Analytics", back_populates="profile", uselist=False, cascade="all, delete-orphan")
    settings = relationship("Settings", back_populates="profile", uselist=False, cascade="all, delete-orphan")
    repoIntelligence = relationship("RepositoryIntelligence", back_populates="profile", uselist=False, cascade="all, delete-orphan")
    capabilities = relationship("SoftwareCapability", back_populates="profile", cascade="all, delete-orphan")

class CreatorPost(Base):
    __tablename__ = "creator_posts"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    content = Column(Text, nullable=False)
    type = Column(String, default="post") # 'post', 'video_transcript', 'description'
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="posts")

class AudiencePersona(Base):
    __tablename__ = "audience_personas"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    name = Column(String, nullable=False)
    value = Column(Integer, default=0) # Percentage representation
    goals = Column(Text, default="[]") # JSON list of strings
    painPoints = Column(Text, default="[]") # JSON list of strings
    recommendedTypes = Column(Text, default="[]") # JSON list of strings
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="personas")

class Opportunity(Base):
    __tablename__ = "opportunities"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    demandScore = Column(Integer, default=0)
    type = Column(String, default="course") # 'course', 'newsletter', 'community', 'product', 'sponsorship'
    revenuePotential = Column(String, default="Low")
    competitionLevel = Column(String, default="Low")
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="opportunities")

class Simulation(Base):
    __tablename__ = "simulations"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    action = Column(String, nullable=False)
    
    bestRevenue = Column(String, nullable=False)
    bestGrowth = Column(String, nullable=False)
    bestProbability = Column(Integer, default=0)
    
    expectedRevenue = Column(String, nullable=False)
    expectedGrowth = Column(String, nullable=False)
    expectedProbability = Column(Integer, default=0)
    
    worstRevenue = Column(String, nullable=False)
    worstGrowth = Column(String, nullable=False)
    worstProbability = Column(Integer, default=0)
    
    audienceReaction = Column(Text, default="")
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="simulations")

class BrandOracle(Base):
    __tablename__ = "brand_oracles"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    
    brandHealthScore = Column(Integer, default=0)
    positioning = Column(Text, default="")
    nicheAuthority = Column(Integer, default=0)
    trustScore = Column(Integer, default=0)
    brandPersonality = Column(String, default="Educational")
    expansionOpportunities = Column(Text, default="[]") # JSON list of opportunities
    competitorComparison = Column(Text, default="[]") # JSON competitor rows
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="brandOracle")

class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    
    followersHistory = Column(Text, default="[]") # JSON timeline data
    engagementHistory = Column(Text, default="[]") # JSON timeline data
    contentHistory = Column(Text, default="[]") # JSON list of top/worst content
    advancedHistory = Column(Text, default="{}") # JSON advanced metrics (posting time, quality)
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="analytics")

class Settings(Base):
    __tablename__ = "settings"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    
    aiModel = Column(String, default="gemini")
    insightFrequency = Column(String, default="Weekly")
    predictionDepth = Column(String, default="Deep")
    integrations = Column(Text, default="{}") # JSON map of integration toggles
    notifications = Column(Text, default="{}") # JSON map of notification switches
    dataPrivacy = Column(Text, default="{}") # JSON privacy settings
    theme = Column(String, default="dark")
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="settings")

class VectorEmbedding(Base):
    __tablename__ = "vector_embeddings"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, nullable=False)
    text = Column(Text, nullable=False)
    embedding = Column(Text, nullable=False) # Comma-separated float values
    sourceUrl = Column(String, nullable=True)
    createdAt = Column(DateTime, default=datetime.utcnow)

class RepositoryIntelligence(Base):
    __tablename__ = "repository_intelligence"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"), unique=True)
    repoUrl = Column(String, nullable=True)
    repoName = Column(String, nullable=True)
    languages = Column(Text, default="{}") # JSON map of languages & LOC
    frameworks = Column(Text, default="[]") # JSON list
    folderStructure = Column(Text, default="[]") # JSON list/tree
    dependencies = Column(Text, default="{}") # JSON map
    apis = Column(Text, default="[]") # JSON list of endpoint paths/details
    databases = Column(Text, default="[]") # JSON list of detected DBs
    orm = Column(String, nullable=True)
    services = Column(Text, default="[]") # JSON list of services
    middleware = Column(Text, default="[]") # JSON list of middleware
    configuration = Column(Text, default="[]") # JSON list
    docker = Column(Text, default="{}") # JSON details
    cicd = Column(Text, default="[]") # JSON details
    tests = Column(Text, default="[]") # JSON details
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="repoIntelligence")

class SoftwareCapability(Base):
    __tablename__ = "software_capabilities"
    
    id = Column(String, primary_key=True, index=True)
    creatorProfileId = Column(String, ForeignKey("creator_profiles.id"))
    name = Column(String, nullable=False)
    confidence = Column(Integer, default=100)
    evidenceCount = Column(Integer, default=0)
    productScore = Column(Integer, default=0)
    details = Column(Text, default="")
    evidence = Column(Text, default="[]") # JSON details
    assumptions = Column(Text, default="[]") # JSON details
    productDna = Column(Text, default="{}") # JSON Product DNA metrics
    decisions = Column(Text, default="{}") # JSON decisions (What/Can/Should/Why/Form/Risks/NextSteps)
    roadmap = Column(Text, default="[]") # JSON list of steps/milestones
    createdAt = Column(DateTime, default=datetime.utcnow)
    
    profile = relationship("CreatorProfile", back_populates="capabilities")

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
