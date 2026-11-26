import React, { createContext, useState, useCallback } from 'react'

export const LiveFlowContext = createContext()

export const LiveFlowProvider = ({ children }) => {
  const [liveScreeningData, setLiveScreeningData] = useState(null)
  const [isLiveScreening, setIsLiveScreening] = useState(false)
  const [currentStage, setCurrentStage] = useState(0)
  const [stageHistory, setStageHistory] = useState([])

  const startLiveScreening = useCallback((sessionId, jobId) => {
    setIsLiveScreening(true)
    setCurrentStage(0)
    setStageHistory([])
    setLiveScreeningData({
      sessionId,
      jobId,
      startTime: new Date(),
      status: 'processing'
    })
  }, [])

  const updateStage = useCallback((stageIndex, stageData) => {
    setCurrentStage(stageIndex)
    setStageHistory(prev => [
      ...prev,
      {
        stageIndex,
        stageName: stageData.name,
        timestamp: new Date(),
        data: stageData
      }
    ])
  }, [])

  const completeLiveScreening = useCallback((resultData) => {
    setIsLiveScreening(false)
    setLiveScreeningData(prev => ({
      ...prev,
      status: 'completed',
      result: resultData,
      endTime: new Date()
    }))
  }, [])

  const resetLiveScreening = useCallback(() => {
    setIsLiveScreening(false)
    setCurrentStage(0)
    setStageHistory([])
    setLiveScreeningData(null)
  }, [])

  return (
    <LiveFlowContext.Provider
      value={{
        liveScreeningData,
        isLiveScreening,
        currentStage,
        stageHistory,
        startLiveScreening,
        updateStage,
        completeLiveScreening,
        resetLiveScreening
      }}
    >
      {children}
    </LiveFlowContext.Provider>
  )
}

export const useLiveFlow = () => {
  const context = React.useContext(LiveFlowContext)
  if (!context) {
    throw new Error('useLiveFlow must be used within LiveFlowProvider')
  }
  return context
}
