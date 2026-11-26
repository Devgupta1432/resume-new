# Backend Implementation Guide - Live Flow Support

## Required API Endpoints

The Live Flow feature requires your backend to implement these two endpoints:

### 1. Screening Status Endpoint

**Endpoint:** `GET /api/screening/status/{sessionId}`

**Purpose:** Returns current progress of an active screening session

**Response Format:**
```json
{
  "current_stage": 0,
  "stage_name": "Input",
  "completed": false,
  "progress_percent": 12,
  "results": null,
  "memory_operations": [
    {
      "type": "store",
      "category": "resume_data",
      "timestamp": "2024-11-26T10:30:45Z",
      "data": { ... }
    }
  ]
}
```

**Response Fields:**

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `current_stage` | Integer | Current stage index (0-7) | `2` |
| `stage_name` | String | Name of current stage | `"Job Analyzer"` |
| `completed` | Boolean | Whether screening is done | `false` |
| `progress_percent` | Float | Overall progress (0-100) | `50.5` |
| `results` | Object/null | Final results when completed | `null` or `{...}` |
| `memory_operations` | Array | Memory write/read operations | `[...]` |

**Stage Mapping:**
```
0 = Input
1 = Resume Parser
2 = Job Analyzer
3 = Skill Mapper
4 = Screening
5 = Evaluation
6 = Recommendation
7 = Results
```

**Example Implementation (Python/Flask):**

```python
from flask import Flask, jsonify
from datetime import datetime

@app.route('/api/screening/status/<session_id>', methods=['GET'])
def get_screening_status(session_id):
    # Fetch screening session from database
    session = ScreeningSession.query.filter_by(id=session_id).first()
    
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    # Calculate current stage and progress
    current_stage = session.get_current_stage()
    total_duration = sum(stage['duration'] for stage in STAGES)
    elapsed = (datetime.now() - session.start_time).total_seconds()
    progress = min((elapsed / total_duration) * 100, 100)
    
    return jsonify({
        "current_stage": current_stage,
        "stage_name": STAGES[current_stage]['name'],
        "completed": session.status == "completed",
        "progress_percent": progress,
        "results": session.results if session.status == "completed" else None,
        "memory_operations": session.get_memory_operations()
    })
```

**Example Implementation (Node.js/Express):**

```javascript
app.get('/api/screening/status/:sessionId', async (req, res) => {
  const { sessionId } = req.params
  
  try {
    const session = await ScreeningSession.findById(sessionId)
    if (!session) {
      return res.status(404).json({ error: 'Session not found' })
    }
    
    const currentStage = session.getCurrentStage()
    const totalDuration = STAGES.reduce((sum, s) => sum + s.duration, 0)
    const elapsed = (Date.now() - session.startTime) / 1000
    const progress = Math.min((elapsed / totalDuration) * 100, 100)
    
    res.json({
      current_stage: currentStage,
      stage_name: STAGES[currentStage].name,
      completed: session.status === 'completed',
      progress_percent: progress,
      results: session.status === 'completed' ? session.results : null,
      memory_operations: session.getMemoryOperations()
    })
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})
```

### 2. Screening Start Endpoint

**Endpoint:** `POST /api/screening/start` (or existing endpoint that returns session_id)

**Purpose:** Initiates a new screening session

**Request Format:**
```json
{
  "resume_file": "<file object>",
  "job_description": "<string>"
}
```

**Response Format:**
```json
{
  "session_id": "sess_1234567890",
  "id": "sess_1234567890",
  "status": "processing",
  "created_at": "2024-11-26T10:30:00Z",
  "message": "Screening started successfully"
}
```

**Important:** Response must include either `session_id` or `id` field containing a unique session identifier.

---

## Integration Steps

### Step 1: Track Current Stage

Maintain a `current_stage` field in your screening session that updates as processing progresses:

```python
class ScreeningSession(db.Model):
    id = db.Column(db.String(50), primary_key=True)
    resume_file = db.Column(db.String(255))
    job_description = db.Column(db.Text)
    current_stage = db.Column(db.Integer, default=0)  # Add this
    status = db.Column(db.String(20), default='processing')
    start_time = db.Column(db.DateTime, default=datetime.now)
    end_time = db.Column(db.DateTime)
    results = db.Column(db.JSON)
```

### Step 2: Update Stage During Processing

As each stage completes, update the current_stage:

```python
def process_resume(session_id):
    session = ScreeningSession.query.get(session_id)
    
    # Stage 0: Input (already set)
    
    # Stage 1: Resume Parser
    session.current_stage = 1
    db.session.commit()
    resume_data = parse_resume(session.resume_file)
    
    # Stage 2: Job Analyzer
    session.current_stage = 2
    db.session.commit()
    job_data = analyze_job(session.job_description)
    
    # ... continue for all 8 stages ...
    
    # Stage 7: Results
    session.current_stage = 7
    session.results = final_results
    session.status = 'completed'
    db.session.commit()
```

### Step 3: Store Memory Operations

Log all memory operations (store/read) for transparency:

```python
class MemoryOperation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(50), db.ForeignKey('screening_session.id'))
    operation_type = db.Column(db.String(10))  # 'store' or 'read'
    category = db.Column(db.String(50))  # e.g., 'resume_data', 'job_data'
    timestamp = db.Column(db.DateTime, default=datetime.now)
    data = db.Column(db.JSON)
    stage = db.Column(db.Integer)

def log_memory_operation(session_id, op_type, category, data, stage):
    op = MemoryOperation(
        session_id=session_id,
        operation_type=op_type,
        category=category,
        data=data,
        stage=stage
    )
    db.session.add(op)
    db.session.commit()
```

### Step 4: Implement Status Endpoint

Create the status endpoint that returns current progress:

```python
@app.route('/api/screening/status/<session_id>', methods=['GET'])
def get_screening_status(session_id):
    session = ScreeningSession.query.get(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    operations = MemoryOperation.query.filter_by(session_id=session_id).all()
    
    return jsonify({
        "current_stage": session.current_stage,
        "stage_name": STAGES[session.current_stage]['name'],
        "completed": session.status == 'completed',
        "progress_percent": calculate_progress(session),
        "results": session.results if session.status == 'completed' else None,
        "memory_operations": [{
            "type": op.operation_type,
            "category": op.category,
            "timestamp": op.timestamp.isoformat(),
            "data": op.data
        } for op in operations]
    })
```

---

## Polling Behavior

The frontend polls the status endpoint:
- **Frequency:** Every 1 second
- **Timeout:** Requests should complete quickly (< 500ms)
- **Fallback:** Animation continues on network errors
- **Completion:** When `completed: true`, polling stops

**Optimize your endpoint to:**
- Use database indexes on `session_id`
- Cache results for < 1 second
- Return minimal data needed
- Avoid expensive calculations

---

## Testing

### Manual Test

1. **Start a screening:**
   ```bash
   curl -X POST http://localhost:5000/api/screening/start \
     -F "resume_file=@resume.pdf" \
     -F "job_description=Senior Engineer"
   ```

2. **Check status while processing:**
   ```bash
   curl http://localhost:5000/api/screening/status/sess_1234567890
   ```

3. **Expected response:**
   ```json
   {
     "current_stage": 2,
     "stage_name": "Job Analyzer",
     "completed": false,
     "progress_percent": 25.0,
     "results": null,
     "memory_operations": [...]
   }
   ```

### Load Testing

The status endpoint may receive frequent requests (up to 1 req/sec per active screening):

- Optimize database queries
- Use connection pooling
- Consider caching layer
- Monitor response times

---

## Common Issues & Solutions

### Issue 1: Frontend shows "No Active Screening"
**Cause:** Session ID not returned in start response
**Solution:** Ensure POST response includes `session_id` or `id` field

### Issue 2: Animation doesn't progress
**Cause:** `current_stage` not being updated
**Solution:** Increment `current_stage` as each processing stage completes

### Issue 3: Slow progress updates
**Cause:** Status endpoint taking too long
**Solution:** Optimize queries, add indexes, or implement caching

### Issue 4: Poll errors after completion
**Cause:** Session deleted before final status check
**Solution:** Keep completed sessions in database, only mark as archived after 1 hour

---

## Example Full Flow

```python
# 1. User submits screening
@app.route('/api/screening', methods=['POST'])
def start_screening():
    resume = request.files['resume']
    jd = request.form['job_description']
    
    # Create session
    session = ScreeningSession()
    session.id = generate_session_id()
    session.resume_file = save_file(resume)
    session.job_description = jd
    session.current_stage = 0
    db.session.add(session)
    db.session.commit()
    
    # Start background job
    process_screening.delay(session.id)
    
    return jsonify({
        "session_id": session.id,
        "status": "processing"
    })

# 2. Backend processes in background
@celery_app.task
def process_screening(session_id):
    session = ScreeningSession.query.get(session_id)
    
    try:
        # Stage 1
        session.current_stage = 1
        db.session.commit()
        resume_data = parse_resume(session.resume_file)
        log_memory_operation(session_id, 'store', 'resume_data', resume_data, 1)
        
        # Stage 2
        session.current_stage = 2
        db.session.commit()
        job_data = analyze_job(session.job_description)
        log_memory_operation(session_id, 'store', 'job_data', job_data, 2)
        
        # ... stages 3-7 ...
        
        # Completion
        session.current_stage = 7
        session.results = {
            "match_score": 85.5,
            "recommendation": "HIRE",
            "reasons": [...]
        }
        session.status = 'completed'
        session.end_time = datetime.now()
        db.session.commit()
        
    except Exception as e:
        session.status = 'failed'
        session.error = str(e)
        db.session.commit()

# 3. Frontend polls status every second
# GET /api/screening/status/{session_id}
# Response includes current_stage, allowing frontend to animate
```

---

## Checklist

- [ ] Database schema includes `current_stage` field
- [ ] All 8 stages update `current_stage` sequentially
- [ ] `GET /api/screening/status/{id}` endpoint implemented
- [ ] Response includes `current_stage`, `completed`, `progress_percent`
- [ ] Memory operations are logged
- [ ] Status endpoint returns within 500ms
- [ ] Session created response includes `session_id` or `id`
- [ ] Testing with curl/Postman confirms status updates
- [ ] Completed sessions remain in database for review
- [ ] Error handling for missing sessions

---

For questions or issues, refer to the main documentation: `LIVE_FLOW_INTEGRATION.md`
