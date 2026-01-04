'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
    Lightbulb,
    TrendingUp,
    AlertTriangle,
    Target,
    RefreshCw,
    Sparkles
} from 'lucide-react'

interface Insight {
    type: 'metric' | 'trend' | 'anomaly' | 'recommendation'
    title: string
    description: string
    severity?: 'info' | 'warning' | 'success'
}

export default function InsightsPanel() {
    const [insights, setInsights] = useState<Insight[]>([])
    const [loading, setLoading] = useState(true)
    const [anomalies, setAnomalies] = useState<any[]>([])

    useEffect(() => {
        fetchData()
    }, [])

    const fetchData = async () => {
        setLoading(true)
        try {
            // Fetch analytics overview
            const overviewRes = await fetch('/api/analytics/overview')
            const overviewData = await overviewRes.json()

            // Fetch anomalies
            const anomalyRes = await fetch('/api/analytics/anomalies?report_type=authorization')
            const anomalyData = await anomalyRes.json()

            if (anomalyData.success) {
                setAnomalies(anomalyData.data.anomalies || [])
            }

            // Generate insights from data
            const generatedInsights: Insight[] = []

            if (overviewData.success && overviewData.data) {
                const auth = overviewData.data.authorization
                const settlement = overviewData.data.settlement
                const cross = overviewData.data.cross_analysis

                // Approval rate insight
                if (auth.approval_rate) {
                    generatedInsights.push({
                        type: 'metric',
                        title: 'Authorization Performance',
                        description: `Current approval rate is ${auth.approval_rate}%. ${auth.approval_rate > 95 ? 'Excellent performance!' :
                                auth.approval_rate > 90 ? 'Good, with room for improvement.' :
                                    'Consider reviewing decline reasons.'
                            }`,
                        severity: auth.approval_rate > 95 ? 'success' : auth.approval_rate > 90 ? 'info' : 'warning'
                    })
                }

                // Settlement insight
                if (settlement.total_gross && settlement.total_net) {
                    const feePercentage = ((settlement.total_gross - settlement.total_net) / settlement.total_gross * 100).toFixed(2)
                    generatedInsights.push({
                        type: 'trend',
                        title: 'Fee Analysis',
                        description: `Total fees represent ${feePercentage}% of gross settlement volume. Interchange: $${settlement.total_interchange_fees?.toLocaleString()}, Scheme: $${settlement.total_scheme_fees?.toLocaleString()}.`,
                        severity: 'info'
                    })
                }

                // Cross-analysis insight
                if (cross.auth_to_settlement_ratio) {
                    generatedInsights.push({
                        type: 'metric',
                        title: 'Settlement Ratio',
                        description: `${cross.auth_to_settlement_ratio}% of authorized transactions have been settled. Monitor for any reconciliation gaps.`,
                        severity: cross.auth_to_settlement_ratio > 85 ? 'success' : 'warning'
                    })
                }

                // Top decline reason
                if (auth.decline_reasons && Object.keys(auth.decline_reasons).length > 0) {
                    const topReason = Object.entries(auth.decline_reasons)
                        .sort((a: any, b: any) => b[1] - a[1])[0]
                    generatedInsights.push({
                        type: 'recommendation',
                        title: 'Decline Prevention',
                        description: `"${topReason[0]}" is the top decline reason with ${topReason[1]} occurrences. Consider implementing retry logic or customer communication.`,
                        severity: 'warning'
                    })
                }
            }

            setInsights(generatedInsights)
        } catch (error) {
            console.error('Failed to fetch insights:', error)
        } finally {
            setLoading(false)
        }
    }

    const getIcon = (type: string) => {
        switch (type) {
            case 'metric': return <Target className="w-4 h-4" />
            case 'trend': return <TrendingUp className="w-4 h-4" />
            case 'anomaly': return <AlertTriangle className="w-4 h-4" />
            case 'recommendation': return <Lightbulb className="w-4 h-4" />
            default: return <Sparkles className="w-4 h-4" />
        }
    }

    const getSeverityColor = (severity?: string) => {
        switch (severity) {
            case 'success': return 'border-green-500/30 bg-green-500/10'
            case 'warning': return 'border-yellow-500/30 bg-yellow-500/10'
            default: return 'border-blue-500/30 bg-blue-500/10'
        }
    }

    const getSeverityIconColor = (severity?: string) => {
        switch (severity) {
            case 'success': return 'text-green-400'
            case 'warning': return 'text-yellow-400'
            default: return 'text-blue-400'
        }
    }

    return (
        <div className="space-y-4 h-full">
            {/* Header */}
            <div className="glass-card p-4 flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <Sparkles className="w-5 h-5 text-purple-400" />
                    <h3 className="font-semibold">AI Insights</h3>
                </div>
                <motion.button
                    whileHover={{ rotate: 180 }}
                    transition={{ duration: 0.3 }}
                    onClick={fetchData}
                    className="p-2 hover:bg-white/5 rounded-lg transition-colors"
                >
                    <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                </motion.button>
            </div>

            {/* Insights List */}
            <div className="space-y-3 overflow-y-auto max-h-[400px]">
                {loading ? (
                    <div className="glass-card p-8 text-center">
                        <div className="animate-spin w-8 h-8 border-2 border-purple-500 border-t-transparent rounded-full mx-auto mb-3"></div>
                        <p className="text-gray-400 text-sm">Generating insights...</p>
                    </div>
                ) : insights.length === 0 ? (
                    <div className="glass-card p-8 text-center">
                        <Lightbulb className="w-8 h-8 text-gray-500 mx-auto mb-3" />
                        <p className="text-gray-400 text-sm">No insights available yet. Upload reports to get started.</p>
                    </div>
                ) : (
                    insights.map((insight, index) => (
                        <motion.div
                            key={index}
                            initial={{ opacity: 0, x: 20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: index * 0.1 }}
                            className={`glass-card p-4 border ${getSeverityColor(insight.severity)}`}
                        >
                            <div className="flex items-start gap-3">
                                <div className={`p-2 rounded-lg bg-white/5 ${getSeverityIconColor(insight.severity)}`}>
                                    {getIcon(insight.type)}
                                </div>
                                <div>
                                    <h4 className="font-medium text-sm">{insight.title}</h4>
                                    <p className="text-gray-400 text-sm mt-1">{insight.description}</p>
                                </div>
                            </div>
                        </motion.div>
                    ))
                )}
            </div>

            {/* Anomalies Section */}
            {anomalies.length > 0 && (
                <div className="glass-card p-4 border border-red-500/30 bg-red-500/5">
                    <div className="flex items-center gap-2 mb-3">
                        <AlertTriangle className="w-5 h-5 text-red-400" />
                        <h3 className="font-semibold text-red-400">Anomalies Detected</h3>
                    </div>
                    <div className="space-y-2">
                        {anomalies.slice(0, 3).map((anomaly, index) => (
                            <div key={index} className="text-sm">
                                <span className={`px-2 py-0.5 rounded text-xs ${anomaly.severity === 'alert' ? 'bg-red-500/20 text-red-400' : 'bg-yellow-500/20 text-yellow-400'
                                    }`}>
                                    {anomaly.type.replace(/_/g, ' ')}
                                </span>
                                <p className="text-gray-300 mt-1">
                                    {anomaly.merchant || anomaly.transaction_id}: {
                                        anomaly.decline_rate ? `${anomaly.decline_rate}% decline rate` :
                                            anomaly.amount ? `$${anomaly.amount.toLocaleString()} transaction` : ''
                                    }
                                </p>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Quick Actions */}
            <div className="glass-card p-4">
                <h4 className="font-medium text-sm mb-3">Quick Actions</h4>
                <div className="grid grid-cols-2 gap-2">
                    <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        className="p-3 bg-white/5 hover:bg-white/10 rounded-lg text-sm text-left transition-colors"
                    >
                        📊 View Forecast
                    </motion.button>
                    <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        className="p-3 bg-white/5 hover:bg-white/10 rounded-lg text-sm text-left transition-colors"
                    >
                        📈 Export Report
                    </motion.button>
                    <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        className="p-3 bg-white/5 hover:bg-white/10 rounded-lg text-sm text-left transition-colors"
                    >
                        🔍 Deep Analysis
                    </motion.button>
                    <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        className="p-3 bg-white/5 hover:bg-white/10 rounded-lg text-sm text-left transition-colors"
                    >
                        ⚙️ Configure
                    </motion.button>
                </div>
            </div>
        </div>
    )
}
