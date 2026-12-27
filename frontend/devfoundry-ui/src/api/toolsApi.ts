import axios from 'axios'
import http from './http'
import type { ToolDescriptor, ToolRunRequest, ToolRunResult } from '@/types/tool'

export const toolsApi = {
  async getTools(): Promise<ToolDescriptor[]> {
    const response = await http.get<ToolDescriptor[]>('/api/tools')
    return response.data
  },

  async runTool(toolId: string, request: ToolRunRequest): Promise<ToolRunResult> {
    try {
      const response = await http.post<ToolRunResult>(`/api/tools/${toolId}/run`, request)
      return response.data
    } catch (error) {
      // Tool validation is a normal result in this API. Only recognize its
      // documented 400 response; never display an unexpected response body.
      if (axios.isAxiosError<Partial<ToolRunResult>>(error) && error.response?.status === 400) {
        const result = error.response.data
        if (result?.success === false && typeof result.errorMessage === 'string' && result.errorMessage.trim()) {
          return { success: false, errorMessage: result.errorMessage, metadata: {} }
        }
      }
      throw error
    }
  }
}
