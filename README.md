# Agentic AI Resume Screening Platform

An AI-powered resume screening system using multi-agent orchestration with five types of memory management.

## Project Overview

This platform uses specialized AI agents coordinated by an orchestrator to:
- Analyze job descriptions
- Parse resume documents
- Screen candidates against requirements
- Provide detailed evaluations with scoring

The system leverages five types of memory for context and decision-making:
1. **Short-Term Memory**: Current session context
2. **Semantic Memory**: Factual knowledge and concepts
3. **Episodic Memory**: Specific events and experiences
4. **Taxonomic Memory**: Classification and hierarchies
5. **Procedural Memory**: Skills, processes, and procedures

## Architecture

### Backend (Python + FastAPI)

- **Orchestrator Agent**: Coordinates all agents in the workflow
- **Job Analysis Agent**: Analyzes job descriptions and extracts requirements
- **Resume Parsing Agent**: Extracts structured data from resumes
- **Screening Agent**: Matches candidates against job requirements
- **Evaluation Agent**: Provides detailed candidate assessment

### Frontend (React + Vite)

- Dashboard for overview and statistics
- Resume screening interface
- Memory management dashboard
- AI agents information page
- Activity logs and analytics

## Project Structure

```
resume-screening-platform/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── base.py              # Base agent class
│   │   │   ├── orchestrator_agent.py
│   │   │   ├── job_analysis_agent.py
│   │   │   ├── resume_parsing_agent.py
│   │   │   ├── screening_agent.py
│   │   │   ├── evaluation_agent.py
│   │   │   └── __init__.py
│   │   ├── memory/
│   │   │   ├── manager.py           # Central memory management
│   │   │   └── __init__.py
│   │   ├── models/
│   │   │   ├── schemas.py           # Pydantic models
│   │   │   └── __init__.py
│   │   ├── utils/
│   │   │   ├── resume_parser.py     # Resume parsing utilities
│   │   │   └── __init__.py
│   │   ├── config.py                # Configuration management
│   │   ├── llm_client.py            # LLM API client
│   │   ├── main.py                  # FastAPI application
│   │   └── __init__.py
│   ├── requirements.txt
│   ├── .env
│   └── .gitignore
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   └── Sidebar.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ResumeScreening.jsx
│   │   │   ├── MemoryManagement.jsx
│   │   │   ├── AgentsPage.jsx
│   │   │   └── CandidatesPage.jsx
│   │   ├── services/
│   │   │   └── api.js               # API client
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── public/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── .eslintrc.cjs
│   └── .gitignore
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn
- API Key for Capgemini's Claude Sonnet model

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables in `.env`:
   ```bash
   # Update with your actual credentials
   OPENAI_API_KEY=your-api-key-here
   ```

5. Run the backend server:
   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

The backend will be available at `http://127.0.0.1:8000`

API documentation will be available at `http://127.0.0.1:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:5173`

## API Endpoints

### Screening Endpoints

- **POST** `/api/screen/single` - Screen a single resume
  - Form data: `resume_file`, `job_description`
  
- **POST** `/api/screen/batch` - Screen multiple resumes
  - Form data: `resume_files[]`, `job_description`

### Memory Endpoints

- **GET** `/api/memory/{memory_type}` - Get all entries from a memory type
- **GET** `/api/memory/{memory_type}/search?query=...` - Search memory entries
- **GET** `/api/memory/activity/logs?limit=100` - Get activity logs
- **DELETE** `/api/memory/clear` - Clear all memory

### Agent Endpoints

- **GET** `/api/agents` - Get information about all agents

### Health Check

- **GET** `/health` - Check API status

## Memory Types

### Short-Term Memory
Stores immediate context from the current session. Limited to 100 entries by default.

### Semantic Memory
Stores factual knowledge and concepts extracted from job descriptions and resumes.
Limited to 500 entries by default.

### Episodic Memory
Records specific events and experiences from agent executions.
Limited to 1000 entries by default.

### Taxonomic Memory
Stores classification and hierarchies (e.g., skill categories).
Limited to 300 entries by default.

### Procedural Memory
Stores skills, processes, and evaluation methodologies.
Limited to 200 entries by default.

## Configuration

Configure the application in `backend/.env`:

```env
# LLM Configuration
LLM_PROVIDER=openai_compatible
OPENAI_BASE_URL=https://openai.generative.engine.capgemini.com/v1
OPENAI_MODEL=claude-sonnet-4-5-20250929
OPENAI_API_KEY=your-api-key-here

# Server Configuration
API_HOST=127.0.0.1
API_PORT=8000
DEBUG=True

# Memory Configuration
MAX_SHORT_TERM_MEMORY=100
MAX_EPISODIC_MEMORY=1000
MAX_SEMANTIC_MEMORY=500
MAX_TAXONOMIC_MEMORY=300
MAX_PROCEDURAL_MEMORY=200
```

## Usage

### Single Resume Screening

1. Go to "Resume Screening" page
2. Select "Single Resume" mode
3. Upload a resume (PDF or TXT)
4. Enter the job description
5. Click "Start Screening"
6. View detailed results with scores and recommendations

### Batch Screening

1. Go to "Resume Screening" page
2. Select "Batch Screening" mode
3. Upload multiple resumes
4. Enter the job description
5. Click "Start Screening"
6. View results for all candidates

### Memory Management

1. Go to "Memory Management" page
2. Select a memory type to view
3. Search for specific entries
4. View activity logs
5. Clear memory if needed

### View AI Agents

1. Go to "AI Agents" page
2. See all available agents with their roles and descriptions

## Technical Stack

### Backend
- **FastAPI**: Modern Python web framework
- **Pydantic**: Data validation
- **PyPDF2**: PDF parsing
- **httpx**: Async HTTP client
- **OpenAI API**: LLM integration

### Frontend
- **React 18**: UI framework
- **Vite**: Build tool and dev server
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **React Router**: Navigation
- **Recharts**: Data visualization
- **Lucide React**: Icons

## Development

### Backend Development

The backend uses FastAPI with async/await for high performance.

Key features:
- Async LLM calls for non-blocking operations
- Memory system with TTL and size limits
- Structured error handling
- CORS enabled for frontend integration

### Frontend Development

The frontend uses React with Vite for fast development.

Key features:
- Component-based architecture
- API service layer for backend communication
- Responsive design with Tailwind CSS
- Real-time data updates

## Troubleshooting

### API Connection Errors

Ensure the backend is running:
```bash
# Check if backend is running
curl http://127.0.0.1:8000/health
```

### LLM API Errors

Verify your API key in `.env`:
- Check that `OPENAI_API_KEY` is set correctly
- Verify the API endpoint is accessible
- Check your API key quota and permissions

### File Upload Issues

Supported file formats:
- PDF (.pdf)
- Text (.txt)

Ensure files are properly formatted and not corrupted.

## Performance Tips

1. **Batch Processing**: Screen multiple resumes at once for efficiency
2. **Memory Management**: Regularly clear old memory to maintain performance
3. **Async Operations**: The system uses async/await for concurrent processing
4. **LLM Rate Limiting**: Consider implementing rate limiting for high-volume screening

## Future Enhancements

- [ ] Database persistence (SQLite, PostgreSQL)
- [ ] User authentication
- [ ] Advanced analytics and reporting
- [ ] Candidate ranking and comparison
- [ ] Email notifications
- [ ] Resume file storage
- [ ] Integration with ATS systems
- [ ] Fine-tuned screening models

## License

This project is provided as-is for internal use.

## Support

For issues or questions, please refer to the backend logs and browser console for debugging information.
