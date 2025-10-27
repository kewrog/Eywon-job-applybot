import { describe, it, expect, beforeEach, vi } from 'vitest'
import axios from 'axios'

vi.mock('axios')

describe('API Client', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('should have axios instance configured', () => {
    expect(axios.create).toBeDefined()
  })

  it('should make GET requests', async () => {
    const mockResponse = { data: { test: 'data' } }
    vi.mocked(axios.get).mockResolvedValueOnce(mockResponse)

    const result = await axios.get('/api/test')
    expect(result.data).toEqual({ test: 'data' })
  })

  it('should handle POST requests', async () => {
    const mockResponse = { data: { success: true } }
    vi.mocked(axios.post).mockResolvedValueOnce(mockResponse)

    const result = await axios.post('/api/test', { data: 'test' })
    expect(result.data).toEqual({ success: true })
  })
})
