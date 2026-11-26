import React from 'react'
import { Menu, X } from 'lucide-react'

export const Navbar = ({ title = 'Resume Screening Platform' }) => {
  const [isOpen, setIsOpen] = React.useState(false)

  return (
    <nav className="bg-blue-600 text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          <h1 className="text-xl font-bold">{title}</h1>
          
          <button
            onClick={() => setIsOpen(!isOpen)}
            className="md:hidden"
          >
            {isOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
      </div>
    </nav>
  )
}
