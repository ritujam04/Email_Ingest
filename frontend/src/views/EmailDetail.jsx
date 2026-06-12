import React, { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import axios from 'axios'

const EmailDetail = () => {
  const { id } = useParams()
  const [email, setEmail] = useState(null)
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('email')

  useEffect(() => {
    fetchEmailDetail()
  }, [id])

  const fetchEmailDetail = async () => {
    try {
      const response = await axios.get(`http://localhost:8000/emails/${id}`)
      setEmail(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error fetching email detail:', error)
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading email...</div>
  }

  if (!email) {
    return <div className="text-center py-12 text-red-500">Email not found</div>
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <Link to="/inbox" className="text-primary hover:text-primary/80 text-sm font-medium">
          ← Back to Inbox
        </Link>
        <h1 className="text-2xl font-bold text-gray-900 mt-2">{email.subject}</h1>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="-mb-px flex space-x-8">
          {['email', 'classification', 'agent', 'rag'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`${
                activeTab === tab
                  ? 'border-primary text-primary'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm capitalize`}
            >
              {tab}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="bg-white shadow rounded-lg p-6">
        {activeTab === 'email' && <EmailTab email={email} />}
        {activeTab === 'classification' && <ClassificationTab email={email} />}
        {activeTab === 'agent' && <AgentTab email={email} />}
        {activeTab === 'rag' && <RAGTab email={email} />}
      </div>
    </div>
  )
}

const EmailTab = ({ email }) => (
  <div className="space-y-4">
    <div>
      <label className="block text-sm font-medium text-gray-700">From</label>
      <p className="mt-1 text-base text-gray-900">{email.sender_email}</p>
    </div>
    
    <div>
      <label className="block text-sm font-medium text-gray-700">Thread ID</label>
      <Link to={`/thread/${email.thread_id}`} className="mt-1 text-base text-primary hover:underline">
        {email.thread_id}
      </Link>
    </div>
    
    <div>
      <label className="block text-sm font-medium text-gray-700">Timestamp</label>
      <p className="mt-1 text-base text-gray-900">
        {new Date(email.timestamp).toLocaleString()}
      </p>
    </div>
    
    <div>
      <label className="block text-sm font-medium text-gray-700">Body</label>
      <div className="mt-1 p-4 bg-gray-50 rounded-md">
        <pre className="whitespace-pre-wrap text-sm text-gray-900 font-sans">
          {email.body}
        </pre>
      </div>
    </div>
    
    {email.draft_reply && (
      <div>
        <label className="block text-sm font-medium text-gray-700">Draft Reply</label>
        <div className="mt-1 p-4 bg-blue-50 border border-blue-200 rounded-md">
          <pre className="whitespace-pre-wrap text-sm text-gray-900 font-sans">
            {email.draft_reply}
          </pre>
        </div>
      </div>
    )}
  </div>
)

const ClassificationTab = ({ email }) => (
  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
    <InfoCard label="Category" value={email.category} />
    <InfoCard label="Urgency" value={email.urgency} />
    <InfoCard label="Intent" value={email.intent} />
    <InfoCard label="Sentiment" value={`${email.sentiment} (${email.sentiment_score?.toFixed(2)})`} />
    <InfoCard label="Confidence" value={`${(email.confidence * 100).toFixed(1)}%`} />
    <InfoCard label="Requires Human" value={email.requires_human ? 'Yes' : 'No'} />
    <InfoCard label="Status" value={email.status} />
    <InfoCard label="Agent Action" value={email.agent_action || 'N/A'} />
  </div>
)

const AgentTab = ({ email }) => {
  if (!email.agent_reasoning_log || email.agent_reasoning_log.length === 0) {
    return <div className="text-gray-500">No agent reasoning available</div>
  }

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">Agent Reasoning (ReAct Pattern)</h3>
      {email.agent_reasoning_log.map((step, index) => (
        <div key={index} className="border border-gray-200 rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="font-semibold text-gray-900">Step {step.step}</span>
            <span className="text-sm text-gray-500">{step.action}</span>
          </div>
          
          <div className="space-y-2">
            <div>
              <span className="text-sm font-medium text-gray-700">Thought:</span>
              <p className="text-sm text-gray-600 mt-1">{step.thought}</p>
            </div>
            
            {step.observation && (
              <div>
                <span className="text-sm font-medium text-gray-700">Observation:</span>
                <p className="text-sm text-gray-600 mt-1">{step.observation}</p>
              </div>
            )}
            
            <div>
              <span className="text-sm font-medium text-gray-700">Next:</span>
              <p className="text-sm text-gray-600 mt-1">{step.next}</p>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

const RAGTab = ({ email }) => {
  if (!email.rag_chunks || email.rag_chunks.length === 0) {
    return <div className="text-gray-500">No RAG context retrieved</div>
  }

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">Retrieved Knowledge Base Chunks</h3>
      {email.rag_chunks.map((chunk, index) => (
        <div key={index} className="border border-gray-200 rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="font-medium text-gray-900">{chunk.source_file}</span>
            <span className="text-sm text-gray-500">
              Similarity: {(chunk.similarity * 100).toFixed(1)}%
            </span>
          </div>
          <p className="text-sm text-gray-600">{chunk.content}</p>
        </div>
      ))}
    </div>
  )
}

const InfoCard = ({ label, value }) => (
  <div>
    <label className="block text-sm font-medium text-gray-700">{label}</label>
    <p className="mt-1 text-base font-semibold text-gray-900">{value || 'N/A'}</p>
  </div>
)

export default EmailDetail
