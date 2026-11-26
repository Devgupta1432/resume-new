# Architecture Documentation

## System Overview

The Agentic AI Resume Screening Platform uses a multi-agent architecture with centralized memory management to intelligently screen and evaluate candidates.

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React + Vite)                 │
│  Dashboard | Screening | Agents | Memory | Analytics        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ HTTP/REST API
                     │
┌────────────────────▼────────────────────────────────────────┐
│                   FastAPI Backend                           │
├──────────────────────────────────────────────────────────────┤
│                  Orchestrator Agent                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Workflow Coordinator & State Manager                 │ │
│  └────────────────────────────────────────────────────────┘ │
├──────────────────────────────────────────────────────────────┤
│           Specialized Agent Network                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │Job Analysis  │→ │Resume Parser │→ │Screening Agent   │ │
│  │Agent         │  │Agent         │  │                  │ │
│  └──────────────┘  └──────────────┘  └──────────────────┘ │
│         ↓               ↓                   ↓               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          Evaluation Agent                            │  │
│  │  Synthesis & Final Scoring                           │  │
│  └──────────────────────────────────────────────────────┘  │
├──────────────────────────────────────────────────────────────┤
│            LLM Client (Claude Sonnet)                       │
│  OpenAI-compatible API Integration                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ LLM API Calls
                     ▼
        ┌──────────────────────────┐
        │  Capgemini Claude Sonnet │
        │   (Remote LLM Service)   │
        └──────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│          Centralized Memory Management System               │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ Short-Term     │  │ Semantic     │  │ Episodic     │    │
│  │ Memory         │  │ Memory       │  │ Memory       │    │
│  │                │  │              │  │              │    │
│  │ Max: 100       │  │ Max: 500     │  │ Max: 1000    │    │
│  └────────────────┘  └──────────────┘  └──────────────┘    │
│                                                              │
│  ┌────────────────┐  ┌──────────────┐                       │
│  │ Taxonomic      │  │ Procedural   │                       │
│  │ Memory         │  │ Memory       │                       │
│  │                │  │              │                       │
│  │ Max: 300       │  │ Max: 200     │                       │
│  └────────────────┘  └──────────────┘                       │
│                                                              │
│  Activity Log, Search, & Retrieval Functions                │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend Architecture

```javascript
App (React Router)
├── Navbar (Navigation & Branding)
├── Sidebar (Menu & Navigation)
└── Routes
    ├── Dashboard (Overview & Statistics)
    ├── ResumeScreening (Upload & Screening UI)
    ├── MemoryManagement (All Memory Types)
    ├── AgentsPage (Agent Information)
    ├── CandidatesPage (Future)
    └── SettingsPage (Future)

Services Layer
├── API Client (axios)
│   ├── screeningAPI.screenSingleResume()
│   ├── screeningAPI.screenBatchResumes()
│   ├── screeningAPI.getMemory()
│   ├── screeningAPI.searchMemory()
│   └── screeningAPI.getAgents()
└── Utils (helpers, formatters, etc.)
```

### Backend Architecture

```python
FastAPI Application
├── Health Check Endpoint
├── Screening Endpoints
│   ├── POST /api/screen/single
│   └── POST /api/screen/batch
├── Memory Endpoints
│   ├── GET /api/memory/{type}
│   ├── GET /api/memory/{type}/search
│   ├── GET /api/memory/activity/logs
│   └── DELETE /api/memory/clear
├── Agent Endpoints
│   └── GET /api/agents

Agent System
├── BaseAgent (Abstract Base Class)
│   ├── execute() - Main execution method
│   ├── _run() - Subclass implementation
│   ├── call_llm() - LLM interaction
│   └── call_llm_json() - Structured output
├── OrchestratorAgent
│   ├── Coordinates all agents
│   ├── Manages workflow state
│   └── screen_candidates()
├── JobAnalysisAgent
│   └── Extracts job requirements
├── ResumeParsingAgent
│   └── Extracts resume data
├── ScreeningAgent
│   └── Matches candidates to jobs
└── EvaluationAgent
    └── Provides final assessment

Memory System
├── CentralMemoryManager
│   ├── short_term: ShortTermMemory (100)
│   ├── semantic: SemanticMemory (500)
│   ├── episodic: EpisodicMemory (1000)
│   ├── taxonomic: TaxonomicMemory (300)
│   ├── procedural: ProceduralMemory (200)
│   ├── activity_log: List of operations
│   └── Operations
│       ├── add_to_memory()
│       ├── get_memory()
│       ├── search()
│       └── clear_all()

LLM Client
├── LLMClient
│   ├── call() - Text generation
│   └── call_json() - Structured output

Utilities
├── ResumeParser
│   ├── extract_text_from_pdf()
│   ├── extract_text_from_txt()
│   └── parse_resume()

Data Models (Pydantic)
├── ResumeData
├── JobDescription
├── ScreeningResult
├── EvaluationResult
├── AgentState
└── MemoryRecord
```

## Data Flow

### Single Resume Screening Flow

```
1. User Uploads Resume + Job Description
   │
   ├─→ Frontend Form Submission
   │   └─→ API: POST /api/screen/single
   │
2. Backend Receives Request
   │
   ├─→ Parse Resume File (PDF/TXT)
   │   └─→ Extract raw text
   │
3. OrchestratorAgent.execute()
   │
   ├─→ JobAnalysisAgent.execute()
   │   ├─→ LLM: Analyze job description
   │   └─→ Memory: Store in Semantic
   │
   ├─→ ResumeParsingAgent.execute()
   │   ├─→ LLM: Extract resume data
   │   ├─→ Memory: Store in Episodic
   │   └─→ Memory: Store skills in Taxonomic
   │
   ├─→ ScreeningAgent.execute()
   │   ├─→ LLM: Match skills and experience
   │   ├─→ Calculate preliminary score
   │   └─→ Memory: Store in Episodic
   │
   └─→ EvaluationAgent.execute()
       ├─→ LLM: Comprehensive evaluation
       ├─→ Calculate final score
       ├─→ Memory: Store in Semantic
       └─→ Memory: Procedural methodology update
   
4. OrchestratorAgent Compiles Result
   │
   ├─→ Merge all agent outputs
   ├─→ Create final result object
   └─→ Store in Episodic Memory
   
5. Return Result to Frontend
   │
   └─→ Frontend displays scores and recommendations
```

## Memory Management Strategy

### Short-Term Memory
- **Purpose**: Current session context
- **Lifetime**: Session duration
- **Use Cases**:
  - Workflow states
  - Temporary processing states
  - Current user interactions

### Semantic Memory
- **Purpose**: Factual knowledge and concepts
- **Lifetime**: Persistent across sessions
- **Use Cases**:
  - Job analysis results (requirements, skills)
  - Candidate evaluations (factual assessments)
  - Learned concepts

### Episodic Memory
- **Purpose**: Specific events and experiences
- **Lifetime**: Persistent
- **Use Cases**:
  - Individual screening events
  - Agent execution records
  - Candidate-job matching instances
  - Processing workflows

### Taxonomic Memory
- **Purpose**: Classification and hierarchies
- **Lifetime**: Persistent
- **Use Cases**:
  - Skill categorizations
  - Experience level classifications
  - Industry categorizations
  - Competency hierarchies

### Procedural Memory
- **Purpose**: Skills, processes, and procedures
- **Lifetime**: Persistent
- **Use Cases**:
  - Evaluation methodologies
  - Screening procedures
  - Processing workflows
  - Best practices

## Agent Coordination

### Execution Order
1. **OrchestratorAgent** - Initiates workflow
2. **JobAnalysisAgent** - Analyzes job description first
3. **ResumeParsingAgent** - Processes candidate resume
4. **ScreeningAgent** - Compares candidate to job
5. **EvaluationAgent** - Provides final assessment

### Data Flow Between Agents
```
JobAnalysisAgent Output
    ↓
    └─→ ScreeningAgent Input
    └─→ EvaluationAgent Input

ResumeParsingAgent Output
    ↓
    ├─→ ScreeningAgent Input
    └─→ EvaluationAgent Input

ScreeningAgent Output
    ↓
    └─→ EvaluationAgent Input
```

## LLM Integration

### Model: Claude Sonnet (OpenAI-compatible)
- **Provider**: Capgemini
- **Endpoint**: `https://openai.generative.engine.capgemini.com/v1`
- **Model**: `claude-sonnet-4-5-20250929`

### LLM Usage Patterns

**Text Generation**
```python
await llm_client.call(
    messages=[...],
    temperature=0.7,
    max_tokens=2000,
)
```

**JSON Generation**
```python
await llm_client.call_json(
    messages=[...],
    temperature=0.7,
    max_tokens=2000,
)
```

### Prompting Strategy
- System prompts define agent roles
- Clear task descriptions in user prompts
- JSON schema guidance for structured output
- Context inclusion from memory

## Error Handling

```
Request → Validation → Processing → Response
            ↓            ↓          ↓
          400 Bad      500 Error   200 Success
          Request      (Log)       with Result
```

### Error Scenarios
1. Invalid file format
2. Missing job description
3. LLM API failures
4. Rate limiting
5. Memory overflow
6. Parsing failures

## Performance Considerations

### Optimization Strategies
1. **Async Operations**: Non-blocking LLM calls
2. **Memory Limits**: Prevents unbounded growth
3. **Batch Processing**: Handle multiple resumes efficiently
4. **Caching**: Reuse analysis results when possible

### Scalability
- Horizontal scaling: Multiple backend instances
- Load balancing: Distribute requests
- Database: Future SQLite/PostgreSQL for persistence
- Message queue: Future for async task processing

## Security Considerations

1. **API Key Management**
   - Stored in .env
   - Not exposed in frontend
   - Validated before use

2. **File Upload Safety**
   - Only PDF and TXT accepted
   - Files processed in memory
   - No persistence without user request

3. **CORS Configuration**
   - Frontend/Backend coordination
   - Origin validation

4. **Input Validation**
   - Pydantic models for type checking
   - Request validation

## Future Enhancements

1. **Database Persistence**
   - SQLite for local deployments
   - PostgreSQL for production

2. **User Authentication**
   - JWT-based auth
   - User-specific memory isolation

3. **Advanced Features**
   - Candidate ranking
   - Comparison dashboard
   - Integration with ATS systems
   - Email notifications

4. **Performance Improvements**
   - Caching layer
   - Database indexing
   - Async task queue

5. **Analytics**
   - Screening metrics
   - Agent performance tracking
   - Decision patterns analysis
