import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Play, Pause, RotateCcw, Zap, AlertCircle, ArrowLeft } from 'lucide-react'
import { useLiveFlow } from '../context/LiveFlowContext'
import { screeningAPI } from '../services/api'

export const LiveFlow = () => {
  const navigate = useNavigate()
  const { liveScreeningData, isLiveScreening, resetLiveScreening } = useLiveFlow()
  
  const [isAnimating, setIsAnimating] = useState(false)
  const [currentDot, setCurrentDot] = useState(0)
  const [speed, setSpeed] = useState(1)
  const [pollingInterval, setPollingInterval] = useState(null)
  const [error, setError] = useState(null)
  const [displayedStage, setDisplayedStage] = useState(0)
  const [statusData, setStatusData] = useState(null)
  const [isCompleted, setIsCompleted] = useState(false)
  const [stageHistory, setStageHistory] = useState([])

  // Debug logging
  useEffect(() => {
    console.log('LiveFlow mounted - isLiveScreening:', isLiveScreening, 'sessionId:', liveScreeningData?.sessionId)
  }, [isLiveScreening, liveScreeningData])

  // Animation stages for the workflow
  const stages = [
    {
      id: 'input',
      name: 'Input',
      description: 'Resume & Job Description uploaded',
      x: 50,
      y: 150,
      color: '#2196F3',
      icon: '📁',
      duration: 1
    },
    {
      id: 'resume_parser',
      name: 'Resume Parser',
      description: 'Extracting candidate information',
      x: 220,
      y: 150,
      color: '#9C27B0',
      icon: '👤',
      duration: 2
    },
    {
      id: 'job_analyzer',
      name: 'Job Analyzer',
      description: 'Analyzing job requirements',
      x: 390,
      y: 150,
      color: '#FF9800',
      icon: '🎯',
      duration: 2
    },
    {
      id: 'skill_mapper',
      name: 'Skill Mapper',
      description: 'Mapping skills and taxonomies',
      x: 560,
      y: 150,
      color: '#4CAF50',
      icon: '🗂️',
      duration: 2
    },
    {
      id: 'screening',
      name: 'Screening',
      description: 'Initial match evaluation',
      x: 730,
      y: 150,
      color: '#E91E63',
      icon: '⚖️',
      duration: 2
    },
    {
      id: 'evaluation',
      name: 'Evaluation',
      description: 'Detailed analysis and scoring',
      x: 900,
      y: 150,
      color: '#00BCD4',
      icon: '📊',
      duration: 2
    },
    {
      id: 'recommendation',
      name: 'Recommendation',
      description: 'Making final decision',
      x: 1070,
      y: 150,
      color: '#F44336',
      icon: '🏆',
      duration: 2
    },
    {
      id: 'output',
      name: 'Results',
      description: 'Sending results to UI',
      x: 1240,
      y: 150,
      color: '#00AA00',
      icon: '✅',
      duration: 1
    }
  ]

  // Start polling when screening begins
  useEffect(() => {
    if (!isLiveScreening || !liveScreeningData?.sessionId) return

    setIsAnimating(true)
    setDisplayedStage(0)
    setCurrentDot(0)
    setError(null)
    setIsCompleted(false)

    // Poll for status updates
    const interval = setInterval(async () => {
      try {
        const response = await screeningAPI.getScreeningStatus(liveScreeningData.sessionId)
        const data = response.data?.data || response.data
        
        setStatusData(data)
        
        // Update displayed stage based on current_stage_index
        if (data.current_stage_index >= 0) {
          const stageIndex = Math.min(data.current_stage_index, stages.length - 1)
          setDisplayedStage(stageIndex)
          setCurrentDot((stageIndex / (stages.length - 1)) || 0)
        }

        // Check if screening is completed
        if (data.status === 'completed') {
          setIsAnimating(false)
          setDisplayedStage(stages.length - 1)
          setCurrentDot(1)
          setIsCompleted(true)
          clearInterval(interval)
        } else if (data.status === 'error') {
          setError(data.error || 'An error occurred during screening')
          setIsAnimating(false)
          clearInterval(interval)
        }
      } catch (err) {
        console.log('Polling error:', err.message)
        // Keep polling even if there's an error
      }
    }, 1000)

    setPollingInterval(interval)

    return () => clearInterval(interval)
  }, [isLiveScreening, liveScreeningData?.sessionId, stages.length])

  // Animation loop for dot movement
  useEffect(() => {
    if (!isAnimating) return

    const totalDuration = stages.reduce((sum, stage) => sum + stage.duration, 0) * (10 / speed)
    let currentTime = 0

    const animationInterval = setInterval(() => {
      currentTime += 100 / speed
      let elapsedInStages = 0
      let newDot = 0

      for (let i = 0; i < stages.length; i++) {
        const stageDuration = stages[i].duration * (10 / speed)
        if (currentTime < elapsedInStages + stageDuration) {
          newDot = (currentTime - elapsedInStages) / stageDuration
          break
        }
        elapsedInStages += stageDuration
      }

      setCurrentDot(newDot)

      if (currentTime >= totalDuration) {
        setIsAnimating(false)
        setCurrentDot(1)
      }
    }, 100)

    return () => clearInterval(animationInterval)
  }, [isAnimating, speed])

  // Update stage history from status data
  useEffect(() => {
    if (statusData?.stages && Array.isArray(statusData.stages)) {
      const history = statusData.stages.map((stage, idx) => ({
        stageIndex: idx,
        stageName: stage.name || `Stage ${idx + 1}`,
        timestamp: new Date(stage.timestamp || Date.now())
      }))
      setStageHistory(history)
    }
  }, [statusData])

  const handlePlay = () => {
    if (!isLiveScreening) {
      setError('No active screening. Start a screening from the Resume Screening page.')
      return
    }
    setIsAnimating(true)
  }

  const handlePause = () => {
    setIsAnimating(false)
  }

  const handleReset = () => {
    resetLiveScreening()
    setIsAnimating(false)
    setDisplayedStage(0)
    setCurrentDot(0)
    setError(null)
  }

  const handleGoToScreening = () => {
    navigate('/screening')
  }

  // Calculate dot position (interpolation between current and next stage)
  const getDotPosition = () => {
    const currentStageData = stages[displayedStage]
    const nextStageData = stages[displayedStage + 1] || currentStageData

    const x = currentStageData.x + (nextStageData.x - currentStageData.x) * currentDot
    const y = currentStageData.y + (nextStageData.y - currentStageData.y) * currentDot

    return { x, y }
  }

  const dotPos = getDotPosition()
  const progress = ((displayedStage + currentDot) / stages.length) * 100

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="flex items-center gap-4 mb-6">
        <button
          onClick={() => navigate('/screening')}
          className="flex items-center gap-2 px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
        >
          <ArrowLeft size={20} /> Back to Screening
        </button>
      </div>
      
      <h1 className="text-4xl font-bold mb-2 text-gray-900 flex items-center gap-3">
        <Zap className="text-yellow-500" size={40} />
        Live Flow Visualization
      </h1>
      <p className="text-gray-600 mb-8">Real-time animation of the resume screening workflow</p>

      {!isLiveScreening && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-8">
          <div className="flex items-start gap-3">
            <AlertCircle className="text-blue-600 mt-1" size={24} />
            <div>
              <h3 className="font-semibold text-blue-900 mb-2">No Active Screening</h3>
              <p className="text-blue-800 mb-4">Start a screening from the Resume Screening page to see the live flow visualization.</p>
              <button
                onClick={handleGoToScreening}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                Go to Resume Screening →
              </button>
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8 text-red-800 flex items-start gap-3">
          <AlertCircle size={20} className="mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {isLiveScreening && statusData && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-8 text-green-800 flex items-start gap-3">
          <span>✓ Screening in progress: {statusData.status}</span>
        </div>
      )}

      {/* Controls */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <button
            onClick={handlePlay}
            disabled={!isLiveScreening || isAnimating}
            className="flex items-center gap-2 px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 disabled:bg-gray-400 transition-colors"
          >
            <Play size={20} /> Play
          </button>

          <button
            onClick={handlePause}
            disabled={!isAnimating}
            className="flex items-center gap-2 px-4 py-2 bg-yellow-500 text-white rounded-lg hover:bg-yellow-600 disabled:bg-gray-400 transition-colors"
          >
            <Pause size={20} /> Pause
          </button>

          <button
            onClick={handleReset}
            className="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
          >
            <RotateCcw size={20} /> Reset
          </button>

          <button
            onClick={handleGoToScreening}
            className="flex items-center gap-2 px-4 py-2 bg-purple-500 text-white rounded-lg hover:bg-purple-600 transition-colors"
          >
            <Zap size={20} /> Start Screening
          </button>
        </div>

        {/* Speed Control */}
        <div className="mt-4 flex items-center gap-4">
          <label className="font-semibold text-gray-700">Animation Speed:</label>
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-600">0.5x</span>
            <input
              type="range"
              min="0.5"
              max="3"
              step="0.5"
              value={speed}
              onChange={e => setSpeed(parseFloat(e.target.value))}
              className="w-32 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <span className="text-sm text-gray-600">3x</span>
            <span className="ml-4 font-bold text-blue-600">{speed}x</span>
          </div>
        </div>

        {/* Progress bar */}
        {isLiveScreening && (
          <div className="mt-4">
            <div className="flex justify-between items-center mb-2">
              <label className="font-semibold text-gray-700">Progress:</label>
              <span className="text-sm font-bold text-blue-600">{Math.round(progress)}%</span>
            </div>
            <div className="w-full h-3 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-blue-500 via-green-500 to-purple-500 transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {/* Session info */}
        {liveScreeningData && (
          <div className="mt-4 p-3 bg-gray-50 rounded-lg text-sm text-gray-700">
            <div className="grid grid-cols-2 gap-2">
              <div><span className="font-semibold">Session ID:</span> {liveScreeningData.sessionId}</div>
              <div><span className="font-semibold">Status:</span> {liveScreeningData.status}</div>
              <div><span className="font-semibold">Started:</span> {new Date(liveScreeningData.startTime).toLocaleTimeString()}</div>
              {liveScreeningData.endTime && <div><span className="font-semibold">Completed:</span> {new Date(liveScreeningData.endTime).toLocaleTimeString()}</div>}
            </div>
          </div>
        )}
      </div>

      {/* Main Workflow Visualization */}
      <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
        <svg viewBox="0 0 1400 600" className="w-full border border-gray-200 rounded-lg bg-gradient-to-b from-gray-50 to-white">
          {/* Title */}
          <text x="700" y="30" fontSize="20" fontWeight="bold" textAnchor="middle" fill="#333">
            Resume Screening Workflow - Live Animation
          </text>

          {/* Stage nodes */}
          {stages.map((stage, index) => (
            <g key={stage.id}>
              {/* Connection line to next stage */}
              {index < stages.length - 1 && (
                <line
                  x1={stage.x}
                  y1={stage.y}
                  x2={stages[index + 1].x}
                  y2={stages[index + 1].y}
                  stroke={displayedStage >= index ? '#4CAF50' : '#ccc'}
                  strokeWidth="3"
                  strokeDasharray={displayedStage > index ? '0' : '5,5'}
                  opacity={displayedStage >= index ? 1 : 0.5}
                />
              )}

              {/* Stage circle */}
              <circle
                cx={stage.x}
                cy={stage.y}
                r="40"
                fill={displayedStage >= index ? stage.color : '#f0f0f0'}
                stroke={stage.color}
                strokeWidth="2"
                opacity={displayedStage >= index ? 1 : 0.5}
              />

              {/* Icon */}
              <text
                x={stage.x}
                y={stage.y}
                fontSize="24"
                textAnchor="middle"
                dominantBaseline="middle"
                fill={displayedStage >= index ? 'white' : '#999'}
              >
                {stage.icon}
              </text>

              {/* Stage name */}
              <text
                x={stage.x}
                y={stage.y + 70}
                fontSize="12"
                fontWeight="bold"
                textAnchor="middle"
                fill={displayedStage >= index ? stage.color : '#999'}
              >
                {stage.name}
              </text>

              {/* Stage description */}
              <text
                x={stage.x}
                y={stage.y + 90}
                fontSize="10"
                textAnchor="middle"
                fill={displayedStage >= index ? '#333' : '#ccc'}
              >
                {stage.description}
              </text>

              {/* Completion checkmark */}
              {displayedStage > index && (
                <circle
                  cx={stage.x + 35}
                  cy={stage.y - 35}
                  r="12"
                  fill="#4CAF50"
                  opacity="0.9"
                />
              )}
              {displayedStage > index && (
                <text
                  x={stage.x + 35}
                  y={stage.y - 30}
                  fontSize="16"
                  textAnchor="middle"
                  dominantBaseline="middle"
                  fill="white"
                  fontWeight="bold"
                >
                  ✓
                </text>
              )}
            </g>
          ))}

          {/* Animated dot */}
          <g>
            {/* Glow effect */}
            <circle
              cx={dotPos.x}
              cy={dotPos.y}
              r="30"
              fill="none"
              stroke="#4CAF50"
              strokeWidth="1"
              opacity="0.3"
            >
              <animate
                attributeName="r"
                from="20"
                to="40"
                dur="1s"
                repeatCount="indefinite"
              />
              <animate
                attributeName="opacity"
                from="0.6"
                to="0"
                dur="1s"
                repeatCount="indefinite"
              />
            </circle>

            {/* Main dot with shadow */}
            <defs>
              <filter id="dotShadow">
                <feDropShadow dx="2" dy="2" stdDeviation="3" floodOpacity="0.3" />
              </filter>
              <radialGradient id="dotGradient">
                <stop offset="0%" stopColor="#4CAF50" />
                <stop offset="100%" stopColor="#2E7D32" />
              </radialGradient>
            </defs>

            <circle
              cx={dotPos.x}
              cy={dotPos.y}
              r="15"
              fill="url(#dotGradient)"
              filter="url(#dotShadow)"
              opacity="0.95"
            />

            <circle
              cx={dotPos.x}
              cy={dotPos.y}
              r="15"
              fill="none"
              stroke="#4CAF50"
              strokeWidth="2"
              opacity="0.5"
            >
              <animate
                attributeName="stroke-width"
                from="1"
                to="4"
                dur="1s"
                repeatCount="indefinite"
              />
              <animate
                attributeName="opacity"
                from="0.8"
                to="0"
                dur="1s"
                repeatCount="indefinite"
              />
            </circle>
          </g>
        </svg>

        {/* Current Stage Info */}
        <div className="mt-6 p-4 bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg border border-blue-200">
          <h3 className="font-bold text-lg mb-2 text-gray-900">
            {isLiveScreening ? `Current Stage: ${stages[displayedStage]?.name}` : 'No active screening'}
          </h3>
          {isLiveScreening && (
            <p className="text-gray-700">{stages[displayedStage]?.description}</p>
          )}
        </div>
      </div>

      {/* Stage History */}
      {stageHistory.length > 0 && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold mb-4 text-gray-900">Stage History</h2>
          <div className="space-y-3">
            {stageHistory.map((entry, idx) => (
              <div key={idx} className="p-3 bg-gray-50 rounded-lg border border-gray-200">
                <div className="flex justify-between items-start">
                  <div>
                    <p className="font-semibold text-gray-900">Stage {entry.stageIndex + 1}: {entry.stageName}</p>
                    <p className="text-sm text-gray-600">{entry.timestamp.toLocaleTimeString()}</p>
                  </div>
                  <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-semibold">Completed</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
