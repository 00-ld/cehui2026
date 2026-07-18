import request from '@/utils/request'
import type { ApiResult } from '@/types/api'

export interface EnvironmentReadingRecord {
  id: number
  source: string
  windSpeed?: number | null
  windDirection?: number | null
  temperature?: number | null
  humidity?: number | null
  pressure?: number | null
  noise?: number | null
  observedAt: string
  createdAt?: string
}

export const reqEnvironmentReadingLatest = () =>
  request.get<null, ApiResult<EnvironmentReadingRecord | null>>('/environment-reading/latest')

export const reqEnvironmentReadingRecent = (limit = 50) =>
  request.get<null, ApiResult<EnvironmentReadingRecord[]>>('/environment-reading/recent', {
    params: { limit },
  })
