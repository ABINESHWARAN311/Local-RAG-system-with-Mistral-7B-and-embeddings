import React, { useState, useEffect } from 'react'
import { useRAGStore } from '../store/ragStore'

export function QueryChat() {
  const [question, setQuestion] = useState('')
  const [k, setK] = useState(5)
  const [response, setResponse] = useState(null)
  const [showClearModal, setShowClearModal] = useState(false)
  const [showConfirmModal, setShowConfirmModal] = useState(false)
  const [selectedDocs, setSelectedDocs] = useState([])
  const { queryDocuments, queryHistory, loading, error, vectorStoreStats, getVectorStoreStats, documents, getDocuments, clearSelectedDocuments } = useRAGStore()

  useEffect(() => {
    getVectorStoreStats()
    getDocuments()
  }, [getVectorStoreStats, getDocuments])

  const handleQuery = async (e) => {
    e.preventDefault()
    if (!question.trim()) return

    try {
      const result = await queryDocuments(question, k)
      setResponse(result)
      setQuestion('')
    } catch (err) {
      console.error('Query failed:', err)
    }
  }

  const toggleDocumentSelection = (documentName) => {
    setSelectedDocs((current) =>
      current.includes(documentName)
        ? current.filter((name) => name !== documentName)
        : [...current, documentName]
    )
  }

  const handleSelectAll = () => {
    if (selectedDocs.length === documents.length) {
      setSelectedDocs([])
    } else {
      setSelectedDocs(documents.map((doc) => doc.document_name))
    }
  }

  const handleDeleteSelected = async () => {
    if (selectedDocs.length === 0) return
    setShowConfirmModal(true)
  }

  const handleConfirmDelete = async () => {
    try {
      await clearSelectedDocuments(selectedDocs)
      setSelectedDocs([])
      setShowConfirmModal(false)
      setShowClearModal(false)
    } catch (err) {
      console.error('Clear selected docs failed:', err)
      setShowConfirmModal(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Query Input Section */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center mb-6">
          <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center mr-3">
            <svg className="w-4 h-4 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h2 className="text-xl font-semibold text-gray-900">Ask Questions</h2>
        </div>

        <form onSubmit={handleQuery} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Your Question
            </label>
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask a question about your uploaded documents..."
              disabled={loading}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              rows={3}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Context Documents: {k}
            </label>
            <input
              type="range"
              min="1"
              max="20"
              value={k}
              onChange={(e) => setK(parseInt(e.target.value))}
              disabled={loading}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>1</span>
              <span>10</span>
              <span>20</span>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <button
              type="button"
              onClick={() => setShowClearModal(true)}
              className="w-full sm:w-auto py-3 px-4 rounded-lg font-medium bg-red-600 text-white hover:bg-red-700 focus:ring-2 focus:ring-red-500 focus:ring-offset-2"
            >
              Manage Uploaded Documents
            </button>
            <button
              type="submit"
              disabled={!question.trim() || loading}
              className={`w-full sm:w-auto py-3 px-4 rounded-lg font-medium transition-colors ${
                !question.trim() || loading
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-blue-600 text-white hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2'
              }`}
            >
            {loading ? (
              <div className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Analyzing documents...
              </div>
            ) : (
              'Get Answer'
            )}
          </button>
        </div>
        </form>

        {error && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
            <div className="flex items-center">
              <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
              {error}
            </div>
          </div>
        )}
      </div>

      {showClearModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 px-4 py-6">
          <div className="relative w-full max-w-2xl rounded-2xl bg-white shadow-xl ring-1 ring-black/10">
            <div className="flex items-center justify-between border-b border-gray-200 px-6 py-4">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Clear document chunks and vectors</h3>
                <p className="text-sm text-gray-500">Select documents to remove only their vectors from the RAG store.</p>
              </div>
              <button
                type="button"
                onClick={() => setShowClearModal(false)}
                className="rounded-full p-2 text-gray-500 hover:bg-gray-100 hover:text-gray-700"
              >
                <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M10 8.586l4.95-4.95a1 1 0 111.414 1.414L11.414 10l4.95 4.95a1 1 0 01-1.414 1.414L10 11.414l-4.95 4.95a1 1 0 01-1.414-1.414L8.586 10 3.636 5.05a1 1 0 011.414-1.414L10 8.586z" clipRule="evenodd" />
                </svg>
              </button>
            </div>

            <div className="max-h-[420px] space-y-4 overflow-y-auto p-6">
              <div className="flex items-center justify-between gap-3">
                <p className="text-sm font-medium text-gray-700">Uploaded documents</p>
                <button
                  type="button"
                  onClick={handleSelectAll}
                  className="rounded-full border border-gray-300 bg-white px-3 py-1 text-sm font-medium text-gray-700 hover:bg-gray-50"
                >
                  {selectedDocs.length === documents.length ? 'Clear selection' : 'Select all'}
                </button>
              </div>

              {documents.length === 0 ? (
                <div className="rounded-xl border border-dashed border-gray-300 bg-gray-50 p-6 text-center text-sm text-gray-500">
                  No uploaded documents found yet.
                </div>
              ) : (
                <div className="space-y-3">
                  {documents.map((doc) => {
                    const isSelected = selectedDocs.includes(doc.document_name)
                    return (
                      <button
                        key={doc.document_name}
                        type="button"
                        onClick={() => toggleDocumentSelection(doc.document_name)}
                        className={`w-full rounded-xl border px-4 py-4 text-left transition ${
                          isSelected ? 'border-blue-500 bg-blue-50' : 'border-gray-200 bg-white hover:border-gray-300'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-4">
                          <div>
                            <p className="text-sm font-medium text-gray-900">{doc.document_name}</p>
                            <p className="text-xs text-gray-500">Click to select or deselect</p>
                          </div>
                          <span className={`flex h-8 w-8 items-center justify-center rounded-full border ${
                            isSelected ? 'border-blue-500 bg-blue-600 text-white' : 'border-gray-300 bg-white text-gray-400'
                          }`}>
                            {isSelected ? (
                              <svg className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                                <path fillRule="evenodd" d="M16.704 5.293a1 1 0 00-1.414-1.414L8 11.17 4.71 7.88A1 1 0 003.296 9.296l4.25 4.25a1 1 0 001.414 0l7.744-7.744z" clipRule="evenodd" />
                              </svg>
                            ) : (
                              <svg className="h-4 w-4" viewBox="0 0 20 20" fill="none" stroke="currentColor">
                                <circle cx="10" cy="10" r="4" strokeWidth="2" />
                              </svg>
                            )}
                          </span>
                        </div>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>

            <div className="flex flex-col gap-3 border-t border-gray-200 px-6 py-4 sm:flex-row sm:items-center sm:justify-between">
              <p className="text-sm text-gray-600">Selected documents: {selectedDocs.length}</p>
              <div className="flex gap-3">
                <button
                  type="button"
                  onClick={() => setShowClearModal(false)}
                  className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={handleDeleteSelected}
                  disabled={selectedDocs.length === 0}
                  className={`rounded-lg px-4 py-2 text-sm font-medium text-white ${
                    selectedDocs.length === 0
                      ? 'bg-gray-300 cursor-not-allowed'
                      : 'bg-red-600 hover:bg-red-700'
                  }`}
                >
                  Delete selected
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {showConfirmModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 px-4 py-6">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl ring-1 ring-black/10">
            <div className="flex items-start justify-between">
              <div>
                <h4 className="text-lg font-semibold text-gray-900">Confirm deletion</h4>
                <p className="mt-2 text-sm text-gray-600">
                  Are you sure you want to remove chunks and vectors for {selectedDocs.length} selected document(s)?
                </p>
              </div>
              <button
                type="button"
                onClick={() => setShowConfirmModal(false)}
                className="rounded-full p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
              >
                <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M10 8.586l4.95-4.95a1 1 0 111.414 1.414L11.414 10l4.95 4.95a1 1 0 01-1.414 1.414L10 11.414l-4.95 4.95a1 1 0 01-1.414-1.414L8.586 10 3.636 5.05a1 1 0 011.414-1.414L10 8.586z" clipRule="evenodd" />
                </svg>
              </button>
            </div>
            <div className="mt-6 flex justify-end gap-3">
              <button
                type="button"
                onClick={() => setShowConfirmModal(false)}
                className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleConfirmDelete}
                className="rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
              >
                OK, delete
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Response Section */}
      {response && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center mb-6">
            <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center mr-3">
              <svg className="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h3 className="text-xl font-semibold text-gray-900">AI Response</h3>
          </div>

          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
            <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">{response.answer}</p>
          </div>

          {response.sources && response.sources.length > 0 && (
            <div>
              <div className="flex items-center mb-4">
                <svg className="w-5 h-5 text-gray-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <h4 className="text-lg font-medium text-gray-900">Source Documents</h4>
              </div>
              <div className="space-y-3">
                {response.sources.map((source, idx) => (
                  <div key={idx} className="flex items-center justify-between p-3 bg-gray-50 border border-gray-200 rounded-lg">
                    <div className="flex-1">
                      <p className="font-medium text-sm text-gray-900">{source.document}</p>
                      <p className="text-xs text-gray-600">
                        Page {source.page} • Chunk {source.chunk_id}
                      </p>
                    </div>
                    <div className="flex items-center">
                      <span className="text-xs font-medium text-blue-600 bg-blue-100 px-2 py-1 rounded">
                        {(source.similarity_score * 100).toFixed(1)}% match
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Vector Store Stats */}
      {vectorStoreStats && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center mb-4">
            <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center mr-3">
              <svg className="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <h4 className="text-lg font-medium text-gray-900">Vector Store Status</h4>
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center p-3 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-900">{vectorStoreStats.total_vectors}</p>
              <p className="text-sm text-gray-600">Total Vectors</p>
            </div>
            <div className="text-center p-3 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-900">{vectorStoreStats.embedding_dimension}</p>
              <p className="text-sm text-gray-600">Dimensions</p>
            </div>
            <div className="text-center p-3 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-900">{vectorStoreStats.metadata_entries}</p>
              <p className="text-sm text-gray-600">Documents</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
