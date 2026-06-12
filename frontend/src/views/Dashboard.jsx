import React, { useState, useEffect } from 'react'
import axios from 'axios'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, PieChart, Pie, Cell, ResponsiveContainer } from 'recharts'

const Dashboard = () => {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchStats()
    const interval = setInterval(fetchStats, 5000) // Refresh every 5s
    return () => clearInterval(interval)
  }, [])

  const fetchStats = async () => {
    try {
      const response = await axios.get('http://localhost:8000/dashboard/stats')
      setStats(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error fetching stats:', error)
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading dashboard...</div>
      </div>
    )
  }

  if (!stats) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-red-500">Error loading dashboard</div>
      </div>
    )
  }

  const statusData = [
    { name: 'Pending', value: stats.pending, color: '#FCD34D' },
    { name: 'Processing', value: stats.processing, color: '#60A5FA' },
    { name: 'Replied', value: stats.replied, color: '#34D399' },
    { name: 'Escalated', value: stats.escalated, color: '#F87171' },
  ]

  const alertData = [
    { name: 'Critical', value: stats.critical },
    { name: 'Spam', value: stats.spam },
  ]

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Mission Control Dashboard</h1>
        <p className="mt-2 text-gray-600">Real-time email intelligence and triage overview</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <StatCard
          title="Total Emails"
          value={stats.total}
          icon="📧"
          color="bg-blue-500"
        />
        <StatCard
          title="Pending"
          value={stats.pending}
          icon="⏳"
          color="bg-yellow-500"
        />
        <StatCard
          title="Critical"
          value={stats.critical}
          icon="🚨"
          color="bg-red-500"
        />
        <StatCard
          title="Auto-Replied"
          value={stats.replied}
          icon="✓"
          color="bg-green-500"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Status Distribution */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Status Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={statusData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {statusData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Alerts */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Alerts & Filters</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={alertData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#F87171" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* System Status */}
      <div className="mt-8 bg-white p-6 rounded-lg shadow">
        <h2 className="text-xl font-semibold mb-4">System Status</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <StatusIndicator
            label="Email Processing"
            status="operational"
            details={`${stats.processing} in queue`}
          />
          <StatusIndicator
            label="AI Classification"
            status="operational"
            details="Claude Sonnet 4.5"
          />
          <StatusIndicator
            label="RAG Pipeline"
            status="operational"
            details="pgvector + MiniLM"
          />
        </div>
      </div>
    </div>
  )
}

const StatCard = ({ title, value, icon, color }) => (
  <div className="bg-white overflow-hidden shadow rounded-lg">
    <div className="p-5">
      <div className="flex items-center">
        <div className={`flex-shrink-0 ${color} rounded-md p-3 text-white text-2xl`}>
          {icon}
        </div>
        <div className="ml-5 w-0 flex-1">
          <dl>
            <dt className="text-sm font-medium text-gray-500 truncate">{title}</dt>
            <dd className="text-3xl font-bold text-gray-900">{value}</dd>
          </dl>
        </div>
      </div>
    </div>
  </div>
)

const StatusIndicator = ({ label, status, details }) => {
  const statusColors = {
    operational: 'bg-green-100 text-green-800',
    degraded: 'bg-yellow-100 text-yellow-800',
    down: 'bg-red-100 text-red-800',
  }

  return (
    <div className="border border-gray-200 rounded-lg p-4">
      <div className="flex items-center justify-between mb-2">
        <span className="font-medium text-gray-900">{label}</span>
        <span className={`px-2 py-1 text-xs font-semibold rounded-full ${statusColors[status]}`}>
          {status}
        </span>
      </div>
      <p className="text-sm text-gray-600">{details}</p>
    </div>
  )
}

export default Dashboard
