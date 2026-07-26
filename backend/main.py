import os
import json
import uuid
import shutil
import time
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, Body, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dotenv import load_dotenv

from database import (
    init_db, get_db, SessionLocal, User, CreatorProfile, CreatorPost,
    AudiencePersona, Opportunity, Simulation, BrandOracle, Analytics, Settings,
    RepositoryIntelligence, SoftwareCapability, VectorEmbedding
)
from agents import run_saif_analysis, map_saif_to_creatorverse, call_gemini_json
from utils.scanner import download_and_extract_repo
from vector_store import add_texts, search_vectors
import sys
from google import genai

print("=" * 60)
print("PYTHON:", sys.executable)
print("GENAI:", genai.__file__)
print("=" * 60)

load_dotenv()
print("=" * 50)
print("ENV GEMINI_API_KEY:", os.getenv("GEMINI_API_KEY"))
print("=" * 50)
print("=" * 70)
print("PYTHON EXECUTABLE:")
print(sys.executable)
print()

print("GENAI SDK:")
print(genai.__file__)
print()

print("GEMINI_API_KEY:")
print(repr(os.getenv("GEMINI_API_KEY")))
print()

print("GOOGLE_API_KEY:")
print(repr(os.getenv("GOOGLE_API_KEY")))
print()

print("GOOGLE_APPLICATION_CREDENTIALS:")
print(repr(os.getenv("GOOGLE_APPLICATION_CREDENTIALS")))
print("=" * 70)

# Move JWT secret to .env configuration
JWT_SECRET = os.getenv("JWT_SECRET", "supersecret-jwt-key-change-in-env")

app = FastAPI(title="Project2Product AI - Software Intelligence Platform")

# Restricted CORS configuration
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Rate Limiter (In-Memory IP tracking)
IP_LIMITS = {} # format: {ip: [timestamps]}
RATE_LIMIT_SECONDS = 60
RATE_LIMIT_MAX_REQUESTS = 15

@app.middleware("http")
async def rate_limiting_middleware(request: Request, call_next):
    client_ip = request.client.host
    # Only rate limit analysis and chat endpoints
    if any(path in request.url.path for path in ["/api/creator/analyze", "/api/oracle/chat", "/api/multiverse/simulate"]):
        now = datetime.now()
        # Clean older timestamps
        if client_ip in IP_LIMITS:
            IP_LIMITS[client_ip] = [t for t in IP_LIMITS[client_ip] if now - t < timedelta(seconds=RATE_LIMIT_SECONDS)]
        else:
            IP_LIMITS[client_ip] = []
            
        if len(IP_LIMITS[client_ip]) >= RATE_LIMIT_MAX_REQUESTS:
            raise HTTPException(status_code=429, detail="Too many requests. Please try again after a minute.")
            
        IP_LIMITS[client_ip].append(now)
        
    response = await call_next(request)
    return response

# Request schemas
class URLAnalyzeRequest(BaseModel):
    url: str
    model: str = "gemini"

class SimulateRequest(BaseModel):
    action: str
    model: str = "gemini"

class ChatRequest(BaseModel):
    question: str
    model: str = "gemini"

# Seed default mock data representing Project2Product AI repository scan
def seed_mock_data_if_empty(db: Session):
    repo_count = db.query(RepositoryIntelligence).count()
    if repo_count > 0:
        return
        
    print("Seeding Software Asset Intelligence data for Project2Product AI...")
    
    # Clear old table structures to seed clean slate
    db.query(AudiencePersona).delete()
    db.query(Opportunity).delete()
    db.query(Simulation).delete()
    db.query(BrandOracle).delete()
    db.query(Analytics).delete()
    db.query(CreatorProfile).delete()
    db.query(User).delete()
    db.commit()
    
    user_id = str(uuid.uuid4())
    mock_user = User(
        id=user_id,
        name="Staff Software Architect",
        email="architect@project2product.ai"
    )
    db.add(mock_user)
    db.commit()
    
    profile_id = str(uuid.uuid4())
    profile = CreatorProfile(
        id=profile_id,
        userId=user_id,
        name="Project2Product AI",
        niche="FastAPI, React, SQLite, SQLAlchemy",
        contentStyle="Modular Client-Server Architecture",
        expertise="Python, TypeScript, REST API, AST Scanning, RAG search",
        personality="Clean architecture, decoupled intelligence components",
        audienceType="Software Engineers, Startup Founders, Product Managers",
        followers=3670, # mapped to total LOC
        monthlyRevenue=16000.0, # mapped to files count index
        engagementRate=88.5, # maintainability rating
        growthScore=92, # technical readiness
        creatorScore=90 # average capability score
    )
    db.add(profile)
    db.commit()
    
    # Save settings
    settings = Settings(
        id=str(uuid.uuid4()),
        creatorProfileId=profile_id,
        aiModel="gemini",
        insightFrequency="Realtime",
        predictionDepth="Deep",
        integrations=json.dumps({"github": True, "docker": True, "jira": False, "slack": False}),
        notifications=json.dumps({"scans": True, "opportunities": True, "system": True}),
        dataPrivacy=json.dumps({"export": True, "delete": True, "encryption": True}),
        theme="dark"
    )
    db.add(settings)
    
    # Seed RepositoryIntelligence
    repo_intel = RepositoryIntelligence(
        id=str(uuid.uuid4()),
        creatorProfileId=profile_id,
        repoUrl="https://github.com/shriya/Project2ProductAI",
        repoName="Project2Product AI",
        languages=json.dumps({"Python": 1400, "TypeScript": 1820, "HTML/CSS": 450}),
        frameworks=json.dumps(["FastAPI", "React", "Vite", "SQLAlchemy"]),
        folderStructure=json.dumps(["backend", "backend/utils", "frontend", "frontend/src", "frontend/src/views"]),
        dependencies=json.dumps({
            "fastapi": "^0.110.0",
            "sqlalchemy": "^2.0.0",
            "google-genai": "^2.8.0",
            "react": "^18.2.0",
            "framer-motion": "^11.0.0"
        }),
        apis=json.dumps([
            {"method": "GET", "path": "/api/dashboard", "file": "backend/main.py"},
            {"method": "POST", "path": "/api/creator/analyze", "file": "backend/main.py"},
            {"method": "POST", "path": "/api/oracle/chat", "file": "backend/main.py"},
            {"method": "POST", "path": "/api/multiverse/simulate", "file": "backend/main.py"}
        ]),
        databases=json.dumps(["SQLite"]),
        orm="SQLAlchemy",
        services=json.dumps(["backend/utils/scanner.py", "backend/agents.py"]),
        middleware=json.dumps(["CORSMiddleware", "rate_limiting_middleware"]),
        configuration=json.dumps(["backend/.env", "frontend/vite.config.ts"]),
        docker=json.dumps({"has_dockerfile": False, "ports": []}),
        cicd=json.dumps({"has_github_actions": False}),
        tests=json.dumps([])
    )
    db.add(repo_intel)
    
    # Seed SoftwareCapabilities & decisions
    caps = [
        {
            "name": "AST Static Code Scanner",
            "confidence": 95,
            "evidence": ["backend/utils/scanner.py", "PythonASTScanner class", "ast module imports"],
            "assumptions": ["Assumes source files are readable locally", "Limited AST parsing for python; regex fallback for JS/TS"],
            "productDna": {
                "technicalReadiness": 90, "businessValue": 85, "reusability": 95,
                "maintainability": 88, "security": 92, "scalability": 90,
                "extractionEffort": 30, "marketOpportunity": 80, "confidence": 95,
                "recommendedProduct": "Software Intelligence API"
            },
            "decisions": {
                "whatIsThis": "Static code syntax extraction tool using AST modules.",
                "canBecomeProduct": "Yes", "shouldBecomeProduct": "Yes",
                "why": "Extremely high reusability and can be commercialized as a standalone developer scanner utility.",
                "bestProductForm": "SDK / Standalone API",
                "risks": ["Language-specific AST parsers require constant updates"],
                "nextSteps": [
                    {"title": "Decouple AST parsing logic into private npm/pip package", "timeline": "Week 1"},
                    {"title": "Expose clean REST endpoint for AST tree extraction", "timeline": "Week 2"}
                ]
            }
        },
        {
            "name": "Unified SAIF AI Engine",
            "confidence": 90,
            "evidence": ["backend/agents.py", "SAIF_SYSTEM prompt", "run_saif_analysis function"],
            "assumptions": ["Requires Gemini API key", "Depends on scanner metadata input"],
            "productDna": {
                "technicalReadiness": 92, "businessValue": 90, "reusability": 88,
                "maintainability": 84, "security": 85, "scalability": 88,
                "extractionEffort": 40, "marketOpportunity": 95, "confidence": 90,
                "recommendedProduct": "Decision Intelligence Engine"
            },
            "decisions": {
                "whatIsThis": "Orchestrates multi-agent analysis for capability assessment and productization.",
                "canBecomeProduct": "Yes", "shouldBecomeProduct": "Yes",
                "why": "Solves the core business problem of software intelligence. Standalone SaaS potential is very high.",
                "bestProductForm": "SaaS Platform Component",
                "risks": ["LLM pricing fluctuation", "Token length limitation for large repos"],
                "nextSteps": [
                    {"title": "Implement prompt caching and parallel agent execution", "timeline": "Week 2"},
                    {"title": "Create standalone container deployment config", "timeline": "Week 3"}
                ]
            }
        },
        {
            "name": "RAG Advisor & Vector Search",
            "confidence": 88,
            "evidence": ["backend/vector_store.py", "database.py VectorEmbedding table", "search_vectors function"],
            "assumptions": ["Uses text-embedding-004 model", "Uses cosine similarity calculations on SQLite local database"],
            "productDna": {
                "technicalReadiness": 85, "businessValue": 80, "reusability": 90,
                "maintainability": 80, "security": 88, "scalability": 75,
                "extractionEffort": 50, "marketOpportunity": 85, "confidence": 88,
                "recommendedProduct": "AI Advisor Microservice"
            },
            "decisions": {
                "whatIsThis": "Semantic code search and context-driven Q&A bot.",
                "canBecomeProduct": "Yes", "shouldBecomeProduct": "Yes",
                "why": "Provides immediate value to developers looking to query large repositories semantically.",
                "bestProductForm": "Microservice API",
                "risks": ["Embedding generation delay", "Local cosine similarity performance on very large repos"],
                "nextSteps": [
                    {"title": "Add PGVector database connector support", "timeline": "Week 2-3"},
                    {"title": "Expose standalone vector search endpoints", "timeline": "Week 4"}
                ]
            }
        }
    ]
    
    for cap in caps:
        db_cap = SoftwareCapability(
            id=str(uuid.uuid4()),
            creatorProfileId=profile_id,
            name=cap["name"],
            confidence=cap["confidence"],
            evidenceCount=len(cap["evidence"]),
            productScore=cap["productDna"]["technicalReadiness"],
            details=cap["decisions"]["whatIsThis"],
            evidence=json.dumps(cap["evidence"]),
            assumptions=json.dumps(cap["assumptions"]),
            productDna=json.dumps(cap["productDna"]),
            decisions=json.dumps(cap["decisions"]),
            roadmap=json.dumps(cap["decisions"]["nextSteps"])
        )
        db.add(db_cap)
        
    # Map backward compatible models: AudiencePersona, Opportunity, Simulation, BrandOracle, Analytics
    saif_payload = {
        "repositorySummary": {
            "repo_name": "Project2Product AI",
            "total_files": 32,
            "total_loc": 3670,
            "languages": {"Python": 1400, "TypeScript": 1820, "HTML/CSS": 450},
            "frameworks": ["FastAPI", "React"],
            "databases": ["SQLite"],
            "orm": "SQLAlchemy",
            "services_count": 2,
            "middleware_count": 2,
            "has_docker": False,
            "has_cicd": False,
            "tests_count": 0
        },
        "capabilities": caps,
        "raw_scan": {
            "file_summaries": [
                {"file": "backend/main.py", "loc": 750, "classes": [], "functions": ["get_dashboard", "analyze_creator"], "imports": ["fastapi", "sqlalchemy.orm"]},
                {"file": "backend/agents.py", "loc": 480, "classes": [], "functions": ["run_saif_analysis", "call_gemini_json"], "imports": ["google.genai"]},
                {"file": "backend/utils/scanner.py", "loc": 300, "classes": ["PythonASTScanner"], "functions": ["scan_repository"], "imports": ["ast", "zipfile"]}
            ]
        }
    }
    
    cv_data = map_saif_to_creatorverse(saif_payload)
    
    # Save personas
    for p in cv_data["audience"]:
        db_p = AudiencePersona(
            id=str(uuid.uuid4()),
            creatorProfileId=profile_id,
            name=p["name"],
            value=p["value"],
            goals=json.dumps(p["goals"]),
            painPoints=json.dumps(p["painPoints"]),
            recommendedTypes=json.dumps(p.get("recommendedTypes", []))
        )
        db.add(db_p)
        
    # Save opportunities
    for o in cv_data["opportunities"]:
        db_o = Opportunity(
            id=str(uuid.uuid4()),
            creatorProfileId=profile_id,
            title=o["title"],
            description=o["description"],
            demandScore=o["demandScore"],
            type=o["type"],
            revenuePotential=o["revenuePotential"],
            competitionLevel=o["competitionLevel"]
        )
        db.add(db_o)
        
    # Save simulations
    for s in cv_data["scenarios"]:
        g_best = s["bestGrowth"].replace("+","").replace("%","")
        g_expected = s["expectedGrowth"].replace("+","").replace("%","")
        g_worst = s["worstGrowth"].replace("+","").replace("%","")
        db_s = Simulation(
            id=str(uuid.uuid4()),
            creatorProfileId=profile_id,
            action=s["action"],
            bestRevenue=s["bestRevenue"],
            bestGrowth=g_best,
            bestProbability=s["bestProbability"],
            expectedRevenue=s["expectedRevenue"],
            expectedGrowth=g_expected,
            expectedProbability=s["expectedProbability"],
            worstRevenue=s["worstRevenue"],
            worstGrowth=g_worst,
            worstProbability=s["worstProbability"],
            audienceReaction=s["audienceReaction"]
        )
        db.add(db_s)
        
    # Save brand oracle
    brand_data = cv_data["brandOracle"]
    db_b = BrandOracle(
        id=str(uuid.uuid4()),
        creatorProfileId=profile_id,
        brandHealthScore=brand_data["brandHealthScore"],
        positioning=brand_data["positioning"],
        nicheAuthority=brand_data["nicheAuthority"],
        trustScore=brand_data["trustScore"],
        brandPersonality=brand_data["brandPersonality"],
        expansionOpportunities=json.dumps(brand_data["expansionOpportunities"]),
        competitorComparison=json.dumps(brand_data["competitorComparison"])
    )
    db.add(db_b)
    
    # Save analytics
    anal_data = cv_data["analytics"]
    db_a = Analytics(
        id=str(uuid.uuid4()),
        creatorProfileId=profile_id,
        followersHistory=json.dumps(anal_data["followersHistory"]),
        engagementHistory=json.dumps(anal_data["engagementHistory"]),
        contentHistory=json.dumps(anal_data["contentHistory"]),
        advancedHistory=json.dumps(anal_data["advancedHistory"])
    )
    db.add(db_a)
    
    db.commit()
    print("Database seeded successfully!")

# Initialize database tables and seed sample data
init_db()
db_session = SessionLocal()
seed_mock_data_if_empty(db_session)
db_session.close()
# API Key helper
def get_api_key(db: Session) -> str:
    set_obj = db.query(Settings).first()

    # Read from environment variable
    env_key = os.getenv("GEMINI_API_KEY")
    if env_key:
        return env_key

    # Fallback to database
    if set_obj and hasattr(set_obj, "integrations"):
        try:
            ints = json.loads(set_obj.integrations)
            if ints.get("api_key"):
                return ints["api_key"]
        except Exception:
            pass

    return ""
# REST APIs
@app.get("/api/me")
def get_me(db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    profile = db.query(CreatorProfile).filter(CreatorProfile.userId == user.id).first()
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "creatorProfile": {
            "id": profile.id,
            "niche": profile.niche,
            "contentStyle": profile.contentStyle,
            "expertise": profile.expertise
        } if profile else None
    }

@app.get("/api/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    profile = db.query(CreatorProfile).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Creator profile not found")
        
    repo_intel = db.query(RepositoryIntelligence).filter(RepositoryIntelligence.creatorProfileId == profile.id).first()
    caps = db.query(SoftwareCapability).filter(SoftwareCapability.creatorProfileId == profile.id).all()
    
    saif_capabilities = []
    for c in caps:
        saif_capabilities.append({
            "name": c.name,
            "confidence": c.confidence,
            "evidenceCount": c.evidenceCount,
            "productScore": c.productScore,
            "details": c.details,
            "evidence": json.loads(c.evidence),
            "assumptions": json.loads(c.assumptions),
            "productDna": json.loads(c.productDna),
            "decisions": json.loads(c.decisions),
            "roadmap": json.loads(c.roadmap)
        })
        
    saif_repo = {
        "repo_url": repo_intel.repoUrl if repo_intel else "",
        "repo_name": repo_intel.repoName if repo_intel else "Project2Product AI",
        "languages": json.loads(repo_intel.languages) if repo_intel else {"Python": 1400, "TypeScript": 1820},
        "frameworks": json.loads(repo_intel.frameworks) if repo_intel else ["FastAPI", "React"],
        "folder_structure": json.loads(repo_intel.folderStructure) if repo_intel else ["backend", "frontend"],
        "dependencies": json.loads(repo_intel.dependencies) if repo_intel else {},
        "apis": json.loads(repo_intel.apis) if repo_intel else [],
        "databases": json.loads(repo_intel.databases) if repo_intel else ["SQLite"],
        "orm": repo_intel.orm if repo_intel else "SQLAlchemy",
        "services_count": len(json.loads(repo_intel.services)) if repo_intel and repo_intel.services else 0,
        "middleware_count": len(json.loads(repo_intel.middleware)) if repo_intel and repo_intel.middleware else 0,
        "has_docker": json.loads(repo_intel.docker).get("has_dockerfile", False) if repo_intel and repo_intel.docker else False,
        "has_cicd": json.loads(repo_intel.cicd).get("has_github_actions", False) if repo_intel and repo_intel.cicd else False,
        "tests_count": len(json.loads(repo_intel.tests)) if repo_intel and repo_intel.tests else 0
    } if repo_intel else None

    # Backward compatibility mappings
    personas = db.query(AudiencePersona).filter(AudiencePersona.creatorProfileId == profile.id).all()
    opportunities = db.query(Opportunity).filter(Opportunity.creatorProfileId == profile.id).all()
    simulations = db.query(Simulation).filter(Simulation.creatorProfileId == profile.id).all()
    brand = db.query(BrandOracle).filter(BrandOracle.creatorProfileId == profile.id).first()
    anal = db.query(Analytics).filter(Analytics.creatorProfileId == profile.id).first()
    set_obj = db.query(Settings).filter(Settings.creatorProfileId == profile.id).first()
    
    return {
        # Native SAIF data
        "repoIntelligence": saif_repo,
        "capabilities": saif_capabilities,
        
        # CreatorVerse compatibility fields
        "creator": {
            "name": profile.name,
            "niche": profile.niche,
            "contentStyle": profile.contentStyle,
            "expertise": profile.expertise,
            "personality": profile.personality,
            "audienceType": profile.audienceType,
            "followers": profile.followers,
            "monthlyRevenue": profile.monthlyRevenue,
            "engagementRate": profile.engagementRate,
            "growthScore": profile.growthScore,
            "creatorScore": profile.creatorScore,
            "consistencyScore": profile.consistencyScore or 80,
            "engagementScore": profile.engagementScore or 80,
            "audienceQualityScore": profile.audienceQualityScore or 80,
            "monetizationPotentialScore": profile.monetizationPotentialScore or 80,
        },
        "insight": {
            "title": profile.insightTitle or "Software Asset Intelligence Engine",
            "recommendation": profile.insightRecommendation or "Modular capability decoupling recommended.",
            "insightsList": json.loads(profile.insightList or "[]")
        },
        "audience": [
            {
                "name": p.name,
                "value": p.value,
                "goals": json.loads(p.goals),
                "painPoints": json.loads(p.painPoints),
                "recommendedTypes": json.loads(p.recommendedTypes) if p.recommendedTypes else []
            } for p in personas
        ],
        "scenarios": [
            {
                "title": s.action,
                "type": "Product Extraction Scenario",
                "revenue": s.expectedRevenue,
                "growth": s.expectedGrowth,
                "probability": s.expectedProbability,
                "details": {
                    "best": {"revenue": s.bestRevenue, "growth": s.bestGrowth, "probability": s.bestProbability},
                    "expected": {"revenue": s.expectedRevenue, "growth": s.expectedGrowth, "probability": s.expectedProbability},
                    "worst": {"revenue": s.worstRevenue, "growth": s.worstGrowth, "probability": s.worstProbability},
                    "audienceReaction": s.audienceReaction
                }
            } for s in simulations
        ],
        "opportunities": [
            {
                "id": o.id,
                "title": o.title,
                "description": o.description,
                "demandScore": o.demandScore,
                "type": o.type,
                "revenuePotential": o.revenuePotential,
                "competitionLevel": o.competitionLevel
            } for o in opportunities
        ],
        "brandOracle": {
            "brandHealthScore": brand.brandHealthScore if brand else 85,
            "positioning": brand.positioning if brand else "",
            "nicheAuthority": brand.nicheAuthority if brand else 80,
            "trustScore": brand.trustScore if brand else 80,
            "brandPersonality": brand.brandPersonality if brand else "Modular Microservice Oriented",
            "expansionOpportunities": json.loads(brand.expansionOpportunities) if brand else [],
            "competitorComparison": json.loads(brand.competitorComparison) if brand else []
        } if brand else None,
        "analytics": {
            "followersHistory": json.loads(anal.followersHistory) if anal else [],
            "engagementHistory": json.loads(anal.engagementHistory) if anal else [],
            "contentHistory": json.loads(anal.contentHistory) if anal else {"top": [], "worst": []},
            "advancedHistory": json.loads(anal.advancedHistory) if anal else {}
        } if anal else None,
        "settings": {
            "aiModel": set_obj.aiModel if set_obj else "gemini",
            "insightFrequency": set_obj.insightFrequency if set_obj else "Weekly",
            "predictionDepth": set_obj.predictionDepth if set_obj else "Deep",
            "integrations": json.loads(set_obj.integrations) if set_obj else {},
            "notifications": json.loads(set_obj.notifications) if set_obj else {},
            "dataPrivacy": json.loads(set_obj.dataPrivacy) if set_obj else {},
            "theme": set_obj.theme if set_obj else "dark"
        } if set_obj else None
    }

@app.post("/api/creator/analyze")
def analyze_creator(request: URLAnalyzeRequest, db: Session = Depends(get_db)):
    api_key = get_api_key(db)

    temp_root = os.path.join(os.path.dirname(__file__), "temp_repos")

    try:
        # Download and extract repository (supports git URL or local path)
        repo_path = download_and_extract_repo(request.url, temp_root)

        if not api_key:
            print("Notice: GEMINI_API_KEY missing. Running offline SAIF static AST analysis pipeline.")

        # Run SAIF static analysis + LLM reasoning (or offline fallback)
        saif_res = run_saif_analysis(repo_path, request.url, api_key, model=request.model)
        
        # User & Creator profile
        user = db.query(User).first()
        if not user:
            user = User(id=str(uuid.uuid4()), name="Software Architect", email="architect@project2product.ai")
            db.add(user)
            db.commit()
            
        profile = db.query(CreatorProfile).filter(CreatorProfile.userId == user.id).first()
        if not profile:
            profile = CreatorProfile(id=str(uuid.uuid4()), userId=user.id)
            db.add(profile)
            db.commit()
            
        # Map SAIF data to backwards compatible structures
        cv_data = map_saif_to_creatorverse(saif_res)
        
        # Update CreatorProfile models
        c = cv_data["creator"]
        profile.name = c["name"]
        profile.niche = c["niche"]
        profile.contentStyle = c["contentStyle"]
        profile.expertise = c["expertise"]
        profile.personality = c["personality"]
        profile.audienceType = c["audienceType"]
        profile.followers = c["followers"]
        profile.monthlyRevenue = c["monthlyRevenue"]
        profile.engagementRate = c["engagementRate"]
        profile.growthScore = c["growthScore"]
        profile.creatorScore = c["creatorScore"]
        profile.consistencyScore = c["consistencyScore"]
        profile.engagementScore = c["engagementScore"]
        profile.audienceQualityScore = c["audienceQualityScore"]
        profile.monetizationPotentialScore = c["monetizationPotentialScore"]
        
        # Insights mapping
        ins = cv_data["insight"]
        profile.insightTitle = ins["title"]
        profile.insightRecommendation = ins["recommendation"]
        profile.insightList = json.dumps(ins["insightsList"])
        db.commit()
        
        # Save Native SAIF models: RepositoryIntelligence
        db.query(RepositoryIntelligence).filter(RepositoryIntelligence.creatorProfileId == profile.id).delete()
        s_repo = saif_res.get("repositorySummary", {})
        raw_scan = saif_res.get("raw_scan", {})
        
        # Safely retrieve dependencies from raw_scan (where scan_repository stores them)
        # or from repositorySummary if present, with empty dict fallback
        dependencies = raw_scan.get("dependencies", s_repo.get("dependencies", {}))
        
        db_intel = RepositoryIntelligence(
            id=str(uuid.uuid4()),
            creatorProfileId=profile.id,
            repoUrl=request.url,
            repoName=s_repo.get("repo_name", "Unnamed Repository"),
            languages=json.dumps(s_repo.get("languages", {})),
            frameworks=json.dumps(s_repo.get("frameworks", [])),
            folderStructure=json.dumps(raw_scan.get("folder_structure", [])),
            dependencies=json.dumps(dependencies),
            apis=json.dumps(raw_scan.get("apis", [])),
            databases=json.dumps(s_repo.get("databases", [])),
            orm=s_repo.get("orm", "Not detected"),
            services=json.dumps(raw_scan.get("services", [])),
            middleware=json.dumps(raw_scan.get("middleware", [])),
            configuration=json.dumps(raw_scan.get("configuration", [])),
            docker=json.dumps(raw_scan.get("docker", {})),
            cicd=json.dumps(raw_scan.get("cicd", {})),
            tests=json.dumps(raw_scan.get("tests", []))
        )
        db.add(db_intel)
        
        # Save Native SAIF models: SoftwareCapability
        db.query(SoftwareCapability).filter(SoftwareCapability.creatorProfileId == profile.id).delete()
        for cap in saif_res.get("capabilities", []):
            cap_name = cap.get("name", "Unknown Capability")
            cap_confidence = cap.get("confidence", 0)
            cap_evidence_count = cap.get("evidenceCount", 0)
            cap_product_score = cap.get("productScore", 0)
            cap_details = cap.get("details", "")
            cap_evidence = cap.get("evidence", [])
            cap_assumptions = cap.get("assumptions", [])
            cap_product_dna = cap.get("productDna", {})
            cap_decisions = cap.get("decisions", {})
            cap_roadmap = cap.get("roadmap", cap_decisions.get("nextSteps", []))
            
            db_cap = SoftwareCapability(
                id=str(uuid.uuid4()),
                creatorProfileId=profile.id,
                name=cap_name,
                confidence=cap_confidence,
                evidenceCount=cap_evidence_count,
                productScore=cap_product_score,
                details=cap_details,
                evidence=json.dumps(cap_evidence),
                assumptions=json.dumps(cap_assumptions),
                productDna=json.dumps(cap_product_dna),
                decisions=json.dumps(cap_decisions),
                roadmap=json.dumps(cap_roadmap)
            )
            db.add(db_cap)
            
        # Clean and replace AudiencePersona
        db.query(AudiencePersona).filter(AudiencePersona.creatorProfileId == profile.id).delete()
        for p in cv_data["audience"]:
            db_p = AudiencePersona(
                id=str(uuid.uuid4()),
                creatorProfileId=profile.id,
                name=p["name"],
                value=p["value"],
                goals=json.dumps(p["goals"]),
                painPoints=json.dumps(p["painPoints"]),
                recommendedTypes=json.dumps(p.get("recommendedTypes", []))
            )
            db.add(db_p)
            
        # Clean and replace Opportunity
        db.query(Opportunity).filter(Opportunity.creatorProfileId == profile.id).delete()
        for o in cv_data["opportunities"]:
            db_o = Opportunity(
                id=str(uuid.uuid4()),
                creatorProfileId=profile.id,
                title=o["title"],
                description=o["description"],
                demandScore=o["demandScore"],
                type=o["type"],
                revenuePotential=o["revenuePotential"],
                competitionLevel=o["competitionLevel"]
            )
            db.add(db_o)
            
        # Clean and replace Simulation
        db.query(Simulation).filter(Simulation.creatorProfileId == profile.id).delete()
        for s in cv_data["scenarios"]:
            g_best = s["bestGrowth"].replace("+","").replace("%","")
            g_expected = s["expectedGrowth"].replace("+","").replace("%","")
            g_worst = s["worstGrowth"].replace("+","").replace("%","")
            db_s = Simulation(
                id=str(uuid.uuid4()),
                creatorProfileId=profile.id,
                action=s["action"],
                bestRevenue=s["bestRevenue"],
                bestGrowth=g_best,
                bestProbability=s["bestProbability"],
                expectedRevenue=s["expectedRevenue"],
                expectedGrowth=g_expected,
                expectedProbability=s["expectedProbability"],
                worstRevenue=s["worstRevenue"],
                worstGrowth=g_worst,
                worstProbability=s["worstProbability"],
                audienceReaction=s["audienceReaction"]
            )
            db.add(db_s)
            
        # Clean and replace BrandOracle
        db.query(BrandOracle).filter(BrandOracle.creatorProfileId == profile.id).delete()
        brand_data = cv_data["brandOracle"]
        db_b = BrandOracle(
            id=str(uuid.uuid4()),
            creatorProfileId=profile.id,
            brandHealthScore=brand_data["brandHealthScore"],
            positioning=brand_data["positioning"],
            nicheAuthority=brand_data["nicheAuthority"],
            trustScore=brand_data["trustScore"],
            brandPersonality=brand_data["brandPersonality"],
            expansionOpportunities=json.dumps(brand_data["expansionOpportunities"]),
            competitorComparison=json.dumps(brand_data["competitorComparison"])
        )
        db.add(db_b)
        
        # Clean and replace Analytics
        db.query(Analytics).filter(Analytics.creatorProfileId == profile.id).delete()
        anal_data = cv_data["analytics"]
        db_a = Analytics(
            id=str(uuid.uuid4()),
            creatorProfileId=profile.id,
            followersHistory=json.dumps(anal_data["followersHistory"]),
            engagementHistory=json.dumps(anal_data["engagementHistory"]),
            contentHistory=json.dumps(anal_data["contentHistory"]),
            advancedHistory=json.dumps(anal_data["advancedHistory"])
        )
        db.add(db_a)
        
        # Ingest into Vector Database for RAG Search
        db.query(VectorEmbedding).filter(VectorEmbedding.creatorProfileId == profile.id).delete()
        db.commit()
        
        repo_name = s_repo.get("repo_name", "Unnamed Repository")
        repo_frameworks = s_repo.get("frameworks", [])
        repo_languages = s_repo.get("languages", {})
        repo_total_loc = s_repo.get("total_loc", 0)
        repo_total_files = s_repo.get("total_files", 0)
        repo_databases = s_repo.get("databases", [])
        repo_orm = s_repo.get("orm", "Not detected")
        repo_has_docker = s_repo.get("has_docker", False)
        exec_report = saif_res.get("executiveReport", "No executive report available.")
        capabilities_list = saif_res.get("capabilities", [])
        
        rag_chunks = [
            f"Repository Name: {repo_name}",
            f"Repository Tech Stack: {', '.join(repo_frameworks)} using languages {', '.join(repo_languages.keys())}",
            f"Project Code Size: {repo_total_loc} Lines of Code in {repo_total_files} files",
            f"Database Configuration: {', '.join(repo_databases)} with ORM {repo_orm}",
            f"Infrastructure Docker: {'Has Docker configuration' if repo_has_docker else 'No Docker configuration found'}",
            f"Executive Report Summary: {exec_report}"
        ]
        
        for cap in capabilities_list:
            cap_name = cap.get("name", "Unknown Capability")
            cap_confidence = cap.get("confidence", 0)
            cap_details = cap.get("details", "")
            cap_evidence = cap.get("evidence", [])
            cap_product_dna = cap.get("productDna", {})
            cap_decisions = cap.get("decisions", {})
            cap_recommended_product = cap_product_dna.get("recommendedProduct", "Unknown")
            cap_can_productize = cap_decisions.get("canBecomeProduct", "No")
            cap_should_productize = cap_decisions.get("shouldBecomeProduct", "No")
            cap_why = cap_decisions.get("why", "")
            cap_next_steps = cap_decisions.get("nextSteps", [])
            
            rag_chunks.append(
                f"Discovered Capability '{cap_name}' (Confidence: {cap_confidence}%): {cap_details}\n"
                f"Evidence: {', '.join(cap_evidence)}\n"
                f"DNA Productization recommended form: {cap_recommended_product}\n"
                f"Decisions: Can productize: {cap_can_productize}. Should productize: {cap_should_productize}. Why: {cap_why}\n"
                f"Transformation Timeline: {', '.join([s.get('title', '') + ' (' + s.get('timeline', '') + ')' for s in cap_next_steps])}"
            )
            
        add_texts(db, profile.id, rag_chunks, request.url, api_key)
        
        # Clean temporary extraction folder
        try:
            if os.path.exists(repo_path) and "temp_repos" in repo_path:
                shutil.rmtree(os.path.dirname(repo_path), ignore_errors=True)
        except:
            pass
            
        db.commit()
        return get_dashboard(db)
        
    except Exception as e:
        db.rollback()
        print(f"Error in analysis pipeline: {e}")
        # Return partial dashboard data instead of crashing
        # This ensures the frontend always receives a valid JSON response
        try:
            return get_dashboard(db)
        except Exception:
            # If even get_dashboard fails, return a minimal valid response
            return {
                "repoIntelligence": None,
                "capabilities": [],
                "creator": {
                    "name": "Analysis Incomplete",
                    "niche": "N/A",
                    "contentStyle": "N/A",
                    "expertise": "N/A",
                    "personality": "N/A",
                    "audienceType": "N/A",
                    "followers": 0,
                    "monthlyRevenue": 0.0,
                    "engagementRate": 0.0,
                    "growthScore": 0,
                    "creatorScore": 0,
                    "consistencyScore": 80,
                    "engagementScore": 80,
                    "audienceQualityScore": 80,
                    "monetizationPotentialScore": 80,
                },
                "insight": {
                    "title": "Analysis encountered an issue",
                    "recommendation": f"Partial analysis completed. Error: {str(e)}",
                    "insightsList": ["Analysis pipeline encountered an error. Some data may be incomplete."]
                },
                "audience": [],
                "scenarios": [],
                "opportunities": [],
                "brandOracle": None,
                "analytics": None,
                "settings": None
            }

@app.get("/api/audience/personas")
def get_personas(db: Session = Depends(get_db)):
    profile = db.query(CreatorProfile).first()
    if not profile:
        return []
    personas = db.query(AudiencePersona).filter(AudiencePersona.creatorProfileId == profile.id).all()
    return [{
        "id": p.id,
        "name": p.name,
        "goals": json.loads(p.goals),
        "painPoints": json.loads(p.painPoints),
        "recommendedTypes": json.loads(p.recommendedTypes) if p.recommendedTypes else []
    } for p in personas]

@app.get("/api/opportunities")
def get_opportunities(db: Session = Depends(get_db)):
    profile = db.query(CreatorProfile).first()
    if not profile:
        return []
    opps = db.query(Opportunity).filter(Opportunity.creatorProfileId == profile.id).all()
    return [{
        "id": o.id,
        "title": o.title,
        "description": o.description,
        "demandScore": o.demandScore,
        "type": o.type,
        "revenuePotential": o.revenuePotential,
        "competitionLevel": o.competitionLevel
    } for o in opps]

@app.post("/api/multiverse/simulate")
def simulate_action(request: SimulateRequest, db: Session = Depends(get_db)):
    api_key = get_api_key(db)
    profile = db.query(CreatorProfile).first()
    if not profile:
        raise HTTPException(status_code=404, detail="No active profile found.")
        
    if not api_key:
        return {
            "action": request.action,
            "bestRevenue": "$10k/mo", "bestGrowth": "+45%", "bestProbability": 78,
            "expectedRevenue": "$5k/mo", "expectedGrowth": "+25%", "expectedProbability": 62,
            "worstRevenue": "$1k/mo", "worstGrowth": "+5%", "worstProbability": 25,
            "audienceReaction": "Configure GEMINI_API_KEY to run dynamic LLM transformation simulations."
        }
        
    repo_intel = db.query(RepositoryIntelligence).filter(RepositoryIntelligence.creatorProfileId == profile.id).first()
    repo_desc = f"Repository Name: {repo_intel.repoName if repo_intel else 'Unknown'}. Frameworks: {repo_intel.frameworks if repo_intel else 'Unknown'}."
    
    prompt = f"""
    Codebase context: {repo_desc}
    Action: Simulate extraction of software asset / capability: '{request.action}'.
    
    Predict Outcomes: Best, Expected, and Worst Case scenarios. Output exact JSON format:
    {{
      "action": "string",
      "bestRevenue": "string (e.g. $10k/mo)",
      "bestGrowth": "string (e.g. +35%)",
      "bestProbability": integer,
      "expectedRevenue": "string",
      "expectedGrowth": "string",
      "expectedProbability": integer,
      "worstRevenue": "string",
      "worstGrowth": "string",
      "worstProbability": integer,
      "audienceReaction": "string (detailed description of technical benefits and risks)"
    }}
    """
    
    try:
        system_instr = "You are a software business model simulator. You output ONLY JSON."
        data = call_gemini_json(prompt, system_instr, api_key, request.model)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")

@app.post("/api/oracle/chat")
def oracle_chat(request: ChatRequest, db: Session = Depends(get_db)):
    api_key = get_api_key(db)
    profile = db.query(CreatorProfile).first()
    if not profile:
        raise HTTPException(status_code=404, detail="No active creator/software profile found. Analyze repository first.")
        
    retrieved_context = ""
    if api_key:
        try:
            matches = search_vectors(db, profile.id, request.question, api_key, k=4)
            retrieved_context = "\n".join([f"- {m['text']}" for m in matches])
        except Exception as e:
            print(f"RAG search error: {e}")
            
    repo_intel = db.query(RepositoryIntelligence).filter(RepositoryIntelligence.creatorProfileId == profile.id).first()
    repo_context = f"""
    Software Project Info:
    - Name: {profile.name}
    - Tech Stack: {profile.niche}
    - Complexity Score: {profile.monthlyRevenue} (files index)
    - Code Quality rating: {profile.engagementRate}%
    - Languages found: {repo_intel.languages if repo_intel else 'SQLite'}
    """
    
    prompt = f"""
    You are a strategic AI Software Architecture and Productization advisor.
    
    Context about the software project:
    {repo_context}
    
    Ingested Static Analysis RAG context:
    {retrieved_context}
    
    User Question: {request.question}
    
    Provide a professional, tailored response using code-level context. Return JSON with this structure:
    {{
      "recommendation": "detailed technical/strategic answer",
      "confidenceScore": integer (0-100),
      "projectedRevenue": "string (e.g. $5k-$8k/mo or N/A)",
      "risks": ["risk 1", "risk 2"]
    }}
    """
    
    if not api_key:
        return {
            "recommendation": "Please configure your GEMINI_API_KEY in Settings to enable the dynamic RAG advisory chat. This is a local offline advisor preview.",
            "confidenceScore": 95,
            "projectedRevenue": "$0 (API KEY MISSING)",
            "risks": ["Offline mode active", "Vector search fallback active"]
        }
        
    try:
        system_instr = "You are a strategic Software Asset advisor. You must answer questions using codebase context and return JSON."
        res = call_gemini_json(prompt, system_instr, api_key, request.model)
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Advisor chat failed: {str(e)}")

@app.get("/api/settings")
def get_settings(db: Session = Depends(get_db)):
    profile = db.query(CreatorProfile).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    set_obj = db.query(Settings).filter(Settings.creatorProfileId == profile.id).first()
    if not set_obj:
        set_obj = Settings(
            id=str(uuid.uuid4()),
            creatorProfileId=profile.id,
            aiModel="gemini",
            insightFrequency="Realtime",
            predictionDepth="Deep",
            integrations=json.dumps({"github": True, "docker": True, "jira": False, "slack": False}),
            notifications=json.dumps({"scans": True, "opportunities": True, "system": True}),
            dataPrivacy=json.dumps({"export": True, "delete": True, "encryption": True}),
            theme="dark"
        )
        db.add(set_obj)
        db.commit()
        
    return {
        "aiModel": set_obj.aiModel,
        "insightFrequency": set_obj.insightFrequency,
        "predictionDepth": set_obj.predictionDepth,
        "integrations": json.loads(set_obj.integrations),
        "notifications": json.loads(set_obj.notifications),
        "dataPrivacy": json.loads(set_obj.dataPrivacy),
        "theme": set_obj.theme
    }

@app.post("/api/settings")
def update_settings(data: dict = Body(...), db: Session = Depends(get_db)):
    profile = db.query(CreatorProfile).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    set_obj = db.query(Settings).filter(Settings.creatorProfileId == profile.id).first()
    if not set_obj:
        set_obj = Settings(id=str(uuid.uuid4()), creatorProfileId=profile.id)
        db.add(set_obj)
        
    if "aiModel" in data: set_obj.aiModel = data["aiModel"]
    if "insightFrequency" in data: set_obj.insightFrequency = data["insightFrequency"]
    if "predictionDepth" in data: set_obj.predictionDepth = data["predictionDepth"]
    if "integrations" in data: set_obj.integrations = json.dumps(data["integrations"])
    if "notifications" in data: set_obj.notifications = json.dumps(data["notifications"])
    if "dataPrivacy" in data: set_obj.dataPrivacy = json.dumps(data["dataPrivacy"])
    if "theme" in data: set_obj.theme = data["theme"]
    
    if "creatorName" in data and data["creatorName"]:
        profile.name = data["creatorName"]
        user = db.query(User).filter(User.id == profile.userId).first()
        if user:
            user.name = data["creatorName"]
            
    db.commit()
    return {"success": True}
