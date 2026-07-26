import os
import json
import re
import random
import time
from google import genai
from google.genai import types
from utils.retry import retry
from utils.scanner import scan_repository

# Unified SAIF Agent System Prompt
SAIF_SYSTEM = """
You are the Software Asset Intelligence Framework (SAIF) Agent.
Your task is to analyze static analysis metadata from a codebase and perform deep repository intelligence, capability discovery, evidence extraction, product DNA scoring, and productization decision analysis.

Analyze the repository details provided:
- Languages, frameworks, folder structures, dependencies, API endpoints, configuration files, and file summaries (with AST classes, functions, and imports).

You must discover logical business capabilities (e.g., Authentication, Authorization, Billing, Analytics, CRM, Notifications, Payments, Reporting, Search, Scheduling, Workflow, User Management) and return a highly detailed, explainable JSON object.

Return a single JSON object with EXACTLY this structure:
{
  "repositorySummary": {
    "repo_name": "string",
    "total_files": integer,
    "total_loc": integer,
    "languages": { "LanguageName": LOC_integer },
    "frameworks": ["string"],
    "dependencies": { "package_name": "version_string" },
    "databases": ["string"],
    "orm": "string",
    "services_count": integer,
    "middleware_count": integer,
    "has_docker": boolean,
    "has_cicd": boolean,
    "tests_count": integer
  },
  "capabilities": [
    {
      "name": "string (e.g., Authentication)",
      "confidence": integer (0-100),
      "evidenceCount": integer,
      "productScore": integer (0-100),
      "details": "string",
      "evidence": ["string (e.g. imports, files, routes, classes that prove this capability exists)"],
      "assumptions": ["string (assumptions about context and architecture)"],
      "productDna": {
        "technicalReadiness": integer (0-100),
        "businessValue": integer (0-100),
        "reusability": integer (0-100),
        "maintainability": integer (0-100),
        "security": integer (0-100),
        "scalability": integer (0-100),
        "extractionEffort": integer (0-100),
        "marketOpportunity": integer (0-100),
        "confidence": integer (0-100),
        "recommendedProduct": "string (Possible outputs: Authentication-as-a-Service, Analytics API, Notification Platform, Reporting Service, Microservice, SDK, Internal Platform)"
      },
      "decisions": {
        "whatIsThis": "string",
        "canBecomeProduct": "Yes | No",
        "shouldBecomeProduct": "Yes | No",
        "why": "string",
        "bestProductForm": "string (e.g. SDK, Microservice, Standalone API, CLI Tool)",
        "risks": ["string"],
        "nextSteps": [
          {
            "title": "string",
            "timeline": "string (e.g. Week 1-2, Day 1-3)"
          }
        ]
      }
    }
  ],
  "executiveReport": "string (detailed markdown report containing repository summary, capabilities discovery list, productization roadmap, and risk analysis)"
}

Do not return any markdown code blocks (like ```json) in the raw API response text. Just return the raw JSON string.
"""
def call_gemini_json(prompt: str, system_instruction: str, api_key: str, model: str = "gemini") -> dict:
    if not api_key:
        raise ValueError("Missing GEMINI_API_KEY")

    print("=" * 60)
    print("API KEY:", repr(api_key))
    print("LENGTH:", len(api_key))
    print("=" * 60)

    client = genai.Client(api_key=api_key)

    print("GENAI SDK:", genai.__file__)
    print("CLIENT TYPE:", type(client))
    print("CLIENT:", client)

    # -----------------------------
    # DIRECT GEMINI TEST
    # -----------------------------
    try:
        print("\nRunning direct Gemini test...")

        test_response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents="Say only OK"
        )

        print("DIRECT TEST SUCCESS")
        print("DIRECT RESPONSE:", test_response.text)

    except Exception as e:
        print("DIRECT TEST FAILED")
        print(e)
        raise

    # -----------------------------
    # Select Model
    # -----------------------------
    if "pro" in model.lower():
        gemini_model = "gemini-3.1-pro-preview"
    else:
        gemini_model = "gemini-3.5-flash"

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        response_mime_type="application/json",
        temperature=0.2,
    )

    last_error = None

    for attempt in range(3):
        try:
            print(f"\nCalling Gemini ({gemini_model}) : Attempt {attempt+1}/3")

            response = client.models.generate_content(
                model=gemini_model,
                contents=prompt,
                config=config,
            )

            text = response.text.strip()

            if text.startswith("```"):
                text = re.sub(r"^```[a-zA-Z]*\n", "", text)
                text = re.sub(r"\n```$", "", text)
                text = text.strip()

            return json.loads(text)

        except Exception as e:
            last_error = e
            print("Gemini call failed:")
            print(e)

            if "503" in str(e) or "UNAVAILABLE" in str(e):
                time.sleep((2 ** attempt) + random.uniform(0, 1))
            else:
                raise

    raise last_error
def run_saif_analysis(repo_path: str, repo_url: str, api_key: str, model: str = "gemini") -> dict:
    """
    Orchestrates repository scan and runs the SAIF Gemini agent to extract capabilities and decisions.
    """
    print(f"Scanning codebase at {repo_path}...")
    scan_meta = scan_repository(repo_path)
    
    # We serialize the file summaries and other metadata, keeping it clean
    scan_summary_str = json.dumps({
        "repo_name": scan_meta["repo_name"],
        "repo_url": repo_url,
        "total_files": scan_meta["total_files"],
        "total_loc": scan_meta["total_loc"],
        "languages": scan_meta["languages"],
        "frameworks": scan_meta["frameworks"],
        "databases": scan_meta["databases"],
        "orm": scan_meta["orm"],
        "configuration": scan_meta["configuration"],
        "docker": scan_meta["docker"],
        "cicd": scan_meta["cicd"],
        "services_count": len(scan_meta["services"]),
        "middleware_count": len(scan_meta["middleware"]),
        "tests_count": len(scan_meta["tests"]),
        "apis": scan_meta["apis"][:40], # Top 40 endpoints
        "file_summaries": [
            {
                "file": f["file"],
                "classes": f["classes"],
                "functions": f["functions"],
                "imports": f["imports"]
            } for f in scan_meta["file_summaries"][:50] # Top 50 files
        ]
    }, indent=2)
    
    prompt = f"""
    Please analyze this repository metadata under the Software Asset Intelligence Framework (SAIF):
    
    Repository URL: {repo_url}
    
    Static Analysis Metadata:
    {scan_summary_str}
    
    Discover logical capabilities, extract evidence, assign Product DNA, and construct productization decisions.
    """
    
    try:
        saif_res = call_gemini_json(prompt, SAIF_SYSTEM, api_key, model)
        saif_res["raw_scan"] = scan_meta # Keep raw scan for local use
        return saif_res
    except Exception as e:
        print(f"Gemini SAIF pipeline failed: {e}")
        # Fallback offline generation if API fails or is not configured
        fallback_name = os.path.basename(repo_path) or "sample-project"
        return generate_offline_saif_fallback(fallback_name, repo_url, scan_meta)

def generate_offline_saif_fallback(repo_name: str, repo_url: str, scan_meta: dict) -> dict:
    """
    Fallback mock generator when Gemini is not available or errors out.
    """
    # Simple rule-based capability discovery
    capabilities = []
    
    # 1. Check Auth
    has_auth = False
    auth_evidence = []
    for f in scan_meta["file_summaries"]:
        if any(x in f["file"].lower() for x in ["auth", "login", "jwt", "session", "user"]):
            auth_evidence.append(f["file"])
            has_auth = True
    if has_auth:
        capabilities.append({
            "name": "Authentication & Session Management",
            "confidence": 90,
            "evidenceCount": len(auth_evidence),
            "productScore": 85,
            "details": "User authentication, JWT token generation, and secure session validation routes.",
            "evidence": auth_evidence[:5],
            "assumptions": ["Uses token-based authentication", "Stateless middleware implementation"],
            "productDna": {
                "technicalReadiness": 88,
                "businessValue": 80,
                "reusability": 95,
                "maintainability": 84,
                "security": 90,
                "scalability": 92,
                "extractionEffort": 40,
                "marketOpportunity": 85,
                "confidence": 90,
                "recommendedProduct": "Authentication-as-a-Service"
            },
            "decisions": {
                "whatIsThis": "A standard JWT and cookie authentication system.",
                "canBecomeProduct": "Yes",
                "shouldBecomeProduct": "Yes",
                "why": "High reusability across web apps and decoupling standard JWT logic reduces tech debt.",
                "bestProductForm": "Microservice",
                "risks": ["Security vulnerabilities if dependencies are outdated", "Token storage vulnerabilities on client-side"],
                "nextSteps": [
                    {"title": "Decouple DB connection from Auth handler", "timeline": "Week 1"},
                    {"title": "Deploy as standalone microservice using Docker", "timeline": "Week 2"}
                ]
            }
        })
        
    # 2. Check Database / Analytics
    has_db = len(scan_meta["databases"]) > 0
    if has_db:
        capabilities.append({
            "name": "Database Adapter & ORM Interface",
            "confidence": 95,
            "evidenceCount": 3,
            "productScore": 70,
            "details": f"Database connections using {scan_meta['orm']} with driver support for {', '.join(scan_meta['databases'])}.",
            "evidence": scan_meta["configuration"][:3],
            "assumptions": ["Relies on relational mapping", "Connection pooling configured"],
            "productDna": {
                "technicalReadiness": 75,
                "businessValue": 60,
                "reusability": 80,
                "maintainability": 70,
                "security": 80,
                "scalability": 75,
                "extractionEffort": 60,
                "marketOpportunity": 50,
                "confidence": 85,
                "recommendedProduct": "Internal Platform SDK"
            },
            "decisions": {
                "whatIsThis": f"Database access client wrapper for {scan_meta['orm']}.",
                "canBecomeProduct": "Yes",
                "shouldBecomeProduct": "No",
                "why": "It serves as internal plumbing. Market opportunity is low since open source ORMs are widespread.",
                "bestProductForm": "SDK",
                "risks": ["SQL Injection risks", "Performance overheads"],
                "nextSteps": [
                    {"title": "Audit connection pooling parameters", "timeline": "Day 1-2"},
                    {"title": "Document schema migration pipeline", "timeline": "Day 3-4"}
                ]
            }
        })
        
    # Default fallback capability if none discovered
    if not capabilities:
        capabilities.append({
            "name": "Core Application Service",
            "confidence": 80,
            "evidenceCount": 1,
            "productScore": 50,
            "details": "Discovered default modular codebase routing components.",
            "evidence": ["main entrypoint file"],
            "assumptions": ["Runs as standalone server"],
            "productDna": {
                "technicalReadiness": 60,
                "businessValue": 50,
                "reusability": 50,
                "maintainability": 60,
                "security": 60,
                "scalability": 60,
                "extractionEffort": 80,
                "marketOpportunity": 40,
                "confidence": 70,
                "recommendedProduct": "Microservice"
            },
            "decisions": {
                "whatIsThis": "Core business logic orchestrator.",
                "canBecomeProduct": "No",
                "shouldBecomeProduct": "No",
                "why": "Tightly coupled to custom business features. Extraction effort exceeds benefits.",
                "bestProductForm": "Internal Platform",
                "risks": ["Monolithic dependency chains"],
                "nextSteps": [
                    {"title": "Map dependencies and refactor modular structures", "timeline": "Week 1-2"}
                ]
            }
        })
        
    return {
        "repositorySummary": {
            "repo_name": repo_name,
            "total_files": scan_meta["total_files"],
            "total_loc": scan_meta["total_loc"],
            "languages": scan_meta["languages"],
            "frameworks": scan_meta["frameworks"],
            "dependencies": scan_meta.get("dependencies", {}),
            "databases": scan_meta["databases"],
            "orm": scan_meta["orm"],
            "services_count": len(scan_meta["services"]),
            "middleware_count": len(scan_meta["middleware"]),
            "has_docker": scan_meta["docker"]["has_dockerfile"],
            "has_cicd": scan_meta["cicd"]["has_github_actions"],
            "tests_count": len(scan_meta["tests"])
        },
        "capabilities": capabilities,
        "executiveReport": f"""# Executive Software Intelligence Report
## Repository Summary
- **Project Name**: {repo_name}
- **Lines of Code (LOC)**: {scan_meta['total_loc']}
- **Tech Stack**: {', '.join(scan_meta['frameworks'])}

## Discovered Opportunities
The scan successfully detected {len(capabilities)} modular components. The top recommendation is to extract **{capabilities[0]['name']}** into a standalone **{capabilities[0]['productDna']['recommendedProduct']}**.
""",
        "raw_scan": scan_meta
    }

# Mapping utility to support existing CreatorVerse frontend compatibility
def map_saif_to_creatorverse(saif: dict) -> dict:
    summary = saif["repositorySummary"]
    caps = saif["capabilities"]
    
    # Calculate averages
    avg_tech_readiness = int(sum(c.get("productDna", {}).get("technicalReadiness", 80) for c in caps) / len(caps)) if caps else 80
    avg_biz_value = int(sum(c.get("productDna", {}).get("businessValue", 80) for c in caps) / len(caps)) if caps else 80
    avg_reusability = int(sum(c.get("productDna", {}).get("reusability", 80) for c in caps) / len(caps)) if caps else 80
    avg_maintainability = int(sum(c.get("productDna", {}).get("maintainability", 80) for c in caps) / len(caps)) if caps else 80
    avg_security = int(sum(c.get("productDna", {}).get("security", 80) for c in caps) / len(caps)) if caps else 80
    avg_market_op = int(sum(c.get("productDna", {}).get("marketOpportunity", 80) for c in caps) / len(caps)) if caps else 80
    avg_product_score = int(sum(c.get("productScore", c.get("productDna", {}).get("technicalReadiness", 80)) for c in caps) / len(caps)) if caps else 80
    avg_confidence = int(sum(c.get("confidence", 80) for c in caps) / len(caps)) if caps else 80
    
    # Primary capability
    primary_cap = caps[0] if caps else None
    primary_name = primary_cap["name"] if primary_cap else "Core Codebase"
    
    # Map Creator Profile
    creator = {
        "name": summary["repo_name"],
        "niche": f"{', '.join(summary['frameworks'])} Stack",
        "contentStyle": "Modular Architecture" if summary["middleware_count"] > 1 else "Simple Monolithic Layout",
        "expertise": f"{', '.join(summary['languages'].keys())} Developer Profile",
        "personality": "Highly Structured Code" if summary["tests_count"] > 0 else "Rapid Prototyping Code",
        "audienceType": f"Developers using {', '.join(summary['databases'])}",
        "followers": summary["total_loc"], # lines of code
        "monthlyRevenue": summary["total_files"] * 500, # complexity metric
        "engagementRate": round(avg_maintainability / 10.0, 1),
        "growthScore": avg_product_score,
        "creatorScore": avg_tech_readiness,
        "consistencyScore": avg_reusability,
        "engagementScore": avg_maintainability,
        "audienceQualityScore": avg_security,
        "monetizationPotentialScore": avg_biz_value
    }
    
    # Map Insights
    insight_list = []
    for c in caps[:3]:
        score_val = c.get("productScore", c.get("productDna", {}).get("technicalReadiness", 80))
        rec_prod = c.get("productDna", {}).get("recommendedProduct", "microservice")
        insight_list.append(f"Detected capability: '{c['name']}' with {rec_prod} potential (Score: {score_val}/100).")
    if summary["has_docker"]:
        insight_list.append("Docker configuration is active, facilitating microservice isolation.")
    else:
        insight_list.append("No Dockerfile detected. Containerization recommended for modular microservices.")
        
    insight = {
        "title": "Software Asset Intelligence Discovery",
        "recommendation": f"We recommend transforming {primary_name} into {primary_cap.get('productDna', {}).get('recommendedProduct', 'a microservice') if primary_cap else 'a microservice'}.",
        "insightsList": insight_list
    }
    
    # Map Audience Personas -> Discovered Capabilities (Top 4)
    audience = []
    for i, c in enumerate(caps[:4]):
        # fill personas
        goals = c.get("evidence", [])
        pain_points = c.get("assumptions", [])
        rec_types = [step["title"] for step in c.get("decisions", {}).get("nextSteps", [])]
        audience.append({
            "name": c["name"],
            "value": int(100 / min(len(caps), 4)) if caps else 100,
            "goals": goals,
            "painPoints": pain_points,
            "recommendedTypes": rec_types
        })
        
    # Map Scenarios -> Multi-agent Simulations
    scenarios = []
    for c in caps[:3]:
        dna = c.get("productDna", {})
        scenarios.append({
            "action": f"Extract {c['name']}",
            "bestRevenue": f"${dna.get('marketOpportunity', 80) * 500}/mo",
            "bestGrowth": f"+{dna.get('reusability', 80)}%",
            "bestProbability": dna.get("confidence", 80),
            "expectedRevenue": f"${int(dna.get('marketOpportunity', 80) * 250)}/mo",
            "expectedGrowth": f"+{int(dna.get('reusability', 80) * 0.6)}%",
            "expectedProbability": int(dna.get("confidence", 80) * 0.8),
            "worstRevenue": f"${int(dna.get('marketOpportunity', 80) * 50)}/mo",
            "worstGrowth": f"+{int(dna.get('reusability', 80) * 0.2)}%",
            "worstProbability": int(dna.get("confidence", 80) * 0.4),
            "audienceReaction": f"Can become product: {c.get('decisions', {}).get('canBecomeProduct', 'Yes')}. {c.get('decisions', {}).get('why', '')} Risks: {', '.join(c.get('decisions', {}).get('risks', []))}"
        })
        
    # Map Opportunities -> Capabilities opportunities
    opportunities = []
    for i, c in enumerate(caps):
        dna = c.get("productDna", {})
        opportunities.append({
            "id": f"saif_opp_{i}",
            "title": f"{c['name']} Extraction",
            "description": c.get("details", c.get("decisions", {}).get("whatIsThis", "")),
            "demandScore": c.get("productScore", dna.get("technicalReadiness", 80)),
            "type": "product" if "Service" in dna.get("recommendedProduct", "microservice") else "community",
            "revenuePotential": "High" if dna.get("businessValue", 80) >= 80 else "Medium" if dna.get("businessValue", 80) >= 50 else "Low",
            "competitionLevel": "High" if dna.get("extractionEffort", 50) >= 70 else "Medium" if dna.get("extractionEffort", 50) >= 40 else "Low"
        })
        
    # Map Brand Oracle -> Comparative code analysis
    expansion = [c["name"] for c in caps]
    brand = {
        "brandHealthScore": avg_maintainability,
        "positioning": f"Codebase for {summary['repo_name']} structured in {', '.join(summary['frameworks'])}.",
        "nicheAuthority": avg_tech_readiness,
        "trustScore": avg_security,
        "brandPersonality": "Modular Microservice Oriented",
        "expansionOpportunities": expansion,
        "competitorComparison": [
            {"metric": "Technical Readiness", "creator": f"{avg_tech_readiness}", "competitorA": "65", "competitorB": "72"},
            {"metric": "Security Assurance", "creator": f"{avg_security}", "competitorA": "70", "competitorB": "85"},
            {"metric": "Reusability Rating", "creator": f"{avg_reusability}", "competitorA": "55", "competitorB": "68"}
        ]
    }
    
    # Map Analytics -> Repo stats timeline (files & LOC histories)
    langs_list = [{"month": lang, "followers": loc, "growth": int(loc * 0.1)} for lang, loc in summary["languages"].items()]
    # Mocking timelines for graphs
    followers_history = [
        {"month": "Languages", "followers": summary["total_loc"], "growth": summary["total_files"]}
    ]
    for lang, loc in summary["languages"].items():
        followers_history.append({"month": lang[:3], "followers": loc, "growth": int(loc/100)})
        
    engagement_history = []
    for i, f in enumerate(saif.get("raw_scan", {}).get("file_summaries", [])[:6]):
        engagement_history.append({
            "month": f["file"].split("/")[-1][:6],
            "rate": round(f["loc"] / 100.0, 2),
            "likes": len(f.get("functions", [])),
            "comments": len(f.get("classes", []))
        })
        
    content_history = {
        "top": [
            {"title": f["file"], "views": f["loc"], "engagement": len(f.get("functions", [])), "revenue": len(f.get("imports", [])) * 10.0}
            for f in saif.get("raw_scan", {}).get("file_summaries", [])[:3]
        ],
        "worst": [
            {"title": f["file"], "views": f["loc"], "engagement": len(f.get("functions", [])), "retention": 10}
            for f in saif.get("raw_scan", {}).get("file_summaries", [])[-3:]
        ]
    }
    
    analytics = {
        "followersHistory": followers_history,
        "engagementHistory": engagement_history,
        "contentHistory": content_history,
        "advancedHistory": {
            "retention": [
                {"segment": "Total Files", "retention": summary["total_files"]},
                {"segment": "Total LOC", "retention": summary["total_loc"]},
                {"segment": "APIs Found", "retention": len(saif.get("raw_scan", {}).get("apis", []))},
                {"segment": "Services Found", "retention": summary["services_count"]}
            ],
            "bestPostingTime": [
                {"day": "Frameworks", "time": ", ".join(summary["frameworks"]), "score": 90},
                {"day": "Databases", "time": ", ".join(summary["databases"]), "score": 85},
                {"day": "ORM", "time": summary["orm"], "score": 80}
            ],
            "audienceQualityScore": avg_security,
            "revenueForecast": {
                "ads": summary["total_files"] * 10,
                "sponsorships": summary["total_loc"] * 0.5,
                "affiliate": len(saif.get("raw_scan", {}).get("apis", [])) * 50,
                "courses": avg_biz_value * 100,
                "newsletter": avg_product_score * 50,
                "monthlyForecast": [
                    { "month": "Jan", "predictedRevenue": summary["total_loc"] * 0.1 },
                    { "month": "Feb", "predictedRevenue": summary["total_loc"] * 0.12 },
                    { "month": "Mar", "predictedRevenue": summary["total_loc"] * 0.15 },
                    { "month": "Apr", "predictedRevenue": summary["total_loc"] * 0.18 },
                    { "month": "May", "predictedRevenue": summary["total_loc"] * 0.2 },
                    { "month": "Jun", "predictedRevenue": summary["total_loc"] * 0.25 }
                ],
                "annualForecast": summary["total_loc"] * 2.0,
                "revenueGrowthGraph": [
                    { "month": "Jan", "revenue": summary["total_loc"] * 0.1 },
                    { "month": "Feb", "revenue": summary["total_loc"] * 0.12 },
                    { "month": "Mar", "revenue": summary["total_loc"] * 0.15 },
                    { "month": "Apr", "revenue": summary["total_loc"] * 0.18 },
                    { "month": "May", "revenue": summary["total_loc"] * 0.2 },
                    { "month": "Jun", "revenue": summary["total_loc"] * 0.25 }
                ]
            }
        }
    }
    
    return {
        "creator": creator,
        "insight": insight,
        "audience": audience,
        "scenarios": scenarios,
        "opportunities": opportunities,
        "brandOracle": brand,
        "analytics": analytics
    }
