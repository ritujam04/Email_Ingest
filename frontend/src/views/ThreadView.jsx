import React, { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import axios from 'axios'

const ThreadView = () => {
  const { threadId } = useParams()
  const [thread, setThread] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchThread()
  }, [threadId])

  const fetchThread = async () => {
    try {
      const response = await axios.get(`http://localhost:8000/threads/${threadId}`)
      setThread(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error fetching thread:', error)
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading thread...</div>
  }

  if (!thread) {
    return <div className="text-center py-12 text-red-500">Thread not found</div>
  }

  return (
    <div>
      <div className="mb-6">
        <Link to="/inbox" className="text-primary hover:text-primary/80 text-sm font-medium">
          ← Back to Inbox
        </Link>
        <h1 className="text-2xl font-bold text-gray-900 mt-2">Thread: {thread.thread_id}</h1>
        <p className="text-gray-600 mt-1">{thread.email_count} emails in conversation</p>
      </div>

      {/* Thread Timeline */}
      <div className="space-y-4">
        {thread.emails.map((email, index) => (
          <div key={email.id} className="bg-white shadow rounded-lg p-6 relative">
            {/* Timeline Line */}
            {index < thread.emails.length - 1 && (
              <div className="absolute left-8 top-full h-4 w-0.5 bg-gray-300"></div>
            )}
            
            <div className="flex items-start">
              {/* Timeline Dot */}
              <div className={`flex-shrink-0 w-4 h-4 rounded-full mt-1 ${
                email.status === 'replied' ? 'bg-green-500' :
                email.status === 'escalated' ? 'bg-red-500' :
                'bg-gray-300'
              }`}></div>
              
              <div className="ml-4 flex-1">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-gray-900">{email.sender_email}</p>
                    <p className="text-sm text-gray-500">
                      {new Date(email.timestamp).toLocaleString()}
                    </p>
                  </div>
                  
                  <div className="flex items-center space-x-2">
                    {email.urgency && (
                      <span className={`px-2 py-1 text-xs font-semibold rounded ${
                        email.urgency === 'Critical' ? 'bg-red-100 text-red-800' :
                        email.urgency === 'High' ? 'bg-orange-100 text-orange-800' :
                        email.urgency === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-green-100 text-green-800'
                      }`}>
                        {email.urgency}
                      </span>
                    )}
                    {email.category && (
                      <span className="px-2 py-1 text-xs font-semibold rounded bg-blue-100 text-blue-800">
                        {email.category}
                      </span>
                    )}
                    <Link
                      to={`/email/${email.id}`}
                      className="text-sm text-primary hover:underline"
                    >
                      Details →
                    </Link>
                  </div>
                </div>
                
                <h3 className="font-semibold text-gray-900 mt-3">{email.subject}</h3>
                <p className="text-gray-700 mt-2 whitespace-pre-wrap">{email.body}</p>
                
                {email.sentiment && (
                  <div className="mt-3 flex items-center space-x-2">
                    <span className="text-sm text-gray-600">
                      Sentiment: {email.sentiment}
                    </span>
                    <span className="text-lg">
                      {email.sentiment === 'Positive' ? '😊' :
                       email.sentiment === 'Negative' ? '😟' :
                       email.sentiment === 'Mixed' ? '😐' : '😶'}
                    </span>
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default ThreadView
