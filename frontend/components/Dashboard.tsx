'use client'

import { motion } from 'framer-motion'
import {
    LineChart,
    Line,
    BarChart,
    Bar,
    PieChart,
    Pie,
    Cell,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    Legend,
    Area,
    AreaChart
} from 'recharts'
import { TrendingUp, TrendingDown, DollarSign, CreditCard, CheckCircle, XCircle } from 'lucide-react'

interface DashboardProps {
    metrics: any
    loading: boolean
}

const COLORS = ['#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981']

export default function Dashboard({ metrics, loading }: DashboardProps) {
    if (loading) {
        return (
            <div className="flex items-center justify-center h-96">
                <div className="text-center">
                    <div className="animate-spin w-12 h-12 border-3 border-blue-500 border-t-transparent rounded-full mx-auto mb-4"></div>
                    <p className="text-gray-400">Loading dashboard data...</p>
                </div>
            </div>
        )
    }

    if (!metrics) {
        return (
            <div className="glass-card p-8 text-center">
                <p className="text-gray-400">No data available. Make sure the backend is running.</p>
            </div>
        )
    }

    const auth = metrics.authorization || {}
    const settlement = metrics.settlement || {}
    const cross = metrics.cross_analysis || {}

    // Prepare chart data
    const schemeData = auth.by_scheme ? Object.entries(auth.by_scheme).map(([name, value]) => ({
        name,
        value
    })) : []

    const declineData = auth.decline_reasons ? Object.entries(auth.decline_reasons).map(([name, value]) => ({
        name: name.length > 15 ? name.substring(0, 15) + '...' : name,
        count: value
    })) : []

    const settlementByScheme = settlement.by_scheme ? Object.entries(settlement.by_scheme).map(([name, value]) => ({
        name,
        amount: value
    })) : []

    return (
        <div className="space-y-4">
            {/* Key Metrics Row */}
            <div className="grid grid-cols-4 gap-4">
                <MetricCard
                    title="Total Transactions"
                    value={auth.total_transactions?.toLocaleString() || '0'}
                    icon={<CreditCard className="w-5 h-5" />}
                    trend={`${auth.approval_rate || 0}% approved`}
                    trendUp={true}
                    color="blue"
                />
                <MetricCard
                    title="Approval Rate"
                    value={`${auth.approval_rate || 0}%`}
                    icon={<CheckCircle className="w-5 h-5" />}
                    trend={`${auth.declined_count || 0} declined`}
                    trendUp={(auth.approval_rate || 0) > 90}
                    color="green"
                />
                <MetricCard
                    title="Total Settled"
                    value={`$${((settlement.total_gross || 0) / 1000).toFixed(0)}K`}
                    icon={<DollarSign className="w-5 h-5" />}
                    trend={`${settlement.total_batches || 0} batches`}
                    trendUp={true}
                    color="purple"
                />
                <MetricCard
                    title="Total Fees"
                    value={`$${((settlement.total_interchange_fees || 0) + (settlement.total_scheme_fees || 0)).toFixed(0)}`}
                    icon={<TrendingUp className="w-5 h-5" />}
                    trend={`${cross.fee_percentage || 0}% of volume`}
                    trendUp={false}
                    color="orange"
                />
            </div>

            {/* Charts Row 1 */}
            <div className="grid grid-cols-2 gap-4">
                {/* Card Scheme Distribution */}
                <div className="glass-card p-4">
                    <h3 className="text-lg font-semibold mb-4">Transactions by Card Scheme</h3>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                                <Pie
                                    data={schemeData}
                                    cx="50%"
                                    cy="50%"
                                    innerRadius={60}
                                    outerRadius={90}
                                    paddingAngle={5}
                                    dataKey="value"
                                >
                                    {schemeData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                    ))}
                                </Pie>
                                <Tooltip
                                    contentStyle={{
                                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: '8px'
                                    }}
                                />
                                <Legend />
                            </PieChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                {/* Decline Reasons */}
                <div className="glass-card p-4">
                    <h3 className="text-lg font-semibold mb-4">Decline Reasons</h3>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={declineData} layout="vertical">
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                                <XAxis type="number" stroke="#9ca3af" />
                                <YAxis dataKey="name" type="category" stroke="#9ca3af" width={100} />
                                <Tooltip
                                    contentStyle={{
                                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: '8px'
                                    }}
                                />
                                <Bar dataKey="count" fill="#ef4444" radius={[0, 4, 4, 0]} />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            </div>

            {/* Charts Row 2 */}
            <div className="grid grid-cols-2 gap-4">
                {/* Settlement by Scheme */}
                <div className="glass-card p-4">
                    <h3 className="text-lg font-semibold mb-4">Settlement Amount by Scheme</h3>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={settlementByScheme}>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                                <XAxis dataKey="name" stroke="#9ca3af" />
                                <YAxis stroke="#9ca3af" tickFormatter={(v) => `$${(v / 1000).toFixed(0)}K`} />
                                <Tooltip
                                    formatter={(value: number) => [`$${value.toLocaleString()}`, 'Amount']}
                                    contentStyle={{
                                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: '8px'
                                    }}
                                />
                                <Bar dataKey="amount" radius={[4, 4, 0, 0]}>
                                    {settlementByScheme.map((entry, index) => (
                                        <Cell
                                            key={`cell-${index}`}
                                            fill={entry.name === 'Visa' ? '#1a1f71' : '#eb001b'}
                                        />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                {/* Fee Breakdown */}
                <div className="glass-card p-4">
                    <h3 className="text-lg font-semibold mb-4">Fee Breakdown</h3>
                    <div className="h-64 flex items-center justify-center">
                        <div className="grid grid-cols-2 gap-8 w-full px-8">
                            <div className="text-center">
                                <div className="text-4xl font-bold text-blue-400">
                                    ${settlement.total_interchange_fees?.toLocaleString() || '0'}
                                </div>
                                <p className="text-gray-400 mt-2">Interchange Fees</p>
                                <div className="w-full bg-gray-700 rounded-full h-2 mt-3">
                                    <div
                                        className="bg-blue-500 h-2 rounded-full"
                                        style={{ width: `${settlement.total_interchange_fees ? 75 : 0}%` }}
                                    ></div>
                                </div>
                            </div>
                            <div className="text-center">
                                <div className="text-4xl font-bold text-purple-400">
                                    ${settlement.total_scheme_fees?.toLocaleString() || '0'}
                                </div>
                                <p className="text-gray-400 mt-2">Scheme Fees</p>
                                <div className="w-full bg-gray-700 rounded-full h-2 mt-3">
                                    <div
                                        className="bg-purple-500 h-2 rounded-full"
                                        style={{ width: `${settlement.total_scheme_fees ? 25 : 0}%` }}
                                    ></div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Settlement Status */}
            <div className="glass-card p-4">
                <h3 className="text-lg font-semibold mb-4">Settlement Status Overview</h3>
                <div className="grid grid-cols-4 gap-4">
                    {settlement.by_status && Object.entries(settlement.by_status).map(([status, count]: [string, any]) => (
                        <div
                            key={status}
                            className={`p-4 rounded-lg ${status === 'Completed' ? 'bg-green-500/10 border border-green-500/30' :
                                    status === 'Pending' ? 'bg-yellow-500/10 border border-yellow-500/30' :
                                        'bg-gray-500/10 border border-gray-500/30'
                                }`}
                        >
                            <div className="text-2xl font-bold">{count}</div>
                            <p className="text-gray-400 text-sm">{status} Batches</p>
                        </div>
                    ))}
                    <div className="p-4 rounded-lg bg-blue-500/10 border border-blue-500/30">
                        <div className="text-2xl font-bold">{settlement.total_transaction_count?.toLocaleString() || 0}</div>
                        <p className="text-gray-400 text-sm">Total Tx Settled</p>
                    </div>
                </div>
            </div>
        </div>
    )
}

interface MetricCardProps {
    title: string
    value: string
    icon: React.ReactNode
    trend: string
    trendUp: boolean
    color: 'blue' | 'green' | 'purple' | 'orange'
}

function MetricCard({ title, value, icon, trend, trendUp, color }: MetricCardProps) {
    const colorClasses = {
        blue: 'from-blue-500/20 to-blue-600/10 border-blue-500/30',
        green: 'from-green-500/20 to-green-600/10 border-green-500/30',
        purple: 'from-purple-500/20 to-purple-600/10 border-purple-500/30',
        orange: 'from-orange-500/20 to-orange-600/10 border-orange-500/30',
    }

    const iconClasses = {
        blue: 'text-blue-400',
        green: 'text-green-400',
        purple: 'text-purple-400',
        orange: 'text-orange-400',
    }

    return (
        <motion.div
            whileHover={{ scale: 1.02, y: -2 }}
            className={`glass-card p-4 bg-gradient-to-br ${colorClasses[color]} border`}
        >
            <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">{title}</span>
                <span className={iconClasses[color]}>{icon}</span>
            </div>
            <div className="text-2xl font-bold mb-1">{value}</div>
            <div className={`flex items-center gap-1 text-sm ${trendUp ? 'text-green-400' : 'text-red-400'}`}>
                {trendUp ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                <span>{trend}</span>
            </div>
        </motion.div>
    )
}
