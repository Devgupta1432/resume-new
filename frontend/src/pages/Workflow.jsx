import React from 'react'

export const Workflow = () => {
  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <h1 className="text-4xl font-bold mb-2">Workflow Diagram</h1>
      <p className="text-gray-600 mb-8">How agents interact with memory and process screening requests</p>

      {/* Workflow Diagram */}
      <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
        <svg viewBox="0 0 1400 1000" className="w-full border border-gray-200 rounded-lg">
          {/* Input Section */}
          <g>
            {/* Title */}
            <text x="700" y="30" fontSize="20" fontWeight="bold" textAnchor="middle" fill="#333">
              Resume Screening Workflow with Memory Interaction
            </text>

            {/* Resume Input */}
            <rect x="50" y="60" width="200" height="80" fill="#E3F2FD" stroke="#2196F3" strokeWidth="2" rx="8"/>
            <text x="150" y="85" fontSize="12" fontWeight="bold" textAnchor="middle" fill="#1565C0">📄 Resume File</text>
            <text x="150" y="110" fontSize="10" textAnchor="middle" fill="#333">PDF/TXT</text>
            <text x="150" y="130" fontSize="10" textAnchor="middle" fill="#333">Input</text>

            {/* Job Description Input */}
            <rect x="1150" y="60" width="200" height="80" fill="#E3F2FD" stroke="#2196F3" strokeWidth="2" rx="8"/>
            <text x="1250" y="85" fontSize="12" fontWeight="bold" textAnchor="middle" fill="#1565C0">📋 Job Description</text>
            <text x="1250" y="110" fontSize="10" textAnchor="middle" fill="#333">Requirements</text>
            <text x="1250" y="130" fontSize="10" textAnchor="middle" fill="#333">Input</text>
          </g>

          {/* Stage 1: Resume Parsing */}
          <g>
            <rect x="50" y="200" width="250" height="120" fill="#E1BEE7" stroke="#7B1FA2" strokeWidth="2" rx="8"/>
            <text x="175" y="230" fontSize="14" fontWeight="bold" textAnchor="middle" fill="#6A1B9A">👤 Resume Parser Agent</text>
            
            <text x="65" y="260" fontSize="11" fill="#333">INPUT:</text>
            <text x="65" y="280" fontSize="10" fill="#555">• Resume file content</text>
            
            <text x="65" y="305" fontSize="11" fill="#333">OUTPUT → MEMORY:</text>
            <text x="65" y="325" fontSize="10" fill="#555">✓ Episodic: Parsed resume data</text>

            {/* Arrow to memory */}
            <path d="M 300 260 L 400 260" stroke="#E91E63" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-pink)"/>
            
            {/* Memory Box */}
            <rect x="400" y="210" width="150" height="100" fill="#FCE4EC" stroke="#E91E63" strokeWidth="2" rx="8"/>
            <text x="475" y="230" fontSize="11" fontWeight="bold" textAnchor="middle" fill="#AD1457">Episodic Memory</text>
            <text x="475" y="250" fontSize="9" textAnchor="middle" fill="#333">Resume details</text>
            <text x="475" y="265" fontSize="9" textAnchor="middle" fill="#333">Skills extracted</text>
            <text x="475" y="280" fontSize="9" textAnchor="middle" fill="#333">Experience level</text>
            <text x="475" y="295" fontSize="9" textAnchor="middle" fill="#333">Certifications</text>
          </g>

          {/* Stage 2: Job Analysis */}
          <g>
            <rect x="1100" y="200" width="250" height="120" fill="#E1BEE7" stroke="#7B1FA2" strokeWidth="2" rx="8"/>
            <text x="1225" y="230" fontSize="14" fontWeight="bold" textAnchor="middle" fill="#6A1B9A">🎯 Job Analyzer Agent</text>
            
            <text x="1115" y="260" fontSize="11" fill="#333">INPUT:</text>
            <text x="1115" y="280" fontSize="10" fill="#555">• Job description</text>
            
            <text x="1115" y="305" fontSize="11" fill="#333">OUTPUT → MEMORY:</text>
            <text x="1115" y="325" fontSize="10" fill="#555">✓ Semantic: Job requirements</text>

            {/* Arrow to memory */}
            <path d="M 1100 260 L 1000 260" stroke="#E91E63" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-pink)"/>
            
            {/* Memory Box */}
            <rect x="850" y="210" width="150" height="100" fill="#FCE4EC" stroke="#E91E63" strokeWidth="2" rx="8"/>
            <text x="925" y="230" fontSize="11" fontWeight="bold" textAnchor="middle" fill="#AD1457">Semantic Memory</text>
            <text x="925" y="250" fontSize="9" textAnchor="middle" fill="#333">Required skills</text>
            <text x="925" y="265" fontSize="9" textAnchor="middle" fill="#333">Experience needs</text>
            <text x="925" y="280" fontSize="9" textAnchor="middle" fill="#333">Education level</text>
            <text x="925" y="295" fontSize="9" textAnchor="middle" fill="#333">Job responsibilities</text>
          </g>

          {/* Stage 3: Skill Taxonomies */}
          <g>
            <rect x="600" y="400" width="200" height="100" fill="#C5E1A5" stroke="#689F38" strokeWidth="2" rx="8"/>
            <text x="700" y="425" fontSize="13" fontWeight="bold" textAnchor="middle" fill="#33691E">🗂️ Skill Mapper</text>
            
            <text x="615" y="450" fontSize="10" fill="#333">INPUT from both</text>
            <text x="615" y="465" fontSize="10" fill="#333">memories</text>
            
            <text x="615" y="485" fontSize="10" fill="#333">OUTPUT:</text>
            <text x="615" y="500" fontSize="10" fill="#555">✓ Taxonomic: Skills</text>

            {/* Arrow up from parser */}
            <path d="M 175 320 L 175 350 L 700 350 L 700 400" stroke="#9C27B0" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-purple)"/>
            
            {/* Arrow up from job analyzer */}
            <path d="M 1225 320 L 1225 350 L 700 350 L 700 400" stroke="#9C27B0" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-purple)"/>

            {/* Memory Box */}
            <rect x="850" y="410" width="150" height="80" fill="#FCE4EC" stroke="#E91E63" strokeWidth="2" rx="8"/>
            <text x="925" y="430" fontSize="11" fontWeight="bold" textAnchor="middle" fill="#AD1457">Taxonomic Memory</text>
            <text x="925" y="450" fontSize="9" textAnchor="middle" fill="#333">Candidate skills</text>
            <text x="925" y="465" fontSize="9" textAnchor="middle" fill="#333">Required skills</text>
            <text x="925" y="480" fontSize="9" textAnchor="middle" fill="#333">Gap analysis</text>

            {/* Arrow to taxonomic */}
            <path d="M 800 450 L 850 450" stroke="#E91E63" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-pink)"/>
          </g>

          {/* Stage 4: Screening */}
          <g>
            <rect x="600" y="550" width="200" height="100" fill="#FFCCBC" stroke="#D84315" strokeWidth="2" rx="8"/>
            <text x="700" y="575" fontSize="13" fontWeight="bold" textAnchor="middle" fill="#BF360C">⚖️ Screening Agent</text>
            
            <text x="615" y="600" fontSize="10" fill="#333">INPUT from all</text>
            <text x="615" y="615" fontSize="10" fill="#333">memories</text>
            
            <text x="615" y="635" fontSize="10" fill="#333">OUTPUT:</text>
            <text x="615" y="650" fontSize="10" fill="#555">✓ Procedural: Score</text>

            {/* Arrow from skill mapper */}
            <path d="M 700 500 L 700 550" stroke="#D84315" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-orange)"/>

            {/* Memory Box */}
            <rect x="850" y="560" width="150" height="80" fill="#FCE4EC" stroke="#E91E63" strokeWidth="2" rx="8"/>
            <text x="925" y="580" fontSize="11" fontWeight="bold" textAnchor="middle" fill="#AD1457">Procedural Memory</text>
            <text x="925" y="600" fontSize="9" textAnchor="middle" fill="#333">Matching process</text>
            <text x="925" y="615" fontSize="9" textAnchor="middle" fill="#333">Match score</text>
            <text x="925" y="630" fontSize="9" textAnchor="middle" fill="#333">Confidence level</text>

            {/* Arrow to procedural */}
            <path d="M 800 600 L 850 600" stroke="#E91E63" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-pink)"/>
          </g>

          {/* Stage 5: Detailed Evaluation */}
          <g>
            <rect x="600" y="700" width="200" height="100" fill="#B2DFDB" stroke="#00695C" strokeWidth="2" rx="8"/>
            <text x="700" y="725" fontSize="13" fontWeight="bold" textAnchor="middle" fill="#004D40">📊 Evaluation Agent</text>
            
            <text x="615" y="750" fontSize="10" fill="#333">INPUT from all</text>
            <text x="615" y="765" fontSize="10" fill="#333">memories</text>
            
            <text x="615" y="785" fontSize="10" fill="#333">OUTPUT:</text>
            <text x="615" y="800" fontSize="10" fill="#555">✓ Short-term: Details</text>

            {/* Arrow from screening */}
            <path d="M 700 650 L 700 700" stroke="#00695C" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-teal)"/>

            {/* Memory Box */}
            <rect x="850" y="710" width="150" height="80" fill="#FCE4EC" stroke="#E91E63" strokeWidth="2" rx="8"/>
            <text x="925" y="730" fontSize="11" fontWeight="bold" textAnchor="middle" fill="#AD1457">Short-Term Memory</text>
            <text x="925" y="750" fontSize="9" textAnchor="middle" fill="#333">Evaluation details</text>
            <text x="925" y="765" fontSize="9" textAnchor="middle" fill="#333">Analysis notes</text>
            <text x="925" y="780" fontSize="9" textAnchor="middle" fill="#333">Temp cache data</text>

            {/* Arrow to short-term */}
            <path d="M 800 750 L 850 750" stroke="#E91E63" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-pink)"/>
          </g>

          {/* Stage 6: Final Recommendation */}
          <g>
            <rect x="600" y="850" width="200" height="100" fill="#F8BBD0" stroke="#C2185B" strokeWidth="2" rx="8"/>
            <text x="700" y="875" fontSize="13" fontWeight="bold" textAnchor="middle" fill="#880E4F">🏆 Recommendation Agent</text>
            
            <text x="615" y="900" fontSize="10" fill="#333">INPUT from all</text>
            <text x="615" y="915" fontSize="10" fill="#333">memories</text>
            
            <text x="615" y="935" fontSize="10" fill="#333">OUTPUT:</text>
            <text x="615" y="950" fontSize="10" fill="#555">✓ Final Verdict</text>

            {/* Arrow from evaluation */}
            <path d="M 700 800 L 700 850" stroke="#C2185B" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-red)"/>
          </g>

          {/* Activity Log */}
          <g>
            <rect x="50" y="850" width="250" height="100" fill="#FFF9C4" stroke="#F57F17" strokeWidth="2" rx="8"/>
            <text x="175" y="875" fontSize="12" fontWeight="bold" textAnchor="middle" fill="#E65100">📝 Activity Log</text>
            <text x="175" y="895" fontSize="10" textAnchor="middle" fill="#333">Tracks ALL</text>
            <text x="175" y="910" fontSize="10" textAnchor="middle" fill="#333">memory operations</text>
            
            <text x="65" y="930" fontSize="9" fill="#333">• What: Operation type</text>
            <text x="65" y="945" fontSize="9" fill="#333">• When: Timestamp</text>
            <text x="65" y="960" fontSize="9" fill="#333">• Who: Agent ID</text>

            {/* Arrow from all agents */}
            <path d="M 175 760 L 175 850" stroke="#F57F17" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-orange)"/>
          </g>

          {/* Output */}
          <g>
            <rect x="1150" y="850" width="200" height="100" fill="#C8E6C9" stroke="#2E7D32" strokeWidth="2" rx="8"/>
            <text x="1250" y="880" fontSize="12" fontWeight="bold" textAnchor="middle" fill="#1B5E20">✅ Results</text>
            
            <text x="1250" y="905" fontSize="10" textAnchor="middle" fill="#333">Score & Recommendation</text>
            <text x="1250" y="925" fontSize="10" textAnchor="middle" fill="#333">Sent to Frontend UI</text>
            <text x="1250" y="945" fontSize="10" textAnchor="middle" fill="#333">All memory data included</text>

            {/* Arrow from recommendation */}
            <path d="M 800 900 L 1150 900" stroke="#2E7D32" strokeWidth="2" fill="none" markerEnd="url(#arrowhead-green)"/>
          </g>

          {/* Arrow markers */}
          <defs>
            <marker id="arrowhead-pink" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
              <polygon points="0 0, 10 3, 0 6" fill="#E91E63"/>
            </marker>
            <marker id="arrowhead-purple" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
              <polygon points="0 0, 10 3, 0 6" fill="#9C27B0"/>
            </marker>
            <marker id="arrowhead-orange" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
              <polygon points="0 0, 10 3, 0 6" fill="#D84315"/>
            </marker>
            <marker id="arrowhead-teal" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
              <polygon points="0 0, 10 3, 0 6" fill="#00695C"/>
            </marker>
            <marker id="arrowhead-red" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
              <polygon points="0 0, 10 3, 0 6" fill="#C2185B"/>
            </marker>
            <marker id="arrowhead-green" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
              <polygon points="0 0, 10 3, 0 6" fill="#2E7D32"/>
            </marker>
          </defs>
        </svg>
      </div>

      {/* Key Interactions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-xl font-bold mb-4">Memory Types & Usage</h3>
          <div className="space-y-4">
            <div className="p-3 bg-red-50 border-l-4 border-red-500 rounded">
              <p className="font-bold text-red-700">🔴 Episodic Memory</p>
              <p className="text-sm text-gray-600 mt-1">Stores specific events and interactions during screening sessions. Used by all agents to recall past resume analyses.</p>
            </div>
            <div className="p-3 bg-purple-50 border-l-4 border-purple-500 rounded">
              <p className="font-bold text-purple-700">🟣 Semantic Memory</p>
              <p className="text-sm text-gray-600 mt-1">Maintains knowledge about job requirements and candidate profiles. Cross-referenced by screening agents.</p>
            </div>
            <div className="p-3 bg-green-50 border-l-4 border-green-500 rounded">
              <p className="font-bold text-green-700">🟢 Taxonomic Memory</p>
              <p className="text-sm text-gray-600 mt-1">Classifies and organizes skills, domains, and categories. Used for skill-based matching and analysis.</p>
            </div>
            <div className="p-3 bg-orange-50 border-l-4 border-orange-500 rounded">
              <p className="font-bold text-orange-700">🟠 Procedural Memory</p>
              <p className="text-sm text-gray-600 mt-1">Records screening workflows and processes. Maintains scoring methodologies and decision rules.</p>
            </div>
            <div className="p-3 bg-yellow-50 border-l-4 border-yellow-500 rounded">
              <p className="font-bold text-yellow-700">🟡 Short-Term Memory</p>
              <p className="text-sm text-gray-600 mt-1">Temporary cache for current session data. Automatically cleared after session completion.</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-xl font-bold mb-4">Agent Interaction Pattern</h3>
          <div className="space-y-3">
            <div className="p-3 bg-blue-50 border-l-4 border-blue-500 rounded">
              <p className="font-bold text-blue-700">1️⃣ Sequential Processing</p>
              <p className="text-sm text-gray-600 mt-1">Agents process data sequentially, with each agent building on previous agent's output from memory.</p>
            </div>
            <div className="p-3 bg-indigo-50 border-l-4 border-indigo-500 rounded">
              <p className="font-bold text-indigo-700">2️⃣ Memory Writes</p>
              <p className="text-sm text-gray-600 mt-1">Every agent stores its output in the appropriate memory type with timestamp and agent ID tracking.</p>
            </div>
            <div className="p-3 bg-cyan-50 border-l-4 border-cyan-500 rounded">
              <p className="font-bold text-cyan-700">3️⃣ Memory Reads</p>
              <p className="text-sm text-gray-600 mt-1">Agents query relevant memory types to inform their analysis and decision-making process.</p>
            </div>
            <div className="p-3 bg-teal-50 border-l-4 border-teal-500 rounded">
              <p className="font-bold text-teal-700">4️⃣ Activity Logging</p>
              <p className="text-sm text-gray-600 mt-1">Every memory operation is logged with agent ID, timestamp, action type, and affected entries.</p>
            </div>
            <div className="p-3 bg-emerald-50 border-l-4 border-emerald-500 rounded">
              <p className="font-bold text-emerald-700">5️⃣ Result Aggregation</p>
              <p className="text-sm text-gray-600 mt-1">Final recommendation agent combines all memory insights for comprehensive screening verdict.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
