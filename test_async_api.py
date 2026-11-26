#!/usr/bin/env python
"""Test the async screening API."""
import requests
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

# Files to upload
resume_path = Path("resumes/resume-01-john-smith.txt")
job_path = Path("job-descriptions/job-01-senior-fullstack.txt")

print("[*] Testing Async Screening API")
print("=" * 60)

# Read files
with open(resume_path) as f:
    resume_content = f.read()

with open(job_path) as f:
    job_content = f.read()

print(f"[+] Resume file: {resume_path.name}")
print(f"[+] Job description file: {job_path.name}")
print()

# Step 1: Submit screening request
print("[*] Step 1: Submitting screening request...")
start_time = time.time()

files = {
    'resume_file': (resume_path.name, open(resume_path, 'rb'), 'text/plain'),
}
data = {
    'job_description': job_content,
}

response = requests.post(f"{BASE_URL}/api/screen/single", files=files, data=data)
submission_time = time.time() - start_time

print(f"[+] Response time: {submission_time:.3f}s")
print(f"[+] Status code: {response.status_code}")

if response.status_code == 200:
    result = response.json()
    session_id = result.get('session_id')
    print(f"[+] Session ID: {session_id}")
    print(f"[+] Response status: {result.get('data', {}).get('status')}")
    print(f"[+] Message: {result.get('data', {}).get('message')}")
    print()
    
    # Step 2: Poll status
    print("[*] Step 2: Polling status every 2 seconds...")
    max_polls = 30  # Maximum 60 seconds
    poll_count = 0
    
    while poll_count < max_polls:
        time.sleep(2)
        poll_count += 1
        
        status_response = requests.get(f"{BASE_URL}/api/screening/status/{session_id}")
        if status_response.status_code == 200:
            status_data = status_response.json()
            stages = status_data.get('stages', [])
            current_stage = status_data.get('current_stage_index', -1)
            
            print(f"[Poll {poll_count}] Current stage: {current_stage + 1}/{len(stages)} - ", end="")
            if current_stage >= 0 and current_stage < len(stages):
                stage_name = stages[current_stage].get('name', 'Unknown')
                stage_status = stages[current_stage].get('status', 'pending')
                print(f"{stage_name} ({stage_status})")
            else:
                print("Processing...")
            
            # Check if screening is complete
            is_complete = status_data.get('completed', False)
            if is_complete:
                print(f"[+] Screening completed!")
                print(f"[+] Recommendation: {status_data.get('recommendation')}")
                break
        else:
            print(f"[!] Error checking status: {status_response.status_code}")
    
    if poll_count >= max_polls:
        print(f"[!] Screening did not complete within {max_polls * 2} seconds")
else:
    print(f"[-] Error: {response.text}")

print()
print("[*] Test complete!")
