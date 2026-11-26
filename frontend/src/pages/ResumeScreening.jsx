import React from 'react'
import { screeningAPI } from '../services/api'

export const ResumeScreening = () => {
  const [mode, setMode] = React.useState('single')
  const [resumeFiles, setResumeFiles] = React.useState([])
  const [jobDescription, setJobDescription] = React.useState('')
  const [loading, setLoading] = React.useState(false)
  const [result, setResult] = React.useState(null)
  const [error, setError] = React.useState(null)
  const [pollingSessionId, setPollingSessionId] = React.useState(null)
  const [screeningStatus, setScreeningStatus] = React.useState('idle')

  // Load result from localStorage on mount
  React.useEffect(() => {
    const savedResult = localStorage.getItem('screeningResult')
    if (savedResult) {
      try {
        setResult(JSON.parse(savedResult))
        setScreeningStatus('completed')
      } catch (e) {
        console.error('Error loading saved result:', e)
      }
    }
  }, [])

  const handleFileSelect = (e) => {
    setResumeFiles(Array.from(e.target.files))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!jobDescription.trim()) {
      setError('Please enter a job description')
      return
    }

    if (resumeFiles.length === 0) {
      setError('Please select at least one resume')
      return
    }

    try {
      setLoading(true)
      setError(null)
      setResult(null)
      setScreeningStatus('submitting')

      let response
      if (mode === 'single' && resumeFiles.length === 1) {
        response = await screeningAPI.screenSingleResume(
          resumeFiles[0],
          jobDescription
        )
      } else {
        response = await screeningAPI.screenBatchResumes(
          resumeFiles,
          jobDescription
        )
      }

      const responseData = response.data || response
      let sessionId = responseData.session_id
      
      if (!sessionId && responseData.sessions && responseData.sessions.length > 0) {
        sessionId = responseData.sessions[0].session_id
      }
      
      if (!sessionId) {
        sessionId = responseData.id || responseData.sessionId
      }
      
      if (!sessionId) {
        throw new Error('No session ID returned from server')
      }
      
      console.log('Screening submitted with sessionId:', sessionId)
      
      setPollingSessionId(sessionId)
      setScreeningStatus('processing')
      setLoading(false)
      
      // Start polling
      pollScreeningStatus(sessionId)
    } catch (err) {
      console.error('Screening error:', err)
      setError(err.response?.data?.error || err.message || 'Failed to start screening')
      setLoading(false)
      setScreeningStatus('error')
    }
  }

  const pollScreeningStatus = async (sessionId) => {
    const maxAttempts = 300 // 10 minutes with 2 second polls
    let attempts = 0

    const poll = async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/screening/status/${sessionId}`)
        const data = await response.json()
        
        if (data.completed) {
          setScreeningStatus('completed')
          // Use the result from the response, with fallback structure
          const resultData = data.result || data
          const finalResult = {
            data: resultData,
            session_id: sessionId,
            status: 'completed'
          }
          setResult(finalResult)
          // Save to localStorage so it persists
          localStorage.setItem('screeningResult', JSON.stringify(finalResult))
          setPollingSessionId(null)
        } else if (attempts < maxAttempts) {
          attempts++
          setTimeout(poll, 2000)
        } else {
          setError('Screening timeout - no response after 10 minutes')
          setScreeningStatus('timeout')
          setPollingSessionId(null)
        }
      } catch (err) {
        console.error('Polling error:', err)
        if (attempts < maxAttempts) {
          attempts++
          setTimeout(poll, 2000)
        } else {
          setError('Polling failed - timeout')
          setScreeningStatus('error')
          setPollingSessionId(null)
        }
      }
    }

    poll()
  }

  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold mb-8">Resume Screening</h1>

      {screeningStatus !== 'idle' && (
        <div className="card mb-8 bg-blue-50 border border-blue-200">
          <div className="flex items-center space-x-4">
            {screeningStatus === 'processing' && (
              <>
                <div className="animate-spin h-6 w-6 border-b-2 border-blue-600"></div>
                <div>
                  <p className="font-semibold text-blue-900">Screening in Progress...</p>
                  <p className="text-sm text-blue-700">Session ID: {pollingSessionId}</p>
                </div>
              </>
            )}
            {screeningStatus === 'completed' && (
              <>
                <div className="text-2xl">✓</div>
                <div>
                  <p className="font-semibold text-green-900">Screening Completed!</p>
                  <p className="text-sm text-green-700">Results are displayed below</p>
                </div>
              </>
            )}
            {screeningStatus === 'error' && (
              <>
                <div className="text-2xl">✗</div>
                <div>
                  <p className="font-semibold text-red-900">Error</p>
                  <p className="text-sm text-red-700">{error}</p>
                </div>
              </>
            )}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit} className="card mb-8">
        <div className="mb-6">
          <label className="block text-sm font-medium mb-2">Mode</label>
          <div className="flex space-x-4">
            <label className="flex items-center">
              <input
                type="radio"
                value="single"
                checked={mode === 'single'}
                onChange={(e) => setMode(e.target.value)}
                className="mr-2"
              />
              Single Resume
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                value="batch"
                checked={mode === 'batch'}
                onChange={(e) => setMode(e.target.value)}
                className="mr-2"
              />
              Batch Screening
            </label>
          </div>
        </div>

        <div className="mb-6">
          <label className="block text-sm font-medium mb-2">Upload Resumes</label>
          <input
            type="file"
            multiple={mode === 'batch'}
            accept=".pdf,.txt"
            onChange={handleFileSelect}
            className="input"
          />
          <p className="text-sm text-gray-500 mt-2">
            Supported formats: PDF, TXT
          </p>
          {resumeFiles.length > 0 && (
            <div className="mt-2 text-sm text-green-600">
              {resumeFiles.length} file(s) selected
            </div>
          )}
        </div>

        <div className="mb-6">
          <label className="block text-sm font-medium mb-2">Job Description</label>
          <div className="mb-3">
            <p className="text-xs text-gray-500 mb-2">Upload a job description file (Optional):</p>
            <input
              type="file"
              accept=".txt"
              onChange={(e) => {
                const file = e.target.files?.[0]
                if (file) {
                  const reader = new FileReader()
                  reader.onload = (event) => {
                    setJobDescription(event.target?.result || '')
                  }
                  reader.readAsText(file)
                }
              }}
              className="input mb-3"
            />
          </div>
          <p className="text-xs text-gray-500 mb-2">Or paste below:</p>
          <textarea
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            className="input"
            rows="10"
            placeholder="Paste the job description here or upload a .txt file..."
          />
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-100 text-red-700 rounded-lg">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? 'Screening in progress...' : 'Start Screening'}
        </button>
      </form>

      {result && (
        <div className="space-y-6">
          <div className="card">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold">Screening Results</h2>
              <button
                onClick={() => {
                  setResult(null)
                  setScreeningStatus('idle')
                  localStorage.removeItem('screeningResult')
                }}
                className="btn btn-sm btn-ghost text-gray-600 hover:text-red-600"
              >
                Clear Results
              </button>
            </div>
            
            {result.data ? (
              <div>
                {/* Display the orchestrator result */}
                {result.data.candidate_name && (
                  <div className="mb-8 pb-6 border-b border-gray-200">
                    <h3 className="text-3xl font-bold text-gray-900">{result.data.candidate_name}</h3>
                    <p className="text-sm text-gray-500 mt-2">Session ID: {result.session_id}</p>
                  </div>
                )}

                {result.data.screening && (
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
                    <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-6 rounded-lg border border-blue-200">
                      <p className="text-sm text-blue-700 font-semibold">Match Score</p>
                      <p className="text-4xl font-bold text-blue-600 mt-2">
                        {typeof result.data.screening.match_percentage === 'number' 
                          ? result.data.screening.match_percentage.toFixed(0)
                          : typeof result.data.screening.score === 'number'
                          ? result.data.screening.score.toFixed(0)
                          : typeof result.data.evaluation?.final_score === 'number'
                          ? result.data.evaluation.final_score.toFixed(0)
                          : 'N/A'
                        }
                        {typeof result.data.screening.match_percentage === 'number' || typeof result.data.screening.score === 'number' || typeof result.data.evaluation?.final_score === 'number' ? '%' : ''}
                      </p>
                    </div>
                    <div className="bg-gradient-to-br from-green-50 to-green-100 p-6 rounded-lg border border-green-200">
                      <p className="text-sm text-green-700 font-semibold">Recommendation</p>
                      <p className="text-lg font-bold text-green-600 mt-2 uppercase">
                        {result.data.screening.recommendation || 'Pending'}
                      </p>
                    </div>
                    <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-6 rounded-lg border border-purple-200">
                      <p className="text-sm text-purple-700 font-semibold">Status</p>
                      <p className="text-lg font-bold text-purple-600 mt-2 uppercase">
                        {result.status}
                      </p>
                    </div>
                    <div className="bg-gradient-to-br from-orange-50 to-orange-100 p-6 rounded-lg border border-orange-200">
                      <p className="text-sm text-orange-700 font-semibold">Screening Time</p>
                      <p className="text-sm text-orange-600 mt-2">
                        {result.data.stages ? `${result.data.stages.length} stages` : 'Processing'}
                      </p>
                    </div>
                  </div>
                )}

                {result.data.screening && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                    {result.data.screening.matched_skills && result.data.screening.matched_skills.length > 0 && (
                      <div className="bg-green-50 p-6 rounded-lg border border-green-200">
                        <h4 className="font-bold text-lg mb-4 text-green-800">✓ Matched Skills ({result.data.screening.matched_skills.length})</h4>
                        <ul className="space-y-2">
                          {result.data.screening.matched_skills.map((skill, i) => (
                            <li key={i} className="flex items-center text-green-700">
                              <span className="text-green-600 mr-2 font-bold">+</span>
                              <span>{skill}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {result.data.screening.missing_skills && result.data.screening.missing_skills.length > 0 && (
                      <div className="bg-red-50 p-6 rounded-lg border border-red-200">
                        <h4 className="font-bold text-lg mb-4 text-red-800">✗ Missing Skills ({result.data.screening.missing_skills.length})</h4>
                        <ul className="space-y-2">
                          {result.data.screening.missing_skills.map((skill, i) => (
                            <li key={i} className="flex items-center text-red-700">
                              <span className="text-red-600 mr-2 font-bold">-</span>
                              <span>{skill}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}

                {result.data.evaluation && (
                  <div className="mt-8 p-6 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-200">
                    <h4 className="font-bold text-lg mb-4 text-blue-900">Detailed Evaluation</h4>
                    {typeof result.data.evaluation === 'object' ? (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {result.data.evaluation.technical_skills_score && (
                          <div>
                            <p className="text-sm text-gray-600">Technical Skills Score</p>
                            <p className="text-2xl font-bold text-blue-600">{result.data.evaluation.technical_skills_score}/100</p>
                          </div>
                        )}
                        {result.data.evaluation.experience_score && (
                          <div>
                            <p className="text-sm text-gray-600">Experience Score</p>
                            <p className="text-2xl font-bold text-blue-600">{result.data.evaluation.experience_score}/100</p>
                          </div>
                        )}
                        {result.data.evaluation.education_score && (
                          <div>
                            <p className="text-sm text-gray-600">Education Score</p>
                            <p className="text-2xl font-bold text-blue-600">{result.data.evaluation.education_score}/100</p>
                          </div>
                        )}
                        {result.data.evaluation.cultural_fit_potential && (
                          <div>
                            <p className="text-sm text-gray-600">Cultural Fit Potential</p>
                            <p className="text-2xl font-bold text-blue-600 uppercase">{result.data.evaluation.cultural_fit_potential}</p>
                          </div>
                        )}
                      </div>
                    ) : (
                      <p className="text-gray-700 whitespace-pre-wrap">{String(result.data.evaluation)}</p>
                    )}
                  </div>
                )}

                {result.data.evaluation && result.data.evaluation.summary && (
                  <div className="mt-6 p-6 bg-yellow-50 rounded-lg border border-yellow-200">
                    <h4 className="font-bold text-lg mb-3 text-yellow-900">Summary</h4>
                    <p className="text-gray-700 leading-relaxed whitespace-pre-wrap max-h-96 overflow-y-auto">
                      {result.data.evaluation.summary}
                    </p>
                  </div>
                )}

                {!result.data.screening && !result.data.evaluation && (
                  <div className="p-6 bg-blue-50 text-blue-700 rounded-lg border border-blue-200">
                    <p className="font-semibold">Screening completed successfully!</p>
                    <p className="text-sm mt-2">Check Memory Management for detailed screening analysis.</p>
                  </div>
                )}
              </div>
            ) : (
              <div className="p-6 bg-yellow-50 text-yellow-700 rounded-lg border border-yellow-200">
                <p>No result data available. Check Memory Management for screening results.</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
