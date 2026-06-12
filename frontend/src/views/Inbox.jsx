import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import axios from 'axios'

const Inbox = () => {
  const [emails, setEmails] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    fetchEmails()
  }, [filter])

  const fetchEmails = async () => {
    try {
      const url = filter === 'all' 
        ? 'http://localhost:8000/emails'
        : `http://localhost:8000/emails?status=${filter}`
      
      const response = await axios.get(url)
      setEmails(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error fetching emails:', error)
      setLoading(false)
    }
  }

  const getUrgencyColor = (urgency) => {
    switch (urgency) {
      case 'Critical': return 'bg-red-100 text-red-800'
      case 'High': return 'bg-orange-100 text-orange-800'
      case 'Medium': return 'bg-yellow-100 text-yellow-800'
      case 'Low': return 'bg-green-100 text-green-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getSentimentIcon = (sentiment) => {
    switch (sentiment) {
      case 'Positive': return '😊'
      case 'Negative': return '😟'
      case 'Mixed': return '😐'
      default: return '😶'
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading emails...</div>
  }

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Inbox</h1>
        
        {/* Filter Tabs */}
        <div className="flex space-x-2">
          {['all', 'pending', 'escalated', 'replied'].map((status) => (
            <button
              key={status}
              onClick={() => setFilter(status)}
              className={`px-4 py-2 rounded-md text-sm font-medium ${
                filter === status
                  ? 'bg-primary text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-50'
              }`}
            >
              {status.charAt(0).toUpperCase() + status.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* Email List */}
      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul className="divide-y divide-gray-200">
          {emails.length === 0 ? (
            <li className="px-6 py-12 text-center text-gray-500">
              No emails found
            </li>
          ) : (
            emails.map((email) => (
              <li key={email.id}>
                <Link
                  to={`/email/${email.id}`}
                  className="block hover:bg-gray-50 transition"
                >
                  <div className="px-6 py-4">
                    <div className="flex items-center justify-between">
                      <div className="flex-1 min-w-0">
                        {/* Sender */}
                        <p className="text-sm font-medium text-primary truncate">
                          {email.sender_email}
                        </p>
                        
                        {/* Subject */}
                        <p className="text-base font-semibold text-gray-900 mt-1">
                          {email.subject}
                        </p>
                        
                        {/* Body Preview */}
                        <p className="text-sm text-gray-600 mt-1 line-clamp-2">
                          {email.body}
                        </p>
                        
                        {/* Tags */}
                        <div className="mt-2 flex items-center space-x-2">
                          {email.urgency && (
                            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getUrgencyColor(email.urgency)}`}>
                              {email.urgency}
                            </span>
                          )}
                          {email.category && (
                            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                              {email.category}
                            </span>
                          )}
                          {email.sentiment && (
                            <span className="text-lg">
                              {getSentimentIcon(email.sentiment)}
                            </span>
                          )}
                        </div>
                      </div>
                      
                      {/* Status & Time */}
                      <div className="ml-6 flex flex-col items-end">
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                          email.status === 'replied' ? 'bg-green-100 text-green-800' :
                          email.status === 'escalated' ? 'bg-red-100 text-red-800' :
                          email.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {email.status}
                        </span>
                        <span className="text-xs text-gray-500 mt-2">
                          {new Date(email.created_at).toLocaleString()}
                        </span>
                      </div>
                    </div>
                  </div>
                </Link>
              </li>
            ))
          )}
        </ul>
      </div>
    </div>
  )
}

export default Inbox
