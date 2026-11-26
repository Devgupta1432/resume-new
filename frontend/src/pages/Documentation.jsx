import React, { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'

export const Documentation = () => {
  const [expandedSections, setExpandedSections] = useState({
    overview: true,
    memory: false,
    agents: false,
    workflow: false,
    communication: false,
    api: false,
  })

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }))
  }

  const Section = ({ id, title, children }) => (
    <div className="bg-white rounded-lg shadow-md border border-gray-200 mb-6 overflow-hidden">
      <button
        onClick={() => toggleSection(id)}
        className="w-full px-6 py-4 bg-gradient-to-r from-blue-50 to-blue-100 hover:from-blue-100 hover:to-blue-200 flex items-center justify-between cursor-pointer transition-colors"
      >
        <h3 className="text-lg font-bold text-blue-800 flex items-center gap-3">
          {expandedSections[id] ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
          {title}
        </h3>
      </button>
      {expandedSections[id] && (
        <div className="px-6 py-4 border-t border-gray-200 text-gray-700 space-y-4">
          {children}
        </div>
      )}
    </div>
  )

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold mb-2 text-gray-900">Documentation</h1>
        <p className="text-gray-600 mb-8">Complete guide to the Agentic Resume Screening Platform architecture, memory management, and agent communication</p>

        {/* Overview */}
        <Section id="overview" title="📋 System Overview">
          <div className="space-y-4">
            <div>
              <h4 className="font-bold text-blue-700 mb-2">What is this Platform?</h4>
              <p>
                The Agentic Resume Screening Platform is an intelligent multi-agent system designed to automate and enhance the resume screening process. It uses multiple specialized AI agents that work together to analyze resumes against job requirements, evaluate candidate fit, and provide detailed scoring and recommendations.
              </p>
            </div>

            <div>
              <h4 className="font-bold text-blue-700 mb-2">Key Features</h4>
              <ul className="list-disc list-inside space-y-1 ml-2">
                <li>Automated resume parsing and analysis</li>
                <li>Multi-agent orchestration with specialized roles</li>
                <li>Intelligent memory management system</li>
                <li>Real-time activity tracking and logging</li>
                <li>Session-based screening workflows</li>
                <li>Detailed candidate evaluation and scoring</li>
              </ul>
            </div>

            <div>
              <h4 className="font-bold text-blue-700 mb-2">Architecture Layers</h4>
              <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
                <ul className="space-y-2 text-sm">
                  <li><strong>UI Layer:</strong> React frontend for user interaction</li>
                  <li><strong>API Layer:</strong> FastAPI backend for request handling</li>
                  <li><strong>Agent Layer:</strong> 6 specialized LLM-powered agents</li>
                  <li><strong>Memory Layer:</strong> 5 memory types for knowledge persistence</li>
                  <li><strong>Storage Layer:</strong> MongoDB and session management database</li>
                </ul>
              </div>
            </div>
          </div>
        </Section>

        {/* Memory Management */}
        <Section id="memory" title="🧠 Memory Management System">
          <div className="space-y-6">
            <div>
              <h4 className="font-bold text-green-700 mb-3">How Memory Works</h4>
              <p className="mb-3">
                The platform uses a sophisticated multi-type memory system where each memory type serves a specific purpose. When agents process information, they store their findings in appropriate memory types for future reference and learning.
              </p>
            </div>

            <div>
              <h4 className="font-bold text-green-700 mb-3">The 5 Memory Types</h4>
              <div className="space-y-3">
                <div className="bg-green-50 border-l-4 border-green-500 p-4 rounded">
                  <h5 className="font-bold text-green-800">1. Episodic Memory</h5>
                  <p className="text-sm mt-1"><strong>Purpose:</strong> Records specific events and interactions during screening sessions</p>
                  <p className="text-sm"><strong>Example:</strong> "Screening session started for job ID 123", "Resume uploaded", "Agent X completed task"</p>
                  <p className="text-sm"><strong>Persistence:</strong> Session-specific, used for activity tracking</p>
                </div>

                <div className="bg-green-50 border-l-4 border-green-500 p-4 rounded">
                  <h5 className="font-bold text-green-800">2. Semantic Memory</h5>
                  <p className="text-sm mt-1"><strong>Purpose:</strong> Stores general knowledge about jobs and candidates</p>
                  <p className="text-sm"><strong>Example:</strong> Job requirements, candidate skills, extracted information from resumes</p>
                  <p className="text-sm"><strong>Persistence:</strong> Long-term, shared across multiple sessions for the same job</p>
                </div>

                <div className="bg-green-50 border-l-4 border-green-500 p-4 rounded">
                  <h5 className="font-bold text-green-800">3. Taxonomic Memory</h5>
                  <p className="text-sm mt-1"><strong>Purpose:</strong> Maintains classification systems and categories</p>
                  <p className="text-sm"><strong>Example:</strong> Skill categories, domain classifications, role hierarchies</p>
                  <p className="text-sm"><strong>Persistence:</strong> Static reference data, rarely changes</p>
                </div>

                <div className="bg-green-50 border-l-4 border-green-500 p-4 rounded">
                  <h5 className="font-bold text-green-800">4. Procedural Memory</h5>
                  <p className="text-sm mt-1"><strong>Purpose:</strong> Encodes the screening process and workflow steps</p>
                  <p className="text-sm"><strong>Example:</strong> How to parse resumes, how to evaluate candidates, scoring algorithms</p>
                  <p className="text-sm"><strong>Persistence:</strong> System-level, used by all agents consistently</p>
                </div>

                <div className="bg-green-50 border-l-4 border-green-500 p-4 rounded">
                  <h5 className="font-bold text-green-800">5. Short-Term Memory</h5>
                  <p className="text-sm mt-1"><strong>Purpose:</strong> Temporary cache for data being actively processed</p>
                  <p className="text-sm"><strong>Example:</strong> Current screening session data, intermediate processing results</p>
                  <p className="text-sm"><strong>Persistence:</strong> Temporary, cleared after session completion</p>
                </div>
              </div>
            </div>

            <div>
              <h4 className="font-bold text-green-700 mb-3">Screening Two Resumes for Same Job ID</h4>
              <div className="bg-yellow-50 border-l-4 border-yellow-500 p-4 rounded">
                <p className="mb-3">When you screen multiple resumes for the same job ID:</p>
                <ol className="list-decimal list-inside space-y-2 text-sm ml-2">
                  <li><strong>First Resume:</strong> All agents analyze it and store findings in both Semantic (job requirements) and Short-Term memories</li>
                  <li><strong>Job Data Reuse:</strong> Semantic Memory with job requirements is reused, so agents don't re-analyze the job</li>
                  <li><strong>Candidate Specific:</strong> Each resume gets its own Episodic memory entry for tracking events</li>
                  <li><strong>Short-Term Cache:</strong> Each screening creates its own Short-Term session data, cleared after completion</li>
                  <li><strong>Comparison:</strong> You can view both screenings in the Memory Management page under different entries</li>
                </ol>
              </div>
            </div>

            <div>
              <h4 className="font-bold text-green-700 mb-3">Why Memory Shows Zero</h4>
              <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded">
                <p className="mb-2"><strong>Common Causes:</strong></p>
                <ul className="list-disc list-inside space-y-1 ml-2 text-sm">
                  <li>Short-Term memory is cleared after session completion (by design)</li>
                  <li>Episodic entries may not show counts in the summary view</li>
                  <li>Memory by type shows specific type data; expand each type to see entries</li>
                  <li>Cache may need to be refreshed - try clearing cache and re-loading the page</li>
                </ul>
                <p className="mt-2 text-sm"><strong>Solution:</strong> Click on individual memory types in "Memory by Type" section to view detailed entries</p>
              </div>
            </div>
          </div>
        </Section>

        {/* Agents */}
        <Section id="agents" title="🤖 AI Agents & Roles">
          <div className="space-y-6">
            <div>
              <h4 className="font-bold text-purple-700 mb-3">Agent Architecture</h4>
              <p className="mb-3">
                The platform uses 6 specialized agents that work in a coordinated workflow. Each agent has specific responsibilities and uses memory to collaborate with other agents.
              </p>
            </div>

            <div>
              <h4 className="font-bold text-purple-700 mb-3">The 6 Agents</h4>
              <div className="space-y-3">
                <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded">
                  <h5 className="font-bold text-purple-800">1. Orchestrator Agent</h5>
                  <p className="text-sm mt-1"><strong>Role:</strong> Coordinates all other agents and manages workflow execution</p>
                  <p className="text-sm"><strong>Input:</strong> Job description and resume list</p>
                  <p className="text-sm"><strong>Output:</strong> Overall coordination and task scheduling</p>
                  <p className="text-sm"><strong>Memory:</strong> Stores workflow steps in Episodic and Procedural memory</p>
                </div>

                <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded">
                  <h5 className="font-bold text-purple-800">2. Resume Parser Agent</h5>
                  <p className="text-sm mt-1"><strong>Role:</strong> Extracts structured information from resume documents</p>
                  <p className="text-sm"><strong>Input:</strong> Raw resume text/PDF</p>
                  <p className="text-sm"><strong>Output:</strong> Parsed candidate info (name, skills, experience, education)</p>
                  <p className="text-sm"><strong>Memory:</strong> Stores extracted data in Semantic memory for reuse</p>
                </div>

                <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded">
                  <h5 className="font-bold text-purple-800">3. Job Analyzer Agent</h5>
                  <p className="text-sm mt-1"><strong>Role:</strong> Analyzes job descriptions and extracts requirements</p>
                  <p className="text-sm"><strong>Input:</strong> Job description text</p>
                  <p className="text-sm"><strong>Output:</strong> Job requirements, skills needed, experience level required</p>
                  <p className="text-sm"><strong>Memory:</strong> Stores in Semantic memory (shared for same job ID)</p>
                </div>

                <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded">
                  <h5 className="font-bold text-purple-800">4. Screening Agent</h5>
                  <p className="text-sm mt-1"><strong>Role:</strong> Performs initial match evaluation</p>
                  <p className="text-sm"><strong>Input:</strong> Parsed resume + Job requirements (from memory)</p>
                  <p className="text-sm"><strong>Output:</strong> Initial match score and assessment</p>
                  <p className="text-sm"><strong>Memory:</strong> Uses Semantic memory, stores results in Short-Term</p>
                </div>

                <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded">
                  <h5 className="font-bold text-purple-800">5. Evaluation Agent</h5>
                  <p className="text-sm mt-1"><strong>Role:</strong> Performs detailed analysis and scoring</p>
                  <p className="text-sm"><strong>Input:</strong> All previous agent outputs from memory</p>
                  <p className="text-sm"><strong>Output:</strong> Detailed scoring, strengths, weaknesses, recommendations</p>
                  <p className="text-sm"><strong>Memory:</strong> Reads and writes to Semantic and Short-Term memory</p>
                </div>

                <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded">
                  <h5 className="font-bold text-purple-800">6. Recommendation Agent</h5>
                  <p className="text-sm mt-1"><strong>Role:</strong> Makes final decision and generates recommendations</p>
                  <p className="text-sm"><strong>Input:</strong> All evaluation results from memory</p>
                  <p className="text-sm"><strong>Output:</strong> Final recommendation (Accept/Reject/Review), reasoning</p>
                  <p className="text-sm"><strong>Memory:</strong> Stores final verdict in Episodic and Semantic memory</p>
                </div>
              </div>
            </div>

            <div>
              <h4 className="font-bold text-purple-700 mb-3">Agent Communication Pattern</h4>
              <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded">
                <p className="text-sm mb-2"><strong>Sequential Workflow:</strong></p>
                <p className="text-sm font-mono bg-white p-3 rounded border border-purple-200">
                  Orchestrator → Resume Parser → Job Analyzer → Screening Agent → Evaluation Agent → Recommendation Agent
                </p>
                <p className="text-sm mt-3"><strong>Communication Method:</strong> All agents communicate through shared memory, not direct message passing</p>
                <p className="text-sm mt-2"><strong>Advantage:</strong> Agents can process independently and read results from previous agents in memory</p>
              </div>
            </div>
          </div>
        </Section>

        {/* Workflow */}
        <Section id="workflow" title="⚙️ Complete Screening Workflow">
          <div className="space-y-6">
            <div>
              <h4 className="font-bold text-orange-700 mb-3">Step-by-Step Process</h4>
              <div className="space-y-3">
                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 1: User Input</div>
                  <p className="text-sm mt-1">User uploads resume(s) and job description through the UI</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Job ID is created, Episodic memory records "Screening Started"</p>
                </div>

                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 2: Orchestrator Coordination</div>
                  <p className="text-sm mt-1">Orchestrator agent receives input and creates task plan</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Procedural memory guides the workflow; Episodic records "Orchestrator Started"</p>
                </div>

                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 3: Job Analysis</div>
                  <p className="text-sm mt-1">Job Analyzer extracts requirements from job description</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Job data stored in Semantic memory (can be reused for other resumes)</p>
                </div>

                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 4: Resume Parsing</div>
                  <p className="text-sm mt-1">Resume Parser extracts candidate information</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Candidate data stored in Semantic memory for this screening</p>
                </div>

                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 5: Initial Screening</div>
                  <p className="text-sm mt-1">Screening Agent compares resume with job requirements (reading from Semantic memory)</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Initial assessment stored in Short-Term memory</p>
                </div>

                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 6: Detailed Evaluation</div>
                  <p className="text-sm mt-1">Evaluation Agent performs in-depth analysis (reading from multiple memory sources)</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Detailed scores and analysis stored in Short-Term memory</p>
                </div>

                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 7: Final Recommendation</div>
                  <p className="text-sm mt-1">Recommendation Agent makes final decision (reading from all previous results)</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Final verdict stored in Episodic memory; summary in Semantic</p>
                </div>

                <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded">
                  <div className="font-bold text-orange-800">Step 8: Results Display</div>
                  <p className="text-sm mt-1">Results sent to UI for display; session marked complete</p>
                  <p className="text-sm text-orange-700 mt-1">→ <strong>Memory Impact:</strong> Short-Term memory may be cleared; persistent data remains in Semantic/Episodic</p>
                </div>
              </div>
            </div>

            <div>
              <h4 className="font-bold text-orange-700 mb-3">Performance Optimization Tips</h4>
              <div className="bg-orange-50 border-l-4 border-orange-500 p-4 rounded space-y-2 text-sm">
                <p><strong>✓ Screening takes 1-1.5 minutes because:</strong></p>
                <ul className="list-disc list-inside ml-2 space-y-1">
                  <li>6 agents process sequentially with LLM calls</li>
                  <li>Each agent uses memory lookups and writes</li>
                  <li>LLM inference time is the main bottleneck</li>
                </ul>
                <p className="mt-2"><strong>Optimization strategies (without functional changes):</strong></p>
                <ul className="list-disc list-inside ml-2 space-y-1">
                  <li>Implement parallel agent processing where possible</li>
                  <li>Cache LLM responses in memory</li>
                  <li>Optimize memory queries and indexes</li>
                  <li>Use faster LLM models for initial screening</li>
                </ul>
              </div>
            </div>
          </div>
        </Section>

        {/* Agent-Memory Communication */}
        <Section id="communication" title="🔄 Agent-Memory Communication Protocol">
          <div className="space-y-6">
            <div>
              <h4 className="font-bold text-blue-700 mb-3">How Agents Interact with Memory</h4>
              <p className="mb-3">
                Agents don't communicate directly with each other. Instead, they follow a Memory-Driven Communication Protocol where all data exchange happens through the shared memory system.
              </p>
            </div>

            <div>
              <h4 className="font-bold text-blue-700 mb-3">The 4-Phase Communication Protocol</h4>
              <div className="space-y-3">
                <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
                  <h5 className="font-bold text-blue-800">Phase 1: READ</h5>
                  <p className="text-sm mt-1">Agent reads necessary data from memory</p>
                  <p className="text-sm text-gray-600 mt-1"><strong>Example:</strong> Job Analyzer reads job description, Screening Agent reads parsed resume from Semantic memory</p>
                </div>

                <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
                  <h5 className="font-bold text-blue-800">Phase 2: PROCESS</h5>
                  <p className="text-sm mt-1">Agent processes the data using LLM</p>
                  <p className="text-sm text-gray-600 mt-1"><strong>Example:</strong> Extract skills, analyze experience, evaluate fit</p>
                </div>

                <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
                  <h5 className="font-bold text-blue-800">Phase 3: WRITE</h5>
                  <p className="text-sm mt-1">Agent stores results in appropriate memory type</p>
                  <p className="text-sm text-gray-600 mt-1"><strong>Example:</strong> Write parsed data to Semantic, scores to Short-Term</p>
                </div>

                <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
                  <h5 className="font-bold text-blue-800">Phase 4: SIGNAL</h5>
                  <p className="text-sm mt-1">Agent signals completion via Activity Log</p>
                  <p className="text-sm text-gray-600 mt-1"><strong>Example:</strong> Episodic memory records "Agent X completed task Y"</p>
                </div>
              </div>
            </div>

            <div>
              <h4 className="font-bold text-blue-700 mb-3">Communication Example: Screening Flow</h4>
              <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
                <div className="font-mono text-xs bg-white p-3 rounded border border-blue-200 overflow-auto">
                  <div className="mb-2"><span className="text-green-700">Job Analyzer:</span> Write job requirements to Semantic</div>
                  <div className="mb-2"><span className="text-green-700">Resume Parser:</span> Write parsed resume to Semantic</div>
                  <div className="mb-2"><span className="text-orange-700">Screening Agent:</span> Read job requirements + resume from Semantic</div>
                  <div className="mb-2"><span className="text-orange-700">Screening Agent:</span> Process and evaluate match</div>
                  <div className="mb-2"><span className="text-orange-700">Screening Agent:</span> Write initial score to Short-Term</div>
                  <div className="mb-2"><span className="text-orange-700">Screening Agent:</span> Log "Screening completed" to Episodic</div>
                  <div className="mb-2"><span className="text-blue-700">Evaluation Agent:</span> Read all data from Semantic + Short-Term</div>
                  <div className="mb-2"><span className="text-blue-700">Evaluation Agent:</span> Write detailed analysis to Short-Term</div>
                  <div><span className="text-blue-700">Evaluation Agent:</span> Log progress to Episodic</div>
                </div>
              </div>
            </div>

            <div>
              <h4 className="font-bold text-blue-700 mb-3">Key Communication Principles</h4>
              <ul className="space-y-2 text-sm">
                <li className="flex gap-2">
                  <span className="text-blue-600 font-bold">•</span>
                  <span><strong>Loose Coupling:</strong> Agents don't need to know about each other, only about memory</span>
                </li>
                <li className="flex gap-2">
                  <span className="text-blue-600 font-bold">•</span>
                  <span><strong>Asynchronous:</strong> Agents can work independently as long as data is available in memory</span>
                </li>
                <li className="flex gap-2">
                  <span className="text-blue-600 font-bold">•</span>
                  <span><strong>Reusable:</strong> Data written to Semantic memory can be reused across sessions</span>
                </li>
                <li className="flex gap-2">
                  <span className="text-blue-600 font-bold">•</span>
                  <span><strong>Observable:</strong> All operations logged in Activity Log for transparency</span>
                </li>
              </ul>
            </div>
          </div>
        </Section>

        {/* API Integration */}
        <Section id="api" title="🔌 API Endpoints & Integration">
          <div className="space-y-6">
            <div>
              <h4 className="font-bold text-indigo-700 mb-3">Main API Endpoints</h4>
              <div className="space-y-2 text-sm">
                <div className="bg-indigo-50 border border-indigo-200 p-3 rounded">
                  <div className="font-mono text-indigo-800">POST /api/screening/start</div>
                  <p className="text-gray-700 mt-1">Initiates screening session, triggers agent workflow</p>
                </div>
                <div className="bg-indigo-50 border border-indigo-200 p-3 rounded">
                  <div className="font-mono text-indigo-800">GET /api/screening/status/{session_id}</div>
                  <p className="text-gray-700 mt-1">Checks screening progress and status</p>
                </div>
                <div className="bg-indigo-50 border border-indigo-200 p-3 rounded">
                  <div className="font-mono text-indigo-800">GET /api/memory/{memory_type}</div>
                  <p className="text-gray-700 mt-1">Retrieves memory entries by type</p>
                </div>
                <div className="bg-indigo-50 border border-indigo-200 p-3 rounded">
                  <div className="font-mono text-indigo-800">GET /api/memory/activity-log</div>
                  <p className="text-gray-700 mt-1">Retrieves all activity logs</p>
                </div>
                <div className="bg-indigo-50 border border-indigo-200 p-3 rounded">
                  <div className="font-mono text-indigo-800">DELETE /api/memory/clear-all</div>
                  <p className="text-gray-700 mt-1">Clears all memory and sessions</p>
                </div>
              </div>
            </div>
          </div>
        </Section>

        {/* Quick Reference */}
        <div className="bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg shadow-lg p-6 mt-8">
          <h2 className="text-2xl font-bold mb-4">Quick Reference</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h3 className="font-bold text-lg mb-3">Memory Types at a Glance</h3>
              <ul className="space-y-2 text-sm">
                <li><strong>Episodic:</strong> Events & interactions</li>
                <li><strong>Semantic:</strong> Job & candidate knowledge</li>
                <li><strong>Taxonomic:</strong> Skills & classifications</li>
                <li><strong>Procedural:</strong> Process workflows</li>
                <li><strong>Short-Term:</strong> Session data & cache</li>
              </ul>
            </div>
            <div>
              <h3 className="font-bold text-lg mb-3">Agent Workflow</h3>
              <ul className="space-y-2 text-sm">
                <li>1. Orchestrator coordinates</li>
                <li>2. Resume Parser extracts</li>
                <li>3. Job Analyzer studies requirements</li>
                <li>4. Screening Agent evaluates</li>
                <li>5. Evaluation Agent scores</li>
                <li>6. Recommendation makes decision</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
