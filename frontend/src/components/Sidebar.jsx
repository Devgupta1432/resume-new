import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Home, FileText, Brain, Database, Settings } from 'lucide-react'

export const Sidebar = () => {
  const location = useLocation()

  const menuItems = [
    { path: '/', label: 'Dashboard', icon: Home },
    { path: '/screening', label: 'Resume Screening', icon: FileText },
    { path: '/agents', label: 'AI Agents', icon: Brain },
    { path: '/memory', label: 'Memory Management', icon: Database },
    { path: '/settings', label: 'Settings', icon: Settings },
  ]

  return (
    <aside className="bg-gray-900 text-white w-64 min-h-screen p-4">
      <div className="mb-8">
        <h2 className="text-2xl font-bold">Resume AI</h2>
        <p className="text-sm text-gray-400">Screening Platform</p>
      </div>

      <nav className="space-y-2">
        {menuItems.map(({ path, label, icon: Icon }) => (
          <Link
            key={path}
            to={path}
            className={`flex items-center space-x-3 px-4 py-2 rounded-lg transition-colors ${
              location.pathname === path
                ? 'bg-blue-600 text-white'
                : 'text-gray-300 hover:bg-gray-800'
            }`}
          >
            <Icon size={20} />
            <span>{label}</span>
          </Link>
        ))}
      </nav>
    </aside>
  )
}
