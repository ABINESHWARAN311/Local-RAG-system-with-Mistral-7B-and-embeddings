import React, { useEffect } from 'react'
import { useRAGStore } from '../store/ragStore'

export function SystemStatus() {
  const { systemInfo, getSystemInfo, getVectorStoreStats, vectorStoreStats } = useRAGStore()

  useEffect(() => {
    const loadInfo = async () => {
      await getSystemInfo()
      await getVectorStoreStats()
    }
    loadInfo()
    const interval = setInterval(loadInfo, 30000) // Refresh every 30s
    return () => clearInterval(interval)
  }, [getSystemInfo, getVectorStoreStats])

  if (!systemInfo) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-center py-8">
          <svg className="animate-spin h-6 w-6 text-gray-400 mr-3" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <span className="text-gray-600">Loading system information...</span>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="flex items-center mb-6">
        <div className="w-8 h-8 bg-indigo-100 rounded-lg flex items-center justify-center mr-3">
          <svg className="w-4 h-4 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
          </svg>
        </div>
        <h2 className="text-xl font-semibold text-gray-900">System Status</h2>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {/* Embedding Model */}
        <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <div className="flex items-center mb-3">
            <svg className="w-5 h-5 text-blue-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 4V2a1 1 0 011-1h8a1 1 0 011 1v2m-9 0h10m-9 0V1m10 3V1m0 3l1 1v16a2 2 0 01-2 2H6a2 2 0 01-2-2V5l1-1z" />
            </svg>
            <h3 className="font-semibold text-sm text-blue-800">Embedding Model</h3>
          </div>
          <div className="space-y-1">
            <p className="text-sm font-medium text-gray-900">{systemInfo.embedding_model.model_name}</p>
            <div className="flex justify-between text-xs text-gray-600">
              <span>Device: {systemInfo.embedding_model.device}</span>
              <span>Dimensions: {systemInfo.embedding_model.embedding_dimension}</span>
            </div>
          </div>
        </div>

        {/* LLM Model */}
        <div className="p-4 bg-purple-50 border border-purple-200 rounded-lg">
          <div className="flex items-center mb-3">
            <svg className="w-5 h-5 text-purple-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            <h3 className="font-semibold text-sm text-purple-800">Language Model</h3>
          </div>
          <div className="space-y-1">
            <p className="text-sm font-medium text-gray-900">{systemInfo.llm_model.model_name}</p>
            <div className="flex justify-between text-xs text-gray-600">
              <span>Device: {systemInfo.llm_model.device}</span>
              <span>Quantization: {systemInfo.llm_model.quantization}</span>
            </div>
          </div>
        </div>

        {/* Vector Store */}
        <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex items-center mb-3">
            <svg className="w-5 h-5 text-green-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4" />
            </svg>
            <h3 className="font-semibold text-sm text-green-800">Vector Database</h3>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-lg font-bold text-gray-900">{vectorStoreStats?.total_vectors || 0}</p>
              <p className="text-xs text-gray-600">Total Vectors</p>
            </div>
            <div>
              <p className="text-lg font-bold text-gray-900">{vectorStoreStats?.metadata_entries || 0}</p>
              <p className="text-xs text-gray-600">Documents</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
