'use client'

import { motion } from 'framer-motion'
import {
    LayoutDashboard,
    MessageSquare,
    FileText,
    Settings,
    TrendingUp,
    CreditCard
} from 'lucide-react'

type TabType = 'dashboard' | 'chat' | 'reports'

interface SidebarProps {
    activeTab: TabType
    setActiveTab: (tab: TabType) => void
}

export default function Sidebar({ activeTab, setActiveTab }: SidebarProps) {
    const menuItems = [
        { id: 'dashboard' as TabType, label: 'Dashboard', icon: LayoutDashboard },
        { id: 'chat' as TabType, label: 'AI Assistant', icon: MessageSquare },
        { id: 'reports' as TabType, label: 'Reports', icon: FileText },
    ]

    return (
        <aside className="fixed left-0 top-0 h-full w-64 glass-card m-2 p-4 flex flex-col">
            {/* Logo */}
            <div className="flex items-center gap-3 mb-8 p-2">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                    <TrendingUp className="w-6 h-6 text-white" />
                </div>
                <div>
                    <h2 className="font-bold text-lg">PaymentAI</h2>
                    <p className="text-xs text-gray-400">Intelligence Platform</p>
                </div>
            </div>

            {/* Navigation */}
            <nav className="flex-1 space-y-2">
                {menuItems.map((item) => {
                    const Icon = item.icon
                    const isActive = activeTab === item.id

                    return (
                        <motion.button
                            key={item.id}
                            whileHover={{ x: 4 }}
                            whileTap={{ scale: 0.98 }}
                            onClick={() => setActiveTab(item.id)}
                            className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${isActive
                                    ? 'bg-gradient-to-r from-blue-500/20 to-purple-600/20 text-white border border-blue-500/30'
                                    : 'text-gray-400 hover:text-white hover:bg-white/5'
                                }`}
                        >
                            <Icon className={`w-5 h-5 ${isActive ? 'text-blue-400' : ''}`} />
                            <span className="font-medium">{item.label}</span>
                            {isActive && (
                                <motion.div
                                    layoutId="activeTab"
                                    className="ml-auto w-1.5 h-1.5 rounded-full bg-blue-400"
                                />
                            )}
                        </motion.button>
                    )
                })}
            </nav>

            {/* Card Schemes */}
            <div className="mt-auto pt-4 border-t border-white/10">
                <p className="text-xs text-gray-500 mb-3 px-2">Supported Schemes</p>
                <div className="flex gap-2">
                    <div className="flex-1 visa-gradient rounded-lg p-3 flex items-center justify-center">
                        <span className="text-white font-bold text-sm">VISA</span>
                    </div>
                    <div className="flex-1 mastercard-gradient rounded-lg p-3 flex items-center justify-center">
                        <CreditCard className="w-5 h-5 text-white" />
                    </div>
                </div>
            </div>

            {/* Settings */}
            <motion.button
                whileHover={{ x: 4 }}
                className="mt-4 flex items-center gap-3 px-4 py-3 rounded-xl text-gray-400 hover:text-white hover:bg-white/5 transition-all"
            >
                <Settings className="w-5 h-5" />
                <span className="font-medium">Settings</span>
            </motion.button>
        </aside>
    )
}
