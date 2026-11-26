# Architecture Questions - Answered

Based on a complete review of your project codebase, here are the definitive answers to each architecture question:

---

## 1. 🤖 LLM Provider

### **Answer: OpenAI-Compatible API (Claude Sonnet 4.5)**

```
Provider Type: OpenAI Compatible
LLM Model: claude-sonnet-4-5-20250929
API Endpoint: https://openai.generative.engine.capgemini.com/v1
Provider: Capgemini (Remote LLM Service)
Configuration: Via environment variables (config.py)
```

**Evidence:**
- File: `backend/app/config.py` (lines 6-13)
- LLM Provider: `llm_provider = "openai_compatible"`
- Base URL: `openai_base_url = "https://openai.generative.engine.capgemini.com/v1"`
- Model: `openai_model = "claude-sonnet-4-5-20250929"`
- Library: `openai==1.3.9` in requirements.txt

**How it works:**
1. All agents use OpenAI-compatible interface
2. Requests go to Capgemini's remote Claude Sonnet 4.5 service
3. Configuration loaded from environment variables or `.env` file

---

## 2. 💾 Database/Memory Storage

### **Answer: In-Memory with No Persistent Database**

```
Storage Method: In-Memory Python Objects
Persistence: None (Resets on application restart)
Implementation: Python dataclasses & lists
Maximum Limits:
  - Short-Term Memory: 100 entries
  - Semantic Memory: 500 entries
  - Episodic Memory: 1,000 entries
  - Taxonomic Memory: 300 entries
  - Procedural Memory: 200 entries
```

**Evidence:**
- File: `backend/app/memory/manager.py` - All 5 memory types use Python lists
- File: `backend/app/config.py` (lines 19-24) - Max entry configurations
- Storage: Session storage is in-memory via `ScreeningSession` objects

**Memory Class Structure:**
```python
class ShortTermMemory:
    self.entries: list[MemoryEntry] = []  # In-memory list

class SemanticMemory:
    self.entries: list[MemoryEntry] = []  # In-memory list

class EpisodicMemory:
    self.entries: list[MemoryEntry] = []  # In-memory list

class TaxonomicMemory:
    self.entries: list[MemoryEntry] = []  # In-memory list

class ProceduralMemory:
    self.entries: list[MemoryEntry] = []  # In-memory list
```

**What this means for Architecture:**
- ✅ **Fast** - Direct memory access, no database latency
- ⚠️ **Data Loss** - All data cleared when app restarts
- ✅ **Simple** - No DB setup required
- ✅ **Local Development** - Perfect for testing

---

## 3. 🔍 RAG Implementation

### **Answer: NO RAG Currently Implemented**

```
RAG Status: Not Implemented
Vector Database: None
Embeddings: Not Used
Knowledge Retrieval: Not Used
Search Method: Keyword-based string matching only
```

**Evidence:**
- No vector DB libraries in `requirements.txt`
- No embedding models imported
- File: `backend/app/memory/manager.py` - Search uses keyword matching, not similarity search
- Current search implementation: Simple string/keyword matching

**Current Search Approach:**
```python
def search(self, keyword: str) -> list[MemoryEntry]:
    """Search for entries by keyword."""
    return [
        e for e in self.entries
        if keyword.lower() in " ".join(e.keywords).lower()
        or keyword.lower() in str(e.content).lower()
    ]
```

**Future RAG Enhancement Path:**
If you want to add RAG, you would need:
- `langchain` or `llama-index` library
- Vector database (Pinecone, Weaviate, Milvus, or local Chroma)
- Embedding model (OpenAI embeddings or local model)
- Retrieval augmentation in agent prompts

---

## 4. 🔐 Authentication

### **Answer: NO Authentication Currently Implemented**

```
Authentication: None
Authorization: None
Login System: Not Implemented
JWT: Not Implemented
Role-Based Access: Not Implemented
API Security: CORS enabled but open to all
```

**Evidence:**
- No `auth.py` or authentication middleware in backend
- No JWT implementation
- File: `backend/app/main.py` - CORS allows all origins:
  ```python
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["*"],  # All origins allowed
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```

**Current State:**
- ✅ Open API - anyone can call endpoints
- ✅ No login required
- ⚠️ Not production-ready without auth

**To Add Authentication:**
You would need:
- `python-jose` for JWT
- `passlib` for password hashing
- `python-multipart` (already installed)
- Authentication middleware in FastAPI

---

## 5. 📁 File Storage

### **Answer: Local Filesystem Upload Directory**

```
Storage Method: Local File System
Upload Directory: `resumes/` folder (in project root)
Job Descriptions: `job-descriptions/` folder
File Handling: Python file I/O via FastAPI UploadFile
Cleanup: Manual (no auto-cleanup policy)
```

**Evidence:**
- File structure shows `resumes/` and `job-descriptions/` directories at project root
- File: `backend/app/main.py` - Uses FastAPI `UploadFile` parameter
- No cloud storage integration (no boto3, azure-storage-blob, etc.)

**Current Upload Flow:**
```python
@app.post("/api/screen/single")
async def screen_single_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    # Files stored locally via FastAPI
    resume_text = await resume.read()
    # Processed and stored in memory
```

**Current Limitations:**
- ⚠️ Files only last while app is running (in-memory)
- ⚠️ Not persistent across server restarts
- ✅ Works for local development
- ⚠️ Not scalable for production

**To Use Cloud Storage:**
You would need:
- **AWS S3**: `boto3` library + AWS credentials
- **Azure Blob Storage**: `azure-storage-blob` library + Azure credentials
- **GCP**: `google-cloud-storage` library
- Configure presigned URLs or secure access

---

## 6. 🚀 Deployment Target

### **Answer: Local Machine (Development) / Docker Ready**

```
Current Deployment: Local Machine (127.0.0.1:8000)
Deployment Options Supported:
  1. ✅ Local Machine (Current)
  2. ✅ Docker Containerization (Supported)
  3. ⚠️ Linux Server (Basic support)
  4. ❌ Kubernetes (Not configured)
  5. ❌ Azure (Not configured)
  6. ❌ AWS (Not configured)
```

**Evidence:**
- File: `backend/app/config.py` - Default host `127.0.0.1`, port `8000`
- File: `DEPLOYMENT.md` - Shows Docker and standalone server options
- No Kubernetes manifests, no cloud-specific configs

**Current Deployment Architecture:**
```
Local Development:
├── Frontend (Vite React)
│   └── Runs on http://localhost:5173
├── Backend (FastAPI)
│   └── Runs on http://localhost:8000
└── Both share same machine
```

**Docker Support:**
```dockerfile
# Dockerfile exists in DEPLOYMENT.md
FROM python:3.11-slim
RUN pip install -r requirements.txt gunicorn
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app.main:app"]
```

**Production Deployment Options:**

**Option 1: Standalone Linux Server**
- SSH into server
- Create Python virtualenv
- Run with Gunicorn + Supervisor
- Configure Nginx reverse proxy

**Option 2: Docker + Manual Management**
- Build Docker image
- Run container on server
- Use Docker networking
- Manage with docker-compose

**Option 3: Future Azure/Cloud (Recommended for Production)**
Would require:
- Kubernetes configuration (k8s manifests)
- Cloud-specific auth (service accounts)
- Cloud storage (Azure Blob, S3)
- Load balancer configuration
- Database (replace in-memory)
- API Gateway (for auth)

---

## 📊 Architecture Summary Table

| Component | Status | Implementation | Notes |
|-----------|--------|-----------------|-------|
| **LLM Provider** | ✅ Configured | Claude Sonnet 4.5 (OpenAI-compatible) | Via Capgemini remote service |
| **Database** | ⚠️ In-Memory Only | Python lists/dataclasses | No persistence layer |
| **RAG** | ❌ Not Implemented | - | Could add with vector DB + embeddings |
| **Authentication** | ❌ Not Implemented | - | CORS open to all |
| **File Storage** | ✅ Local Filesystem | Direct file I/O | Not persistent, not scalable |
| **Deployment** | ✅ Local Dev | Docker-ready | Manual Linux server support |
| **LLM Latency** | ⚠️ Network Dependent | Remote API calls | Performance depends on Capgemini API |

---

## 🎯 Recommendations for Production

### High Priority
1. **Add Authentication** - JWT + Role-based access control
2. **Add Persistent Database** - PostgreSQL or MongoDB for memory persistence
3. **Add Cloud File Storage** - Azure Blob or AWS S3
4. **Add Logging** - Structured logging for all operations
5. **Add Error Handling** - Proper exception handling and recovery

### Medium Priority
1. **Add RAG** - Vector embeddings + similarity search
2. **Add Kubernetes Support** - Helm charts, manifests
3. **Add API Rate Limiting** - Prevent abuse
4. **Add Caching** - Redis for frequently accessed data

### Nice to Have
1. **Add Monitoring** - Prometheus + Grafana
2. **Add Analytics** - Track screening metrics
3. **Add Webhooks** - For external integrations
4. **Add GraphQL API** - Alternative to REST

---

## 🔄 Current Architecture in Text Form

```
User Browser (React)
        ↓
Frontend (Vite + React)
├── Dashboard
├── Resume Screening UI
├── Memory Management
├── Agents Info
└── Documentation
        ↓ HTTP/REST API
Backend (FastAPI)
├── Health Check
├── Screening Endpoints
├── Memory Endpoints
├── Agents Endpoints
└── Session Management
        ↓ Async Processing
Orchestrator Agent (Python)
├── Resume Parser Agent
├── Job Analyzer Agent
├── Screening Agent
└── Evaluation Agent
        ↓ LLM Calls
Claude Sonnet 4.5
(Capgemini Remote Service)
        ↓
Memory Layer (In-Memory)
├── Short-Term (max 100)
├── Semantic (max 500)
├── Episodic (max 1000)
├── Taxonomic (max 300)
└── Procedural (max 200)
        ↓
Local File Storage
└── Resumes Directory
```

---

## ✅ Ready for Architecture Diagram?

**YES!** You have enough information to create:
1. ✅ Component diagram (Frontend, Backend, Memory, LLM)
2. ✅ Data flow diagram (request → agents → memory → response)
3. ✅ Agent orchestration diagram (parallel/sequential processing)
4. ✅ Memory interaction diagram (what each agent reads/writes)
5. ✅ Deployment architecture (local dev setup)

**NOT YET** for:
- ❌ Cloud deployment diagram (no cloud config)
- ❌ Database schema diagram (in-memory only)
- ❌ RAG flow diagram (not implemented)
- ❌ Security architecture (no auth layer)

Would you like me to create the architecture diagram based on these findings?
