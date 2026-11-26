import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Navbar } from './components/Navbar'
import { Sidebar } from './components/Sidebar'
import { Dashboard } from './pages/Dashboard'
import { ResumeScreening } from './pages/ResumeScreening'
import { MemoryManagement } from './pages/MemoryManagement'
import { AgentsPage } from './pages/AgentsPage'
import './index.css'

function App() {
  return (
    <Router>
      <Navbar />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 overflow-auto">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/screening" element={<ResumeScreening />} />
            <Route path="/memory" element={<MemoryManagement />} />
            <Route path="/agents" element={<AgentsPage />} />
            <Route path="/settings" element={
              <div className="p-8">
                <h1 className="text-4xl font-bold mb-8">Settings</h1>
                <p className="text-gray-600">Settings page coming soon...</p>
              </div>
            } />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
