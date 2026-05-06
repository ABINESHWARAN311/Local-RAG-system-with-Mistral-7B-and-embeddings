import { create } from 'zustand'
import api from '../api/client'

export const useRAGStore = create((set, get) => ({
  // State
  documents: [],
  queryHistory: [],
  systemInfo: null,
  loading: false,
  error: null,
  vectorStoreStats: null,

  // Actions
  uploadDocument: async (file) => {
    set({ loading: true, error: null })
    try {
      const formData = new FormData()
      formData.append('file', file)
      const response = await api.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      set((state) => ({
        documents: [...state.documents, response.data],
        loading: false
      }))
      return response.data
    } catch (error) {
      set({ error: error.message, loading: false })
      throw error
    }
  },

  queryDocuments: async (question, k = 5) => {
    set({ loading: true, error: null })
    try {
      const response = await api.post('/query', { question, k })
      set((state) => ({
        queryHistory: [...state.queryHistory, response.data],
        loading: false
      }))
      return response.data
    } catch (error) {
      set({ error: error.message, loading: false })
      throw error
    }
  },

  getSystemInfo: async () => {
    try {
      const response = await api.get('/system/info')
      set({ systemInfo: response.data })
      return response.data
    } catch (error) {
      set({ error: error.message })
      throw error
    }
  },

  getVectorStoreStats: async () => {
    try {
      const response = await api.get('/vector-store/stats')
      set({ vectorStoreStats: response.data })
      return response.data
    } catch (error) {
      set({ error: error.message })
      throw error
    }
  },

  getDocuments: async () => {
    try {
      const response = await api.get('/documents/list')
      const docs = (response.data.documents || []).map((name) => ({ document_name: name }))
      set({ documents: docs })
      return docs
    } catch (error) {
      set({ error: error.message })
      throw error
    }
  },

  clearSelectedDocuments: async (documentNames) => {
    set({ loading: true, error: null })
    try {
      const response = await api.post('/vector-store/clear-documents', { documents: documentNames })
      set((state) => ({
        documents: state.documents.filter((doc) => !documentNames.includes(doc.document_name)),
        vectorStoreStats: {
          ...state.vectorStoreStats,
          total_vectors: response.data.remaining_vectors,
          metadata_entries: response.data.remaining_documents
        },
        loading: false
      }))
      return response.data
    } catch (error) {
      set({ error: error.message, loading: false })
      throw error
    }
  },

  clearVectorStore: async () => {
    set({ loading: true, error: null })
    try {
      const response = await api.delete('/vector-store/clear')
      set({
        documents: [],
        queryHistory: [],
        vectorStoreStats: null,
        loading: false
      })
      return response.data
    } catch (error) {
      set({ error: error.message, loading: false })
      throw error
    }
  },

  clearError: () => set({ error: null }),
  clearHistory: () => set({ queryHistory: [] })
}))
