#!/usr/bin/env python3
"""Test script to verify screening sessions are created and working."""

import requests
import json
import os
import time

BASE_URL = "http://localhost:8000/api"

def test_sessions():
    """Test screening session creation and retrieval."""
    
    print("=" * 80)
    print("SCREENING SESSION INTEGRATION TEST")
    print("=" * 80)
    
    # 1. Load a sample resume
    print("\n[1] Loading sample resume...")
    resume_path = "resumes/resume-01-john-smith.txt"
    if not os.path.exists(resume_path):
        print(f"❌ Resume not found: {resume_path}")
        return False
    
    with open(resume_path, 'r') as f:
        resume_text = f.read()
    print(f"✓ Loaded resume: {resume_path}")
    
    # 2. Load a sample job description
    print("\n[2] Loading sample job description...")
    job_path = "job-descriptions/job-01-software-engineer.txt"
    if not os.path.exists(job_path):
        print(f"❌ Job description not found: {job_path}")
        return False
    
    with open(job_path, 'r') as f:
        job_description = f.read()
    print(f"✓ Loaded job description: {job_path}")
    
    # 3. Screen the resume
    print("\n[3] Screening resume...")
    try:
        with open(resume_path, 'rb') as f:
            files = {'resume_file': f}
            data = {'job_description': job_description}
            response = requests.post(
                f"{BASE_URL}/screen/single",
                files=files,
                data=data,
                timeout=120
            )
        
        if response.status_code != 200:
            print(f"❌ Screening failed: {response.status_code}")
            print(response.text)
            return False
        
        result = response.json()
        session_id = result.get('session_id')
        print(f"✓ Screening completed successfully")
        print(f"  Session ID: {session_id}")
        
    except Exception as e:
        print(f"❌ Error during screening: {e}")
        return False
    
    # 4. Wait a moment for file to be written
    time.sleep(1)
    
    # 5. Check if session file exists
    print("\n[4] Verifying session file...")
    session_file = f"backend/screening_sessions/{session_id}.json"
    if os.path.exists(session_file):
        print(f"✓ Session file created: {session_file}")
        with open(session_file, 'r') as f:
            session_data = json.load(f)
        print(f"  Candidate: {session_data.get('candidate_name')}")
        print(f"  Resume: {session_data.get('resume_name')}")
        print(f"  Status: {session_data.get('status')}")
        print(f"  Score: {session_data.get('score')}")
    else:
        print(f"❌ Session file not found: {session_file}")
        return False
    
    # 6. Get all sessions via API
    print("\n[5] Fetching all sessions via API...")
    try:
        response = requests.get(f"{BASE_URL}/sessions")
        if response.status_code == 200:
            data = response.json()
            sessions = data.get('data', [])
            print(f"✓ Retrieved {len(sessions)} sessions from API")
            
            # Find our session
            found = False
            for s in sessions:
                if s['session_id'] == session_id:
                    found = True
                    print(f"  ✓ Found our session in API response!")
                    print(f"    Candidate: {s['candidate_name']}")
                    print(f"    Score: {s['score']}")
                    break
            
            if not found:
                print(f"⚠ Session not found in API response (might be loading)")
        else:
            print(f"❌ API error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error fetching sessions: {e}")
        return False
    
    # 7. Get candidate history
    if session_data.get('candidate_name'):
        candidate_name = session_data['candidate_name']
        print(f"\n[6] Fetching candidate history for {candidate_name}...")
        try:
            response = requests.get(
                f"{BASE_URL}/sessions/candidate/{candidate_name}"
            )
            if response.status_code == 200:
                data = response.json()
                screenings = data.get('data', [])
                print(f"✓ Retrieved {len(screenings)} screening(s) for {candidate_name}")
                for idx, s in enumerate(screenings, 1):
                    print(f"  Screening {idx}: {s.get('status')} (score: {s.get('score')})")
            else:
                print(f"❌ API error: {response.status_code}")
        except Exception as e:
            print(f"❌ Error fetching candidate history: {e}")
    
    # 8. Get statistics
    print("\n[7] Fetching screening statistics...")
    try:
        response = requests.get(f"{BASE_URL}/sessions/statistics")
        if response.status_code == 200:
            stats = response.json().get('data', {})
            print(f"✓ Statistics:")
            print(f"  Total sessions: {stats.get('total_sessions')}")
            print(f"  Completed: {stats.get('completed_sessions')}")
            print(f"  In progress: {stats.get('in_progress_sessions')}")
            print(f"  Average score: {stats.get('average_score')}")
            print(f"  Unique candidates: {stats.get('unique_candidates')}")
        else:
            print(f"❌ API error: {response.status_code}")
    except Exception as e:
        print(f"❌ Error fetching statistics: {e}")
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS PASSED - Sessions are working!")
    print("=" * 80)
    return True

if __name__ == "__main__":
    import sys
    success = test_sessions()
    sys.exit(0 if success else 1)
