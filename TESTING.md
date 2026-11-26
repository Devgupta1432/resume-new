# Testing and Validation Guide

This guide explains how to test and validate the Agentic AI Resume Screening Platform.

## Prerequisites

- Both backend and frontend are running
- Sample files are available:
  - `sample-resume.txt`
  - `sample-job-description.txt`

## 1. Backend API Testing

### 1.1 Health Check

```bash
curl http://127.0.0.1:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "llm_provider": "openai_compatible",
  "model": "claude-sonnet-4-5-20250929",
  "api_running": true
}
```

### 1.2 Get Agents Information

```bash
curl http://127.0.0.1:8000/api/agents
```

Expected response:
```json
{
  "success": true,
  "total_agents": 5,
  "data": [
    {
      "id": "orchestrator-agent",
      "name": "Orchestrator Agent",
      "description": "Coordinates all agents in the screening workflow",
      "role": "Orchestrate multi-agent workflow"
    },
    ...
  ]
}
```

### 1.3 Get Memory

```bash
curl http://127.0.0.1:8000/api/memory/short_term
```

Expected response:
```json
{
  "success": true,
  "memory_type": "short_term",
  "total_entries": 0,
  "data": []
}
```

### 1.4 Test API Documentation

Navigate to: `http://127.0.0.1:8000/docs`

This shows the interactive API documentation with all endpoints and their schemas.

## 2. Frontend Testing

### 2.1 Dashboard Page

1. Navigate to `http://localhost:5173`
2. Verify you see:
   - Navigation bar with platform title
   - Sidebar with menu items
   - Dashboard stats (all should be 0 initially)
   - Welcome message

### 2.2 Resume Screening Page

1. Click "Resume Screening" in sidebar
2. Verify form elements:
   - Mode selection (Single/Batch)
   - File upload input
   - Job description textarea
   - Submit button

3. Test with sample data:
   - Select single resume mode
   - Upload `sample-resume.txt`
   - Copy content from `sample-job-description.txt` into textarea
   - Click "Start Screening"

### 2.3 Memory Management Page

1. Click "Memory Management" in sidebar
2. Verify memory type buttons:
   - Short-Term Memory
   - Semantic Memory
   - Episodic Memory
   - Taxonomic Memory
   - Procedural Memory

3. Click each type to view entries
4. Test search functionality
5. Test activity logs view
6. Test clear all memory button

### 2.4 AI Agents Page

1. Click "AI Agents" in sidebar
2. Verify all 5 agents are displayed:
   - Orchestrator Agent
   - Job Analysis Agent
   - Resume Parsing Agent
   - Screening Agent
   - Evaluation Agent

## 3. End-to-End Workflow Testing

### Complete Screening Workflow

1. **Prepare Test Data**
   - Have `sample-resume.txt` and `sample-job-description.txt` ready

2. **Start Screening**
   - Go to "Resume Screening" page
   - Select "Single Resume" mode
   - Upload the resume file
   - Paste job description
   - Click "Start Screening"

3. **Monitor Progress**
   - Watch for loading indicator
   - Verify no errors appear

4. **Verify Results**
   - Check that results appear with:
     - Candidate name
     - Overall score (0-100)
     - Recommendation (strong_match/good_match/weak_match/no_match)
     - Matched skills list
     - Missing skills list
     - Strengths
     - Weaknesses

5. **Check Memory**
   - Go to "Memory Management"
   - View episodic memory (should contain workflow records)
   - View semantic memory (should contain job analysis)
   - View taxonomic memory (should contain skills taxonomy)

6. **Monitor Activity Logs**
   - In Memory Management, click "Show Activity Log"
   - Verify logs show all agent executions and memory operations

## 4. Batch Screening Testing

1. Go to "Resume Screening"
2. Select "Batch Screening" mode
3. Create 2-3 sample resume variations:
   - Modify `sample-resume.txt` slightly for each
   - Save as different files
4. Upload all files
5. Add job description
6. Click "Start Screening"
7. Verify results show all candidates with their scores

## 5. Memory System Testing

### Short-Term Memory
- Should store immediate context from current screening
- Entries should be most recent first
- Should show workflow initiation records

### Semantic Memory
- Should contain job analysis data
- Should include required and preferred skills
- Keywords should be searchable

### Episodic Memory
- Should record each screening event
- Should show candidate names
- Should have agent execution records

### Taxonomic Memory
- Should contain skill categorizations
- Should show candidate skill taxonomy

### Procedural Memory
- Should contain evaluation processes
- Should show methodologies used

## 6. API Testing with cURL

### Single Resume Screening

```bash
# Create sample files
# Then use this to test

curl -X POST "http://127.0.0.1:8000/api/screen/single" \
  -F "resume_file=@sample-resume.txt" \
  -F "job_description=Senior Full Stack Engineer with 5+ years experience..."
```

### Get Memory Activity Logs

```bash
curl "http://127.0.0.1:8000/api/memory/activity/logs?limit=50"
```

### Search Memory

```bash
curl "http://127.0.0.1:8000/api/memory/semantic/search?query=python"
```

## 7. Error Handling Testing

### Test Missing Job Description
1. Upload a resume
2. Leave job description empty
3. Click submit
4. Verify error message appears

### Test Unsupported File Format
1. Try uploading a .docx file
2. Verify error message: "Unsupported file format"

### Test Invalid Memory Type
```bash
curl "http://127.0.0.1:8000/api/memory/invalid_type"
```
Should return 400 error

### Test API Offline
1. Stop the backend server
2. Try screening in frontend
3. Verify error message appears

## 8. Performance Testing

### Single Screening Performance
- Measure time from upload to results display
- Expected: 15-30 seconds (depending on LLM response time)

### Batch Screening Performance
- Measure time for 3-5 resumes
- Verify system handles concurrent processing

### Memory Performance
- Load all entries from largest memory (episodic)
- Verify UI remains responsive
- Search should be fast (<1 second)

## 9. Data Validation

### Resume Parsing
- Verify extracted fields:
  - Name: Correct candidate name
  - Email: Valid email format
  - Phone: Valid phone format
  - Skills: All skills listed
  - Experience: Years calculated correctly

### Job Analysis
- Verify extracted requirements:
  - Required skills: All listed
  - Preferred skills: All listed
  - Experience level: Correctly identified
  - Years required: Correct number

### Screening Results
- Verify calculation accuracy:
  - Score range: 0-100
  - Match percentage: Reasonable
  - Skill matching: Correct identification

## 10. Integration Testing

### Frontend-Backend Integration
1. All API calls should succeed
2. Data should flow correctly through the pipeline
3. No CORS errors should appear
4. Responses should match expected schemas

### Agent Coordination
1. All agents should execute in correct order
2. Each agent should receive correct input
3. Memory should be updated after each agent
4. Final results should synthesize all agent outputs

## Troubleshooting

### No results after screening
- Check backend logs for errors
- Verify LLM API key is correct
- Check API quota and rate limits

### Memory not updating
- Verify backend is running
- Check that agents are executing successfully
- Review activity logs for errors

### Frontend styling issues
- Clear browser cache
- Restart dev server: `npm run dev`
- Verify Tailwind CSS is compiled

### API connection errors
- Verify backend URL in `services/api.js`
- Check CORS configuration in backend
- Verify backend is accessible

## Success Criteria

A successful deployment should:
✓ Backend health check passes
✓ All 5 agents display correctly
✓ Single resume screening works
✓ Batch screening works
✓ All memory types store data
✓ Activity logs record events
✓ Search functionality works
✓ No console errors
✓ No network errors
✓ Responsive UI on all screen sizes
