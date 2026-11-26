import React from 'react'
import { screeningAPI } from '../services/api'

const MEMORY_TYPES = [
  { value: 'short_term', label: 'Short-Term Memory' },
  { value: 'semantic', label: 'Semantic Memory' },
  { value: 'episodic', label: 'Episodic Memory' },
  { value: 'taxonomic', label: 'Taxonomic Memory' },
  { value: 'procedural', label: 'Procedural Memory' },
]

const TAB_TYPES = [
  { value: 'sessions', label: 'Screening Sessions' },
  { value: 'activity', label: 'Activity Log' },
]

export const MemoryManagement = () => {
  const [selectedTab, setSelectedTab] = React.useState('sessions')
  const [selectedMemory, setSelectedMemory] = React.useState('short_term')
  const [entries, setEntries] = React.useState([])
  const [sessions, setSessions] = React.useState([])
  const [loading, setLoading] = React.useState(false)
  const [error, setError] = React.useState(null)
  const [searchQuery, setSearchQuery] = React.useState('')
  const [activityLogs, setActivityLogs] = React.useState([])
  const [expandedSession, setExpandedSession] = React.useState(null)
  const [stats, setStats] = React.useState(null)
  const [expandedMemoryType, setExpandedMemoryType] = React.useState(null)
  const [memoryEntryDetails, setMemoryEntryDetails] = React.useState({})
  const [loadingMemoryDetails, setLoadingMemoryDetails] = React.useState(false)
  const [expandedEntryId, setExpandedEntryId] = React.useState(null)
  const [expandedSessionMemoryEntryId, setExpandedSessionMemoryEntryId] = React.useState(null)

  const fetchMemory = async (memoryType) => {
    try {
      setLoading(true)
      setError(null)
      const response = await screeningAPI.getMemory(memoryType)
      setEntries(response.data.data || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const fetchSessions = async () => {
    try {
      setLoading(true)
      setError(null)
      const response = await fetch('http://localhost:8000/api/sessions')
      const data = await response.json()
      setSessions(data.data || [])
      
      // Also fetch statistics
      const statsResponse = await fetch('http://localhost:8000/api/sessions/statistics')
      const statsData = await statsResponse.json()
      setStats(statsData.data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const fetchMemoryDetails = async (memoryType, entryIds) => {
    try {
      setLoadingMemoryDetails(true)
      const idString = entryIds.join(',')
      const response = await fetch(`http://localhost:8000/api/memory/entries/by-ids?memory_type=${memoryType}&entry_ids=${idString}`)
      const data = await response.json()
      setMemoryEntryDetails({ [memoryType]: data.data || [] })
    } catch (err) {
      console.error('Error fetching memory details:', err)
    } finally {
      setLoadingMemoryDetails(false)
    }
  }

  const handleMemoryTypeClick = async (memoryType, entryIds) => {
    setExpandedMemoryType(memoryType)
    if (entryIds && entryIds.length > 0) {
      await fetchMemoryDetails(memoryType, entryIds)
    }
  }

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!searchQuery.trim()) {
      fetchMemory(selectedMemory)
      return
    }

    try {
      setLoading(true)
      setError(null)
      const response = await screeningAPI.searchMemory(selectedMemory, searchQuery)
      setEntries(response.data.data || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleActivityLogFetch = async () => {
    try {
      setLoading(true)
      setError(null)
      const response = await screeningAPI.getActivityLogs(100)
      setActivityLogs(response.data.data || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleActivityLog = async () => {
    if (selectedTab === 'activity') {
      setSelectedTab('sessions')
      return
    }

    try {
      setLoading(true)
      const response = await screeningAPI.getActivityLogs(100)
      setActivityLogs(response.data.data || [])
      setSelectedTab('activity')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleClear = async () => {
    if (!window.confirm('Are you sure you want to clear ALL memory, sessions, and activity logs? This cannot be undone.')) return

    try {
      setLoading(true)
      setError(null)
      await screeningAPI.clearAllMemory()
      
      // Completely reset all state
      setEntries([])
      setActivityLogs([])
      setSessions([])
      setStats(null)
      setMemoryEntryDetails({})
      setExpandedSession(null)
      setExpandedMemoryType(null)
      setExpandedEntryId(null)
      setExpandedSessionMemoryEntryId(null)
      setSelectedMemory('short_term')
      setSelectedTab('sessions')
      
      alert('All memory, sessions, and activity logs have been cleared successfully')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  React.useEffect(() => {
    if (selectedTab === 'sessions') {
      fetchSessions()
    } else if (selectedTab === 'activity') {
      handleActivityLogFetch()
    }
  }, [selectedTab])

  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold mb-8">Memory Management</h1>

      {/* Tab Navigation */}
      <div className="card mb-8">
        <div className="flex gap-2 mb-6 border-b border-gray-200">
          {TAB_TYPES.map((tab) => (
            <button
              key={tab.value}
              onClick={() => setSelectedTab(tab.value)}
              className={`px-4 py-3 font-medium transition-colors border-b-2 ${
                selectedTab === tab.value
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="flex gap-4">
          <button
            onClick={handleClear}
            className="btn btn-danger"
          >
            Clear All Memory
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-red-100 text-red-700 rounded-lg mb-6">
          {error}
        </div>
      )}

      {/* SCREENING SESSIONS TAB */}
      {selectedTab === 'sessions' && (
        <div>
          {stats && (
            <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-8">
              <div className="card">
                <p className="text-sm text-gray-600">Total Screenings</p>
                <p className="text-3xl font-bold text-blue-600">{stats.total_sessions}</p>
              </div>
              <div className="card">
                <p className="text-sm text-gray-600">Completed</p>
                <p className="text-3xl font-bold text-green-600">{stats.completed_sessions}</p>
              </div>
              <div className="card">
                <p className="text-sm text-gray-600">In Progress</p>
                <p className="text-3xl font-bold text-yellow-600">{stats.in_progress_sessions}</p>
              </div>
              <div className="card">
                <p className="text-sm text-gray-600">Avg Score</p>
                <p className="text-3xl font-bold text-purple-600">{stats.average_score}</p>
              </div>
              <div className="card">
                <p className="text-sm text-gray-600">Unique Candidates</p>
                <p className="text-3xl font-bold text-indigo-600">{stats.unique_candidates}</p>
              </div>
            </div>
          )}

          {loading ? (
            <div className="card">Loading screening sessions...</div>
          ) : sessions.length === 0 ? (
            <div className="card text-center py-8 text-gray-500">
              No screening sessions found
            </div>
          ) : (
            <div className="space-y-4">
              <p className="text-sm text-gray-600 mb-4">Total Sessions: {sessions.length}</p>
              {sessions.map((session) => (
                <div
                  key={session.session_id}
                  className="card cursor-pointer hover:shadow-lg transition"
                  onClick={() => setExpandedSession(expandedSession === session.session_id ? null : session.session_id)}
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-3">
                        <h3 className="text-lg font-bold">{session.candidate_name}</h3>
                        <span className={`px-2 py-1 rounded text-xs font-medium ${
                          session.status === 'completed'
                            ? 'bg-green-100 text-green-800'
                            : session.status === 'in_progress'
                            ? 'bg-yellow-100 text-yellow-800'
                            : 'bg-red-100 text-red-800'
                        }`}>
                          {session.status.replace(/_/g, ' ').toUpperCase()}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mt-1">Resume: {session.resume_name}</p>
                      {session.job_description && (
                        <p className="text-sm text-gray-600">Job: {session.job_description}</p>
                      )}
                      <p className="text-xs text-gray-400 mt-2">
                        Session ID: {session.session_id.substring(0, 12)}...
                      </p>
                      <p className="text-xs text-gray-400">
                        Screened: {new Date(session.created_at).toLocaleString()}
                      </p>
                    </div>
                    <div className="text-right">
                      {session.score !== null && (
                        <>
                          <p className={`text-3xl font-bold ${
                            session.score >= 85 ? 'text-green-600'
                            : session.score >= 70 ? 'text-blue-600'
                            : session.score >= 50 ? 'text-yellow-600'
                            : 'text-red-600'
                          }`}>
                            {session.score.toFixed(1)}
                          </p>
                          <p className="text-xs text-gray-500 mt-1">Score</p>
                        </>
                      )}
                      <p className="text-sm text-gray-600 mt-3">{session.memory_count} memory entries</p>
                    </div>
                  </div>

                  {/* Expanded Session Details */}
                  {expandedSession === session.session_id && (
                    <div className="mt-6 pt-6 border-t border-gray-200 space-y-4">
                      <div>
                        <h4 className="font-bold mb-2">Memory Entries Associated</h4>
                        <div className="grid grid-cols-5 gap-2 text-sm">
                          <div 
                            className="bg-blue-50 p-2 rounded cursor-pointer hover:bg-blue-100 transition-colors"
                            onClick={(e) => { e.stopPropagation(); handleMemoryTypeClick('episodic', session.episodic_entries); }}
                          >
                            <p className="text-xs text-gray-600">Episodic</p>
                            <p className="text-lg font-bold">{session.episodic_entries?.length || 0}</p>
                            <p className="text-xs text-gray-500 mt-1">Click for details</p>
                          </div>
                          <div 
                            className="bg-green-50 p-2 rounded cursor-pointer hover:bg-green-100 transition-colors"
                            onClick={(e) => { e.stopPropagation(); handleMemoryTypeClick('semantic', session.semantic_entries); }}
                          >
                            <p className="text-xs text-gray-600">Semantic</p>
                            <p className="text-lg font-bold">{session.semantic_entries?.length || 0}</p>
                            <p className="text-xs text-gray-500 mt-1">Click for details</p>
                          </div>
                          <div 
                            className="bg-yellow-50 p-2 rounded cursor-pointer hover:bg-yellow-100 transition-colors"
                            onClick={(e) => { e.stopPropagation(); handleMemoryTypeClick('taxonomic', session.taxonomic_entries); }}
                          >
                            <p className="text-xs text-gray-600">Taxonomic</p>
                            <p className="text-lg font-bold">{session.taxonomic_entries?.length || 0}</p>
                            <p className="text-xs text-gray-500 mt-1">Click for details</p>
                          </div>
                          <div 
                            className="bg-purple-50 p-2 rounded cursor-pointer hover:bg-purple-100 transition-colors"
                            onClick={(e) => { e.stopPropagation(); handleMemoryTypeClick('procedural', session.procedural_entries); }}
                          >
                            <p className="text-xs text-gray-600">Procedural</p>
                            <p className="text-lg font-bold">{session.procedural_entries?.length || 0}</p>
                            <p className="text-xs text-gray-500 mt-1">Click for details</p>
                          </div>
                          <div 
                            className="bg-indigo-50 p-2 rounded cursor-pointer hover:bg-indigo-100 transition-colors"
                            onClick={(e) => { e.stopPropagation(); handleMemoryTypeClick('short_term', session.short_term_entries); }}
                          >
                            <p className="text-xs text-gray-600">Short-Term</p>
                            <p className="text-lg font-bold">{session.short_term_entries?.length || 0}</p>
                            <p className="text-xs text-gray-500 mt-1">Click for details</p>
                          </div>
                        </div>
                      </div>

                      {expandedMemoryType && (
                        <div className="mt-4 p-3 bg-blue-50 rounded border border-blue-200" onClick={(e) => e.stopPropagation()}>
                          <h5 className="font-bold mb-2 capitalize">{expandedMemoryType} Memory Details</h5>
                          {loadingMemoryDetails ? (
                            <p className="text-sm text-gray-600">Loading...</p>
                          ) : (
                            <>
                              {memoryEntryDetails[expandedMemoryType] && memoryEntryDetails[expandedMemoryType].length > 0 ? (
                                <div className="space-y-3 max-h-96 overflow-y-auto">
                                  {memoryEntryDetails[expandedMemoryType].map((entry, idx) => (
                                    <div 
                                      key={idx} 
                                      className="bg-white p-3 rounded text-xs border-2 border-gray-200 cursor-pointer hover:bg-blue-50 hover:border-blue-400 transition"
                                      onClick={(e) => { e.stopPropagation(); setExpandedSessionMemoryEntryId(expandedSessionMemoryEntryId === entry.id ? null : entry.id); }}
                                    >
                                      <div className="flex justify-between items-start gap-2 mb-2">
                                        <div className="flex-1">
                                          <p className="font-mono text-xs text-gray-500 font-semibold">{entry.id.substring(0, 16)}...</p>
                                          {entry.agent_id && (
                                            <div className="mt-1 inline-block">
                                              <p className="text-xs bg-purple-200 text-purple-800 px-2 py-1 rounded font-semibold">
                                                Agent: {entry.agent_id}
                                              </p>
                                            </div>
                                          )}
                                        </div>
                                        {expandedSessionMemoryEntryId === entry.id && (
                                          <span className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded whitespace-nowrap">Expanded</span>
                                        )}
                                      </div>
                                      {expandedSessionMemoryEntryId === entry.id ? (
                                        <div className="mt-3 pt-3 border-t-2 border-gray-200">
                                          <div className="mb-2">
                                            <p className="text-xs font-bold text-gray-700 mb-1">Full Entry ID:</p>
                                            <p className="font-mono text-xs text-gray-600 break-all">{entry.id}</p>
                                          </div>
                                          {entry.agent_id && (
                                            <div className="mb-2">
                                              <p className="text-xs font-bold text-gray-700 mb-1">Agent:</p>
                                              <p className="font-mono text-xs text-purple-600 bg-purple-50 p-1 rounded">{entry.agent_id}</p>
                                            </div>
                                          )}
                                          {entry.created_at && (
                                            <div className="mb-2">
                                              <p className="text-xs font-bold text-gray-700 mb-1">Created:</p>
                                              <p className="text-xs text-gray-600">{new Date(entry.created_at).toLocaleString()}</p>
                                            </div>
                                          )}
                                          <div>
                                            <p className="text-xs font-bold text-gray-700 mb-1">Content:</p>
                                            <pre className="bg-gray-50 p-2 rounded text-xs overflow-x-auto border border-gray-200 max-h-64 overflow-y-auto">
                                              {JSON.stringify(entry.content, null, 2)}
                                            </pre>
                                          </div>
                                        </div>
                                      ) : (
                                        <p className="text-gray-600 text-xs break-words line-clamp-2">
                                          {typeof entry.content === 'string' 
                                            ? entry.content 
                                            : entry.content?.summary || JSON.stringify(entry.content).substring(0, 100)}...
                                        </p>
                                      )}
                                    </div>
                                  ))}
                                </div>
                              ) : (
                                <p className="text-sm text-gray-600">No entries found</p>
                              )}
                              <button 
                                onClick={(e) => { e.stopPropagation(); setExpandedMemoryType(null); setExpandedSessionMemoryEntryId(null); }}
                                className="btn btn-sm btn-ghost mt-2"
                              >
                                Close
                              </button>
                            </>
                          )}
                        </div>
                      )}

                      {session.recommendation && (
                        <div>
                          <h4 className="font-bold mb-2">Recommendation</h4>
                          <span className="badge badge-info">{session.recommendation.replace(/_/g, ' ').toUpperCase()}</span>
                        </div>
                      )}

                      {session.evaluation_details && (
                        <div>
                          <h4 className="font-bold mb-2">Evaluation Details</h4>
                          <pre className="bg-gray-50 p-3 rounded text-xs overflow-x-auto">
                            {JSON.stringify(session.evaluation_details, null, 2).substring(0, 500)}...
                          </pre>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ACTIVITY LOG TAB */}
      {selectedTab === 'activity' && (
        <div>
          {loading ? (
            <div className="text-center py-8 text-gray-500">Loading activity logs...</div>
          ) : activityLogs.length === 0 ? (
            <div className="card text-center py-12">
              <p className="text-gray-500 text-lg">No activity logs found</p>
              <p className="text-gray-400 text-sm mt-2">Activity logs will appear here as screening sessions are processed</p>
            </div>
          ) : (
            <div>
              <div className="card mb-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Total Activity Logs</p>
                    <p className="text-3xl font-bold text-blue-600">{activityLogs.length}</p>
                  </div>
                  <div className="text-right text-sm text-gray-500">
                    <p>Latest: {activityLogs.length > 0 ? new Date(activityLogs[0].timestamp).toLocaleString() : '-'}</p>
                  </div>
                </div>
              </div>

              <div className="space-y-3">
                {activityLogs.map((log, i) => {
                  const memoryTypeColors = {
                    episodic: 'bg-blue-50 border-l-4 border-blue-500',
                    semantic: 'bg-purple-50 border-l-4 border-purple-500',
                    taxonomic: 'bg-green-50 border-l-4 border-green-500',
                    procedural: 'bg-orange-50 border-l-4 border-orange-500',
                    short_term: 'bg-yellow-50 border-l-4 border-yellow-500',
                  }
                  
                  const memoryTypeLabels = {
                    episodic: 'Episodic',
                    semantic: 'Semantic',
                    taxonomic: 'Taxonomic',
                    procedural: 'Procedural',
                    short_term: 'Short-Term',
                  }

                  const badgeColors = {
                    episodic: 'badge-info',
                    semantic: 'badge-primary',
                    taxonomic: 'badge-success',
                    procedural: 'badge-warning',
                    short_term: 'badge-secondary',
                  }

                  return (
                    <div
                      key={i}
                      className={`card p-4 ${memoryTypeColors[log.memory_type] || 'bg-gray-50'} hover:shadow-md transition-shadow`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-3 mb-2">
                            <span className={`badge ${badgeColors[log.memory_type] || 'badge-info'}`}>
                              {memoryTypeLabels[log.memory_type] || log.memory_type}
                            </span>
                            <span className="text-xs font-semibold text-gray-600 uppercase tracking-wider">
                              {log.action}
                            </span>
                            {log.agent_id && (
                              <span className="text-xs bg-white px-2 py-1 rounded text-gray-700 font-mono">
                                {log.agent_id}
                              </span>
                            )}
                          </div>
                          <div className="flex items-center gap-2">
                            <p className="text-xs text-gray-500 font-mono">
                              ID: {log.entry_id}
                            </p>
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="text-xs text-gray-600">
                            {new Date(log.timestamp).toLocaleString()}
                          </p>
                        </div>
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
