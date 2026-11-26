# Quick Start Guide

This guide will help you get the Resume Screening Platform up and running quickly.

## 1. Backend Setup (5 minutes)

### Windows

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Update .env with your API key
# Edit backend\.env and set OPENAI_API_KEY=your-key-here

# Run backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### macOS/Linux

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Update .env with your API key
# Edit backend/.env and set OPENAI_API_KEY=your-key-here

# Run backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend will start at: `http://127.0.0.1:8000`
API docs available at: `http://127.0.0.1:8000/docs`

## 2. Frontend Setup (5 minutes)

### In a new terminal/tab

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will start at: `http://localhost:5173`

## 3. Test the System

### Verify Backend is Running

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

### Access the Platform

1. Open `http://localhost:5173` in your browser
2. Navigate to "Resume Screening"
3. Create sample resume and job description files
4. Upload and test the screening

## Configuration

Before running, make sure to configure:

**Backend (.env)**
```
OPENAI_API_KEY=your-actual-api-key
OPENAI_BASE_URL=https://openai.generative.engine.capgemini.com/v1
OPENAI_MODEL=claude-sonnet-4-5-20250929
```

## Directory Structure

```
resume new/
├── backend/
│   ├── app/
│   │   ├── agents/        # AI agents
│   │   ├── memory/        # Memory management
│   │   ├── models/        # Data schemas
│   │   ├── utils/         # Utilities
│   │   ├── config.py      # Configuration
│   │   ├── llm_client.py  # LLM client
│   │   └── main.py        # FastAPI app
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Common Issues

### Backend Issues

**Port 8000 already in use**
```bash
# Change port in .env
API_PORT=8001

# Or kill the process using the port
# Windows: netstat -ano | findstr :8000 and taskkill /PID <PID>
# macOS/Linux: lsof -i :8000 and kill -9 <PID>
```

**ModuleNotFoundError**
Make sure virtual environment is activated and dependencies are installed

**API Key Error**
Verify OPENAI_API_KEY is set correctly in .env

### Frontend Issues

**Port 5173 already in use**
Vite will automatically try the next available port

**API connection errors**
Check that backend is running at `http://127.0.0.1:8000`

## Usage Tips

1. **Create sample files** for testing:
   - Resume: Text or PDF file with candidate information
   - Job Description: Text file with job requirements

2. **Use Memory Management** to:
   - View extracted information
   - Search historical data
   - Monitor agent activities

3. **Check Activity Logs** to:
   - Track agent executions
   - Monitor memory operations
   - Debug issues

## Next Steps

- Read the full README.md for detailed documentation
- Explore the API documentation at `http://localhost:8000/docs`
- Test batch screening with multiple resumes
- Experiment with memory management features

## Support

For detailed troubleshooting, refer to README.md and check:
- Backend logs in terminal
- Browser console for frontend errors
- API response in browser network tab
