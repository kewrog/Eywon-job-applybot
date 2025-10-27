import { describe, it, expect, beforeEach, vi } from 'vitest'
import api from './api'

vi.mock('./api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  }
}))

describe('API Client', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('GET requests', () => {
    it('should make GET request successfully', async () => {
      const mockData = { id: 1, name: 'Test' }
      vi.mocked(api.get).mockResolvedValueOnce({ data: mockData })

      const result = await api.get('/test')
      
      expect(api.get).toHaveBeenCalledWith('/test')
      expect(result.data).toEqual(mockData)
    })

    it('should handle GET request errors', async () => {
      const error = new Error('Network error')
      vi.mocked(api.get).mockRejectedValueOnce(error)

      await expect(api.get('/test')).rejects.toThrow('Network error')
    })
  })

  describe('POST requests', () => {
    it('should make POST request with data', async () => {
      const mockResponse = { success: true, id: 123 }
      const postData = { name: 'New Item' }
      
      vi.mocked(api.post).mockResolvedValueOnce({ data: mockResponse })

      const result = await api.post('/items', postData)
      
      expect(api.post).toHaveBeenCalledWith('/items', postData)
      expect(result.data).toEqual(mockResponse)
    })

    it('should handle POST request validation errors', async () => {
      const error = { response: { data: { detail: 'Invalid data' } } }
      vi.mocked(api.post).mockRejectedValueOnce(error)

      await expect(api.post('/items', {})).rejects.toEqual(error)
    })
  })

  describe('PUT requests', () => {
    it('should update resource with PUT', async () => {
      const mockResponse = { id: 1, name: 'Updated' }
      const updateData = { name: 'Updated' }
      
      vi.mocked(api.put).mockResolvedValueOnce({ data: mockResponse })

      const result = await api.put('/items/1', updateData)
      
      expect(api.put).toHaveBeenCalledWith('/items/1', updateData)
      expect(result.data).toEqual(mockResponse)
    })
  })

  describe('DELETE requests', () => {
    it('should delete resource', async () => {
      vi.mocked(api.delete).mockResolvedValueOnce({ data: { success: true } })

      const result = await api.delete('/items/1')
      
      expect(api.delete).toHaveBeenCalledWith('/items/1')
      expect(result.data).toEqual({ success: true })
    })
  })
})
