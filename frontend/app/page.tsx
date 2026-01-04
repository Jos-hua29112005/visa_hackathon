'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import Dashboard from '@/components/Dashboard'
import ChatInterface from '@/components/ChatInterface'
import Sidebar from '@/components/Sidebar'
import InsightsPanel from '@/components/InsightsPanel'

export default function Home() {
    const [activeTab, setActiveTab] = useState<'dashboard' | 'chat' | 'reports'>('dashboard')
    const [metrics, setMetrics] = useState<any>(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetchMetrics()
    }, [])

    const fetchMetrics = async () => {
        try {
            const response = await fetch('/api/analytics/overview')
            const data = await response.json()
            if (data.success) {
                setMetrics(data.data)
            }
        } catch (error) {
            console.error('Failed to fetch metrics:', error)
        } finally {
            setLoading(false)
        }
    }

    return (
        <main className="flex min-h-screen">
            {/* Sidebar */}
            <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

            {/* Main Content */}
            <div className="flex-1 flex flex-col ml-64">
                {/* Header */}
                <header className="glass-card m-4 mb-0 p-4">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-2xl font-bold gradient-text">
                                AI Payment Intelligence
                            </h1>
                            <p className="text-gray-400 text-sm mt-1">
                                Real-time insights from Visa & Mastercard reports
                            </p>
                        </div>
                        <div className="flex items-center gap-4">
                            <div className="flex items-center gap-2">
                                <div className="w-3 h-3 rounded-full bg-green-500 animate-pulse"></div>
                                <span className="text-sm text-gray-300">Live</span>
                            </div>
                            <motion.button
                                whileHover={{ scale: 1.05 }}
                                whileTap={{ scale: 0.95 }}
                                className="px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg text-sm font-medium"
                                onClick={fetchMetrics}
                            >
                                Refresh Data
                            </motion.button>
                        </div>
                    </div>
                </header>

                {/* Content Area */}
                <div className="flex-1 p-4 overflow-auto">
                    {activeTab === 'dashboard' && (
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.3 }}
                            className="grid grid-cols-12 gap-4"
                        >
                            {/* Main Dashboard */}
                            <div className="col-span-8">
                                <Dashboard metrics={metrics} loading={loading} />
                            </div>

                            {/* Insights Panel */}
                            <div className="col-span-4">
                                <InsightsPanel />
                            </div>
                        </motion.div>
                    )}

                    {activeTab === 'chat' && (
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.3 }}
                            className="h-full"
                        >
                            <ChatInterface />
                        </motion.div>
                    )}

                    {activeTab === 'reports' && (
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.3 }}
                        >
                            <ReportsView />
                        </motion.div>
                    )}
                </div>
            </div>
        </main>
    )
}

function ReportsView() {
    const [reports, setReports] = useState<any[]>([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetchReports()
    }, [])

    const fetchReports = async () => {
        try {
            const response = await fetch('/api/reports/list')
            const data = await response.json()
            if (data.success) {
                setReports(data.reports)
            }
        } catch (error) {
            console.error('Failed to fetch reports:', error)
        } finally {
            setLoading(false)
        }
    }

    const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0]
        if (!file) return

        const formData = new FormData()
        formData.append('file', file)

        try {
            const response = await fetch('/api/reports/upload', {
                method: 'POST',
                body: formData
            })
            const data = await response.json()
            if (data.success) {
                fetchReports()
            }
        } catch (error) {
            console.error('Failed to upload report:', error)
        }
    }

    return (
        <div className="space-y-4">
            <div className="glass-card p-6">
                <h2 className="text-xl font-semibold mb-4">Payment Reports</h2>

                {/* Upload Area */}
                <div className="border-2 border-dashed border-gray-600 rounded-lg p-8 text-center mb-6 hover:border-blue-500 transition-colors">
                    <input
                        type="file"
                        accept=".csv,.xlsx,.xls"
                        onChange={handleUpload}
                        className="hidden"
                        id="file-upload"
                    />
                    <label htmlFor="file-upload" className="cursor-pointer">
                        <div className="text-4xl mb-2">📊</div>
                        <p className="text-gray-300">Drop your payment report here or click to upload</p>
                        <p className="text-gray-500 text-sm mt-1">Supports CSV, Excel files</p>
                    </label>
                </div>

                {/* Reports List */}
                {loading ? (
                    <div className="text-center py-8">
                        <div className="animate-spin w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full mx-auto"></div>
                    </div>
                ) : (
                    <div className="space-y-3">
                        {reports.map((report, index) => (
                            <motion.div
                                key={report.filename}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: index * 0.1 }}
                                className="glass-card glass-card-hover p-4 flex items-center justify-between"
                            >
                                <div className="flex items-center gap-3">
                                    <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                                        📄
                                    </div>
                                    <div>
                                        <p className="font-medium">{report.filename}</p>
                                        <p className="text-sm text-gray-400">
                                            {(report.size_bytes / 1024).toFixed(1)} KB
                                        </p>
                                    </div>
                                </div>
                                <div className="flex items-center gap-2">
                                    {report.ingested ? (
                                        <span className="px-2 py-1 bg-green-500/20 text-green-400 rounded text-sm">
                                            Ingested
                                        </span>
                                    ) : (
                                        <span className="px-2 py-1 bg-yellow-500/20 text-yellow-400 rounded text-sm">
                                            Pending
                                        </span>
                                    )}
                                </div>
                            </motion.div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    )
}
