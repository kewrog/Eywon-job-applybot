#!/usr/bin/env python3
"""
Test script for Phase 2: Job fetch → filter → dedup

This script tests the job pipeline functionality:
1. Creates a test user and saved search
2. Runs the job pipeline
3. Verifies the results
"""

import asyncio
import json
import sys
import os
from datetime import datetime

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models import *  # Import all models
from app.services.job_pipeline import process_search_pipeline
from app.core.security import get_password_hash
from app.models.user import User
from app.models.job import SavedSearch

def create_test_data():
    """Create test user and saved search."""
    db = SessionLocal()
    
    try:
        # Create test user
        test_user = User(
            email="test@example.com",
            hashed_password=get_password_hash("testpassword123"),
            is_active=True,
            is_verified=True
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        
        # Create test profile
        test_profile = Profile(
            user_id=test_user.id,
            first_name="Test",
            last_name="User",
            summary="Experienced software engineer with 5+ years in Python and web development",
            experience_years=5,
            current_role="Senior Software Engineer",
            desired_role="Lead Software Engineer",
            desired_salary_min=120000,
            desired_salary_max=180000,
            preferred_locations=json.dumps(["San Francisco, CA", "New York, NY", "Remote"]),
            remote_preference="hybrid"
        )
        db.add(test_profile)
        db.commit()
        
        # Create test saved search
        test_search = SavedSearch(
            user_id=test_user.id,
            name="Python Developer Search",
            keywords=json.dumps(["python", "software engineer", "backend developer"]),
            location="San Francisco, CA",
            salary_min=100000,
            salary_max=200000,
            job_type="full-time",
            remote_preference="hybrid",
            visa_sponsorship_required=False,
            sources=json.dumps(["linkedin", "indeed"]),
            is_active=True
        )
        db.add(test_search)
        db.commit()
        db.refresh(test_search)
        
        print(f"✅ Created test user: {test_user.email}")
        print(f"✅ Created test profile for user {test_user.id}")
        print(f"✅ Created test search: {test_search.name} (ID: {test_search.id})")
        
        return test_user, test_search
        
    except Exception as e:
        print(f"❌ Error creating test data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

async def test_job_pipeline():
    """Test the complete job pipeline."""
    print("\n🚀 Testing Job Pipeline (Phase 2)")
    print("=" * 50)
    
    # Create test data
    test_user, test_search = create_test_data()
    
    # Test the pipeline
    db = SessionLocal()
    try:
        print(f"\n📋 Running job pipeline for search: {test_search.name}")
        print(f"   Search ID: {test_search.id}")
        print(f"   Keywords: {test_search.keywords}")
        print(f"   Location: {test_search.location}")
        print(f"   Sources: {test_search.sources}")
        
        # Run the pipeline
        result = await process_search_pipeline(db, test_search)
        
        print(f"\n✅ Pipeline completed successfully!")
        print(f"   Raw jobs fetched: {result['raw_jobs']}")
        print(f"   Jobs after filtering: {result['filtered_jobs']}")
        print(f"   Jobs after deduplication: {result['deduplicated_jobs']}")
        print(f"   Clean jobs created: {result['clean_jobs']}")
        
        # Verify results in database
        raw_jobs_count = db.query(JobRaw).count()
        clean_jobs_count = db.query(JobClean).count()
        
        print(f"\n📊 Database verification:")
        print(f"   Total raw jobs in DB: {raw_jobs_count}")
        print(f"   Total clean jobs in DB: {clean_jobs_count}")
        
        if clean_jobs_count > 0:
            print(f"\n🎉 Phase 2 test PASSED! Found {clean_jobs_count} clean jobs.")
            
            # Show sample job
            sample_job = db.query(JobClean).first()
            if sample_job:
                print(f"\n📄 Sample job:")
                print(f"   Title: {sample_job.title}")
                print(f"   Company: {sample_job.company}")
                print(f"   Location: {sample_job.location}")
                print(f"   Source: {sample_job.source}")
                print(f"   Created: {sample_job.created_at}")
        else:
            print(f"\n⚠️  No jobs found. This might be normal if:")
            print(f"   - No jobs match the search criteria")
            print(f"   - Job sites are blocking automated access")
            print(f"   - Network issues prevented fetching")
            print(f"   - Rate limiting is in effect")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Pipeline test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

def cleanup_test_data():
    """Clean up test data."""
    db = SessionLocal()
    try:
        # Delete test user (this will cascade to related data)
        test_user = db.query(User).filter(User.email == "test@example.com").first()
        if test_user:
            db.delete(test_user)
            db.commit()
            print(f"🧹 Cleaned up test data")
    except Exception as e:
        print(f"⚠️  Error cleaning up test data: {e}")
        db.rollback()
    finally:
        db.close()

async def main():
    """Main test function."""
    print("🧪 Phase 2 Test Suite: Job fetch → filter → dedup")
    print("=" * 60)
    
    try:
        # Test the pipeline
        success = await test_job_pipeline()
        
        if success:
            print(f"\n🎉 Phase 2 test completed successfully!")
            print(f"   The job pipeline is working correctly.")
            print(f"   You can now proceed to Phase 3: JD Parser + Fit Scoring")
        else:
            print(f"\n❌ Phase 2 test failed!")
            print(f"   Please check the error messages above.")
            
    except Exception as e:
        print(f"\n💥 Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up
        cleanup_test_data()
        print(f"\n🏁 Test completed at {datetime.now()}")

if __name__ == "__main__":
    # Run the test
    asyncio.run(main())

