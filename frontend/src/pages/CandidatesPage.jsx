import React from 'react'
import { screeningAPI } from '../services/api'

export const CandidatesPage = () => {
  const [candidates, setCandidates] = React.useState([])
  const [loading, setLoading] = React.useState(true)
  const [filterScore, setFilterScore] = React.useState(0)
  const [selectedCandidate, setSelectedCandidate] = React.useState(null)

  React.useEffect(() => {
    // Fetch candidates from semantic and episodic memory
    fetchCandidates()
  }, [])

  const fetchCandidates = async () => {
    try {
      setLoading(true)
      
      // Get all screening sessions instead of raw memory
      const sessionsResponse = await fetch('http://localhost:8000/api/sessions')
      const sessionsData = await sessionsResponse.json()
      
      // Group by candidate and show all screenings
      const candidateMap = {}
      
      if (sessionsData.data) {
        sessionsData.data.forEach(session => {
          const name = session.candidate_name
          if (!candidateMap[name]) {
            candidateMap[name] = {
              name,
              screenings: [],
              latestScore: 0,
              latestRecommendation: null
            }
          }
          
          candidateMap[name].screenings.push({
            sessionId: session.session_id,
            resumeName: session.resume_name,
            jobDescription: session.job_description,
            score: session.score,
            recommendation: session.recommendation,
            status: session.status,
            created_at: session.created_at,
            memoryCount: session.memory_count
          })
          
          // Track latest score and recommendation
          if (session.score > candidateMap[name].latestScore) {
            candidateMap[name].latestScore = session.score
            candidateMap[name].latestRecommendation = session.recommendation
          }
        })
      }
      
      const candidatesList = Object.values(candidateMap).sort((a, b) => {
        return b.latestScore - a.latestScore
      })
      
      setCandidates(candidatesList)
    } catch (err) {
      console.error('Error fetching candidates:', err)
    } finally {
      setLoading(false)
    }
  }

  const getScoreColor = (score) => {
    if (!score) return 'text-gray-600'
    if (score >= 85) return 'text-green-600'
    if (score >= 70) return 'text-blue-600'
    if (score >= 50) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getRecommendationBadge = (recommendation) => {
    const badgeClass = {
      'strong_match': 'bg-green-100 text-green-800',
      'good_match': 'bg-blue-100 text-blue-800',
      'moderate_match': 'bg-yellow-100 text-yellow-800',
      'weak_match': 'bg-red-100 text-red-800'
    }
    return badgeClass[recommendation] || 'bg-gray-100 text-gray-800'
  }

  const filteredCandidates = candidates.filter(c => (c.score || 0) >= filterScore)

  if (loading) {
    return (
      <div className="p-8">
        <h1 className="text-4xl font-bold mb-8">Candidates</h1>
        <p className="text-gray-600">Loading candidates...</p>
      </div>
    )
  }

  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold mb-8">Screening History & Candidates</h1>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="card">
          <p className="text-sm text-gray-600">Total Candidates</p>
          <p className="text-3xl font-bold text-blue-600">{candidates.length}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Total Screenings</p>
          <p className="text-3xl font-bold text-green-600">
            {candidates.reduce((sum, c) => sum + c.screenings.length, 0)}
          </p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Strong Matches (85+)</p>
          <p className="text-3xl font-bold text-purple-600">
            {candidates.filter(c => (c.latestScore || 0) >= 85).length}
          </p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Average Best Score</p>
          <p className="text-3xl font-bold text-indigo-600">
            {(candidates.reduce((sum, c) => sum + (c.latestScore || 0), 0) / Math.max(candidates.length, 1)).toFixed(1)}
          </p>
        </div>
      </div>

      {/* Filter */}
      <div className="card mb-8">
        <label className="block text-sm font-medium mb-2">Filter by Latest Score</label>
        <input
          type="range"
          min="0"
          max="100"
          value={filterScore}
          onChange={(e) => setFilterScore(Number(e.target.value))}
          className="w-full"
        />
        <p className="text-sm text-gray-600 mt-2">Showing {filterScore}+ score (Found: {filteredCandidates.length})</p>
      </div>

      {/* Candidates List */}
      <div className="space-y-6">
        {filteredCandidates.length === 0 ? (
          <div className="card text-center py-8">
            <p className="text-gray-600">No candidates with score {filterScore}+</p>
          </div>
        ) : (
          filteredCandidates.map((candidate) => (
            <div
              key={candidate.name}
              className="card cursor-pointer hover:shadow-lg transition"
              onClick={() => setSelectedCandidate(selectedCandidate === candidate.name ? null : candidate.name)}
            >
              <div className="flex justify-between items-start mb-3">
                <div className="flex-1">
                  <h3 className="text-2xl font-bold">{candidate.name}</h3>
                  <p className="text-sm text-gray-600 mt-2">
                    📋 {candidate.screenings.length} screening{candidate.screenings.length !== 1 ? 's' : ''} 
                  </p>
                </div>
                <div className="text-right">
                  <p className={`text-4xl font-bold ${getScoreColor(candidate.latestScore)}`}>
                    {candidate.latestScore?.toFixed(1) || 'N/A'}
                  </p>
                  <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium mt-2 ${getRecommendationBadge(candidate.latestRecommendation)}`}>
                    {candidate.latestRecommendation?.replace(/_/g, ' ').toUpperCase() || 'No Eval'}
                  </span>
                </div>
              </div>

              {/* Expanded Screening History */}
              {selectedCandidate === candidate.name && (
                <div className="mt-6 pt-6 border-t border-gray-200 space-y-6">
                  <div>
                    <h4 className="font-bold mb-4 text-lg">📊 Complete Screening History</h4>
                    <div className="space-y-4">
                      {candidate.screenings.map((screening, idx) => (
                        <div key={idx} className="bg-gradient-to-r from-blue-50 to-transparent p-4 rounded-lg border border-blue-200">
                          <div className="flex justify-between items-start">
                            <div className="flex-1">
                              <p className="font-semibold text-sm">Screening #{idx + 1}</p>
                              <p className="text-sm text-gray-600 mt-1">📄 Resume: {screening.resumeName}</p>
                              {screening.jobDescription && (
                                <p className="text-sm text-gray-600">💼 Job: {screening.jobDescription}</p>
                              )}
                              <p className="text-xs text-gray-500 mt-2">
                                📅 {new Date(screening.created_at).toLocaleString()}
                              </p>
                              <p className="text-xs text-gray-500">
                                Session: {screening.sessionId.substring(0, 12)}...
                              </p>
                            </div>
                            <div className="text-right">
                              {screening.score !== null ? (
                                <>
                                  <p className={`text-2xl font-bold ${getScoreColor(screening.score)}`}>
                                    {screening.score.toFixed(1)}
                                  </p>
                                  <span className={`inline-block px-2 py-1 rounded text-xs font-medium mt-1 ${getRecommendationBadge(screening.recommendation)}`}>
                                    {screening.recommendation?.replace(/_/g, ' ').toUpperCase()}
                                  </span>
                                </>
                              ) : (
                                <span className="badge badge-warning">In Progress</span>
                              )}
                              <p className="text-xs text-gray-500 mt-2">{screening.memoryCount} memory entries</p>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  )
}
