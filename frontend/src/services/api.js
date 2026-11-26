import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const screeningAPI = {
  // Screening endpoints
  screenSingleResume: async (resumeFile, jobDescription) => {
    const formData = new FormData()
    formData.append('resume_file', resumeFile)
    formData.append('job_description', jobDescription)
    
    return api.post('/screen/single', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  screenBatchResumes: async (resumeFiles, jobDescription) => {
    const formData = new FormData()
    resumeFiles.forEach((file) => {
      formData.append('resume_files', file)
    })
    formData.append('job_description', jobDescription)
    
    return api.post('/screen/batch', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  // Status and tracking endpoints
  getScreeningStatus: async (sessionId) => {
    return api.get(`/screening/status/${sessionId}`)
  },

  getActiveScreenings: async () => {
    return api.get('/screening/active-sessions')
  },

  // Memory endpoints
  getMemory: async (memoryType) => {
    return api.get(`/memory/${memoryType}`)
  },

  searchMemory: async (memoryType, query) => {
    return api.get(`/memory/${memoryType}/search`, { params: { query } })
  },

  getActivityLogs: async (limit = 100) => {
    return api.get('/memory/activity/logs', { params: { limit } })
  },

  clearAllMemory: async () => {
    return api.delete('/memory/clear')
  },

  // Agent endpoints
  getAgents: async () => {
    return api.get('/agents')
  },
}

export default api
