import React from 'react'

export const Architecture = () => {
  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <h1 className="text-4xl font-bold mb-2">System Architecture</h1>
      <p className="text-gray-600 mb-8">Complete overview of the Agentic Resume Screening Platform</p>

      {/* Architecture Diagram */}
      <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
        <svg viewBox="0 0 1200 800" className="w-full border border-gray-200 rounded-lg">
          {/* Top Layer - User Interface */}
          <rect x="50" y="20" width="1100" height="80" fill="#E3F2FD" stroke="#2196F3" strokeWidth="2" rx="8"/>
          <text x="600" y="65" fontSize="24" fontWeight="bold" textAnchor="middle" fill="#1565C0">
            User Interface Layer
          </text>

          {/* UI Components */}
          <g>
            {/* Dashboard */}
            <rect x="80" y="20" width="140" height="60" fill="#2196F3" stroke="#1565C0" strokeWidth="2" rx="4"/>
            <text x="150" y="55" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Dashboard</text>

            {/* Resume Screening */}
            <rect x="250" y="20" width="140" height="60" fill="#2196F3" stroke="#1565C0" strokeWidth="2" rx="4"/>
            <text x="320" y="55" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Resume Screening</text>

            {/* Candidates */}
            <rect x="420" y="20" width="140" height="60" fill="#2196F3" stroke="#1565C0" strokeWidth="2" rx="4"/>
            <text x="490" y="55" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Candidates</text>

            {/* AI Agents */}
            <rect x="590" y="20" width="140" height="60" fill="#2196F3" stroke="#1565C0" strokeWidth="2" rx="4"/>
            <text x="660" y="55" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">AI Agents</text>

            {/* Memory Management */}
            <rect x="760" y="20" width="140" height="60" fill="#2196F3" stroke="#1565C0" strokeWidth="2" rx="4"/>
            <text x="830" y="55" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Memory Mgmt</text>

            {/* Settings */}
            <rect x="930" y="20" width="140" height="60" fill="#2196F3" stroke="#1565C0" strokeWidth="2" rx="4"/>
            <text x="1000" y="55" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Settings</text>
          </g>

          {/* Arrows from UI to API */}
          <g stroke="#666" strokeWidth="2" fill="none" markerEnd="url(#arrowhead)">
            <path d="M 150 80 L 150 120"/>
            <path d="M 320 80 L 320 120"/>
            <path d="M 490 80 L 490 120"/>
            <path d="M 660 80 L 660 120"/>
            <path d="M 830 80 L 830 120"/>
            <path d="M 1000 80 L 1000 120"/>
          </g>

          {/* Middle Layer - API Gateway */}
          <rect x="50" y="120" width="1100" height="80" fill="#FFF3E0" stroke="#FF9800" strokeWidth="2" rx="8"/>
          <text x="600" y="165" fontSize="24" fontWeight="bold" textAnchor="middle" fill="#E65100">
            FastAPI Layer
          </text>

          {/* Agents Layer */}
          <rect x="50" y="220" width="1100" height="140" fill="#F3E5F5" stroke="#9C27B0" strokeWidth="2" rx="8"/>
          <text x="600" y="245" fontSize="20" fontWeight="bold" textAnchor="middle" fill="#6A1B9A">
            Multi-Agent Orchestration Layer
          </text>

          {/* Individual Agents */}
          <g>
            {/* Orchestrator */}
            <rect x="80" y="260" width="150" height="80" fill="#9C27B0" stroke="#6A1B9A" strokeWidth="2" rx="4"/>
            <text x="155" y="285" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Orchestrator</text>
            <text x="155" y="310" fontSize="10" textAnchor="middle" fill="white">Coordinates all</text>
            <text x="155" y="325" fontSize="10" textAnchor="middle" fill="white">screening tasks</text>

            {/* Resume Parser */}
            <rect x="260" y="260" width="150" height="80" fill="#9C27B0" stroke="#6A1B9A" strokeWidth="2" rx="4"/>
            <text x="335" y="285" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Resume Parser</text>
            <text x="335" y="310" fontSize="10" textAnchor="middle" fill="white">Extracts resume</text>
            <text x="335" y="325" fontSize="10" textAnchor="middle" fill="white">information</text>

            {/* Job Analyzer */}
            <rect x="440" y="260" width="150" height="80" fill="#9C27B0" stroke="#6A1B9A" strokeWidth="2" rx="4"/>
            <text x="515" y="285" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Job Analyzer</text>
            <text x="515" y="310" fontSize="10" textAnchor="middle" fill="white">Analyzes job</text>
            <text x="515" y="325" fontSize="10" textAnchor="middle" fill="white">requirements</text>

            {/* Screening Agent */}
            <rect x="620" y="260" width="150" height="80" fill="#9C27B0" stroke="#6A1B9A" strokeWidth="2" rx="4"/>
            <text x="695" y="285" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Screening Agent</text>
            <text x="695" y="310" fontSize="10" textAnchor="middle" fill="white">Evaluates match</text>
            <text x="695" y="325" fontSize="10" textAnchor="middle" fill="white">score</text>

            {/* Evaluation Agent */}
            <rect x="800" y="260" width="150" height="80" fill="#9C27B0" stroke="#6A1B9A" strokeWidth="2" rx="4"/>
            <text x="875" y="285" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Evaluation Agent</text>
            <text x="875" y="310" fontSize="10" textAnchor="middle" fill="white">Detailed analysis</text>
            <text x="875" y="325" fontSize="10" textAnchor="middle" fill="white">& scoring</text>

            {/* Recommendation */}
            <rect x="980" y="260" width="150" height="80" fill="#9C27B0" stroke="#6A1B9A" strokeWidth="2" rx="4"/>
            <text x="1055" y="285" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Recommendation</text>
            <text x="1055" y="310" fontSize="10" textAnchor="middle" fill="white">Final decision</text>
            <text x="1055" y="325" fontSize="10" textAnchor="middle" fill="white">making</text>
          </g>

          {/* Arrows to Memory */}
          <g stroke="#666" strokeWidth="2" fill="none" markerEnd="url(#arrowhead)">
            <path d="M 155 340 L 155 380"/>
            <path d="M 335 340 L 335 380"/>
            <path d="M 515 340 L 515 380"/>
            <path d="M 695 340 L 695 380"/>
            <path d="M 875 340 L 875 380"/>
            <path d="M 1055 340 L 1055 380"/>
          </g>

          {/* Memory Layer */}
          <rect x="50" y="380" width="1100" height="140" fill="#E8F5E9" stroke="#4CAF50" strokeWidth="2" rx="8"/>
          <text x="600" y="405" fontSize="20" fontWeight="bold" textAnchor="middle" fill="#2E7D32">
            Memory Management System
          </text>

          {/* Memory Types */}
          <g>
            {/* Episodic */}
            <rect x="80" y="420" width="140" height="80" fill="#4CAF50" stroke="#2E7D32" strokeWidth="2" rx="4"/>
            <text x="150" y="445" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Episodic</text>
            <text x="150" y="465" fontSize="9" textAnchor="middle" fill="white">Session events</text>
            <text x="150" y="480" fontSize="9" textAnchor="middle" fill="white">& interactions</text>

            {/* Semantic */}
            <rect x="250" y="420" width="140" height="80" fill="#4CAF50" stroke="#2E7D32" strokeWidth="2" rx="4"/>
            <text x="320" y="445" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Semantic</text>
            <text x="320" y="465" fontSize="9" textAnchor="middle" fill="white">Job & candidate</text>
            <text x="320" y="480" fontSize="9" textAnchor="middle" fill="white">knowledge</text>

            {/* Taxonomic */}
            <rect x="420" y="420" width="140" height="80" fill="#4CAF50" stroke="#2E7D32" strokeWidth="2" rx="4"/>
            <text x="490" y="445" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Taxonomic</text>
            <text x="490" y="465" fontSize="9" textAnchor="middle" fill="white">Skills & domains</text>
            <text x="490" y="480" fontSize="9" textAnchor="middle" fill="white">classification</text>

            {/* Procedural */}
            <rect x="590" y="420" width="140" height="80" fill="#4CAF50" stroke="#2E7D32" strokeWidth="2" rx="4"/>
            <text x="660" y="445" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Procedural</text>
            <text x="660" y="465" fontSize="9" textAnchor="middle" fill="white">Screening process</text>
            <text x="660" y="480" fontSize="9" textAnchor="middle" fill="white">workflows</text>

            {/* Short-term */}
            <rect x="760" y="420" width="140" height="80" fill="#4CAF50" stroke="#2E7D32" strokeWidth="2" rx="4"/>
            <text x="830" y="445" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Short-Term</text>
            <text x="830" y="465" fontSize="9" textAnchor="middle" fill="white">Temporary data</text>
            <text x="830" y="480" fontSize="9" textAnchor="middle" fill="white">& cache</text>

            {/* Activity Log */}
            <rect x="930" y="420" width="140" height="80" fill="#4CAF50" stroke="#2E7D32" strokeWidth="2" rx="4"/>
            <text x="1000" y="445" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Activity Log</text>
            <text x="1000" y="465" fontSize="9" textAnchor="middle" fill="white">All memory</text>
            <text x="1000" y="480" fontSize="9" textAnchor="middle" fill="white">operations</text>
          </g>

          {/* Arrows to Database */}
          <g stroke="#666" strokeWidth="2" fill="none" markerEnd="url(#arrowhead)">
            <path d="M 150 500 L 150 540"/>
            <path d="M 320 500 L 320 540"/>
            <path d="M 490 500 L 490 540"/>
            <path d="M 660 500 L 660 540"/>
            <path d="M 830 500 L 830 540"/>
            <path d="M 1000 500 L 1000 540"/>
          </g>

          {/* Database Layer */}
          <rect x="50" y="540" width="1100" height="80" fill="#FCE4EC" stroke="#E91E63" strokeWidth="2" rx="8"/>
          <text x="600" y="565" fontSize="20" fontWeight="bold" textAnchor="middle" fill="#AD1457">
            Persistent Storage Layer
          </text>

          {/* Database Components */}
          <g>
            <rect x="200" y="560" width="250" height="50" fill="#E91E63" stroke="#AD1457" strokeWidth="2" rx="4"/>
            <text x="325" y="590" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">MongoDB (Memory Storage)</text>

            <rect x="550" y="560" width="250" height="50" fill="#E91E63" stroke="#AD1457" strokeWidth="2" rx="4"/>
            <text x="675" y="590" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Session Management DB</text>

            <rect x="900" y="560" width="150" height="50" fill="#E91E63" stroke="#AD1457" strokeWidth="2" rx="4"/>
            <text x="975" y="590" fontSize="12" fontWeight="bold" textAnchor="middle" fill="white">Cache Layer</text>
          </g>

          {/* Arrow marker definition */}
          <defs>
            <marker id="arrowhead" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
              <polygon points="0 0, 10 3, 0 6" fill="#666"/>
            </marker>
          </defs>
        </svg>
      </div>

      {/* Key Components Info */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6 border-l-4 border-blue-500">
          <h3 className="text-lg font-bold text-blue-600 mb-3">Frontend</h3>
          <ul className="text-sm text-gray-700 space-y-2">
            <li>• React-based SPA</li>
            <li>• Real-time updates</li>
            <li>• Responsive design</li>
            <li>• Interactive visualizations</li>
          </ul>
        </div>

        <div className="bg-white rounded-lg shadow p-6 border-l-4 border-purple-500">
          <h3 className="text-lg font-bold text-purple-600 mb-3">Agents</h3>
          <ul className="text-sm text-gray-700 space-y-2">
            <li>• 6 specialized agents</li>
            <li>• LLM-powered</li>
            <li>• Orchestrated workflow</li>
            <li>• Parallel processing</li>
          </ul>
        </div>

        <div className="bg-white rounded-lg shadow p-6 border-l-4 border-green-500">
          <h3 className="text-lg font-bold text-green-600 mb-3">Memory</h3>
          <ul className="text-sm text-gray-700 space-y-2">
            <li>• 5 memory types</li>
            <li>• Activity tracking</li>
            <li>• Persistent storage</li>
            <li>• Fast retrieval</li>
          </ul>
        </div>
      </div>

      {/* Data Flow */}
      <div className="bg-white rounded-lg shadow-lg p-8">
        <h2 className="text-2xl font-bold mb-6">Data Flow Overview</h2>
        <div className="space-y-4">
          <div className="flex items-start gap-4">
            <div className="flex-shrink-0 w-8 h-8 bg-blue-500 text-white rounded-full flex items-center justify-center font-bold">1</div>
            <div>
              <h4 className="font-bold text-lg">Input Processing</h4>
              <p className="text-gray-600">Resume files and job descriptions are uploaded via the UI and sent to the backend API</p>
            </div>
          </div>

          <div className="flex items-start gap-4">
            <div className="flex-shrink-0 w-8 h-8 bg-purple-500 text-white rounded-full flex items-center justify-center font-bold">2</div>
            <div>
              <h4 className="font-bold text-lg">Agent Orchestration</h4>
              <p className="text-gray-600">Orchestrator coordinates 6 specialized agents in a sequential workflow, each processing specific aspects</p>
            </div>
          </div>

          <div className="flex items-start gap-4">
            <div className="flex-shrink-0 w-8 h-8 bg-green-500 text-white rounded-full flex items-center justify-center font-bold">3</div>
            <div>
              <h4 className="font-bold text-lg">Memory Management</h4>
              <p className="text-gray-600">All agents store their outputs in 5 different memory types for future reference and learning</p>
            </div>
          </div>

          <div className="flex items-start gap-4">
            <div className="flex-shrink-0 w-8 h-8 bg-pink-500 text-white rounded-full flex items-center justify-center font-bold">4</div>
            <div>
              <h4 className="font-bold text-lg">Persistent Storage</h4>
              <p className="text-gray-600">Results are saved to MongoDB and session data is managed in the database for future queries</p>
            </div>
          </div>

          <div className="flex items-start gap-4">
            <div className="flex-shrink-0 w-8 h-8 bg-orange-500 text-white rounded-full flex items-center justify-center font-bold">5</div>
            <div>
              <h4 className="font-bold text-lg">Response & Display</h4>
              <p className="text-gray-600">Final results are sent back to the UI for display, along with all intermediate memory and session data</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
