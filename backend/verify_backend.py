import os
import sys
import json
from sqlalchemy.orm import Session

# Add current path to import local modules
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from database import init_db, SessionLocal, User, CreatorProfile, RepositoryIntelligence, SoftwareCapability
from main import seed_mock_data_if_empty
from utils.scanner import scan_repository

def verify():
    print("=== Verification Script Started ===")
    
    # Initialize DB (create missing tables)
    init_db()
    
    # 1. Test database connection & querying seeded data
    db = SessionLocal()
    seed_mock_data_if_empty(db)
    try:
        user = db.query(User).first()
        profile = db.query(CreatorProfile).first()
        repo_intel = db.query(RepositoryIntelligence).first()
        caps = db.query(SoftwareCapability).all()
        
        print(f"Database User found: {user.name if user else 'None'}")
        print(f"Creator Profile Name: {profile.name if profile else 'None'}")
        print(f"Repository Intelligence Name: {repo_intel.repoName if repo_intel else 'None'}")
        print(f"Capabilities Count: {len(caps)}")
        
        for c in caps:
            print(f" - Capability: {c.name} (Confidence: {c.confidence}%, DNA product: {json.loads(c.productDna).get('recommendedProduct')})")
            
        assert user is not None, "Error: User is not seeded"
        assert profile is not None, "Error: CreatorProfile is not seeded"
        assert repo_intel is not None, "Error: RepositoryIntelligence is not seeded"
        assert len(caps) > 0, "Error: Capabilities are not seeded"
        print("-> Step 1: Database Seed Verification PASSED.")
    except Exception as e:
        print(f"Database check failed: {e}")
        sys.exit(1)
    finally:
        db.close()
        
    # 2. Test repository scanner locally on backend folder
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        print(f"Scanning local backend directory: {current_dir}...")
        meta = scan_repository(current_dir)
        
        print(f"Detected Languages: {meta['languages']}")
        print(f"Frameworks Found: {meta['frameworks']}")
        print(f"Databases Found: {meta['databases']}")
        print(f"ORM detected: {meta['orm']}")
        print(f"Files count: {meta['total_files']}, LOC: {meta['total_loc']}")
        print(f"APIs detected count: {len(meta['apis'])}")
        
        assert meta['total_files'] > 0, "Error: Scanner found no files"
        assert "FastAPI" in meta['frameworks'] or len(meta['frameworks']) > 0, "Error: Framework not found"
        print("-> Step 2: Codebase Static Scanner Verification PASSED.")
    except Exception as e:
        print(f"Repository scanning check failed: {e}")
        sys.exit(1)
        
    print("=== Verification Complete: ALL TESTS PASSED! ===")

if __name__ == "__main__":
    verify()
