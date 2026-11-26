import React from 'react'
import { screeningAPI } from '../services/api'

export const AgentsPage = () => {
  const [agents, setAgents] = React.useState([])
  const [loading, setLoading] = React.useState(true)
  const [error, setError] = React.useState(null)

  React.useEffect(() => {
    const fetchAgents = async () => {
      try {
        setLoading(true)
        const response = await screeningAPI.getAgents()
        setAgents(response.data.data || [])
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    fetchAgents()
  }, [])

  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold mb-8">AI Agents</h1>

      {loading && <div>Loading...</div>}
      {error && <div className="text-red-600">Error: {error}</div>}

      {!loading && !error && (
        <div className="space-y-6">
          {agents.map((agent) => (
            <div key={agent.id} className="card">
              <div className="mb-4">
                <h2 className="text-2xl font-bold">{agent.name}</h2>
                <p className="text-gray-600 text-sm">{agent.id}</p>
              </div>

              <p className="text-gray-700 mb-4">{agent.description}</p>

              <div className="bg-blue-50 p-4 rounded-lg">
                <p className="text-sm font-medium text-gray-600">Role</p>
                <p className="text-lg font-semibold text-blue-700">{agent.role}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
