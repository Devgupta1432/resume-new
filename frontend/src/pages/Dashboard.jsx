import React from 'react'
import { screeningAPI } from '../services/api'

export const Dashboard = () => {
  const [stats, setStats] = React.useState({
    totalScreenings: 0,
    totalCandidates: 0,
    averageScore: 0,
    memoryEntries: 0,
  })
  const [loading, setLoading] = React.useState(true)
  const [error, setError] = React.useState(null)

  React.useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true)
        
        // Get memory stats
        const memoryResponse = await screeningAPI.getActivityLogs(10)
        
        setStats({
          totalScreenings: memoryResponse.data.total_logs || 0,
          totalCandidates: 0,
          averageScore: 0,
          memoryEntries: memoryResponse.data.total_logs || 0,
        })
        setError(null)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    fetchStats()
  }, [])

  if (loading) return <div className="p-8">Loading...</div>
  if (error) return <div className="p-8 text-red-600">Error: {error}</div>

  const cards = [
    {
      title: 'Total Screenings',
      value: stats.totalScreenings,
      color: 'blue',
    },
    {
      title: 'Total Candidates',
      value: stats.totalCandidates,
      color: 'green',
    },
    {
      title: 'Average Score',
      value: stats.averageScore.toFixed(1),
      color: 'purple',
    },
    {
      title: 'Memory Entries',
      value: stats.memoryEntries,
      color: 'orange',
    },
  ]

  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold mb-8">Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {cards.map((card) => (
          <div key={card.title} className="card">
            <h3 className="text-gray-500 text-sm font-medium">{card.title}</h3>
            <p className={`text-3xl font-bold mt-2 text-${card.color}-600`}>
              {card.value}
            </p>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 className="text-2xl font-bold mb-4">Welcome to Resume Screening Platform</h2>
        <p className="text-gray-600 mb-4">
          This AI-powered platform uses multi-agent orchestration to screen and evaluate resumes
          against job descriptions. The system leverages five types of memory to improve decision-making.
        </p>
        <ul className="list-disc list-inside space-y-2 text-gray-600">
          <li>Upload resumes and job descriptions</li>
          <li>AI agents analyze and score candidates</li>
          <li>View detailed evaluations and memory records</li>
          <li>Manage agent workflows and memory</li>
        </ul>
      </div>
    </div>
  )
}
