import {
  runAnalyticCoarseSearch,
  runAnalyticSourceInversion,
  runDiffusionSimulation,
  runEvacuationPlanning,
  runParticleFilterInversion,
  type AlgorithmPayload,
  type AlgorithmRecord,
} from '@/api/algorithm'
import { buildCoarseSummary, type SmartMapRecord } from './useSmartMapInversion'

export type SmartMapAlgorithmPayload = AlgorithmPayload
export type SmartMapAlgorithmResult = AlgorithmRecord

export interface SmartMapExecutionResult<TRecord extends AlgorithmRecord = AlgorithmRecord> {
  result: TRecord | null
  error: string
}

export interface SmartMapCoarseExecutionResult extends SmartMapExecutionResult {
  summary: SmartMapRecord | null
}

function responseOk(response: { ok?: boolean; code?: number } | null | undefined): boolean {
  return response?.ok === true || response?.code === 200
}

function responseError(response: { message?: string | null } | null | undefined, fallback: string): string {
  return response?.message || fallback
}

export async function executeSmartMapDiffusion(payload: SmartMapAlgorithmPayload): Promise<SmartMapExecutionResult> {
  const response = await runDiffusionSimulation(payload)
  const ok = responseOk(response)
  const result = ok ? response.data as AlgorithmRecord : null
  if (!ok || !Array.isArray(result?.frames) || !result.frames.length) {
    return {
      result: null,
      error: responseError(response, '算法服务未返回有效帧数据'),
    }
  }
  return { result, error: '' }
}

export async function executeSmartMapCoarseSearch(
  observationPayload: SmartMapRecord,
  config: SmartMapRecord,
): Promise<SmartMapCoarseExecutionResult> {
  const response = await runAnalyticCoarseSearch({ observationPayload, config })
  const result = responseOk(response) ? response.data as AlgorithmRecord : null
  return {
    result,
    summary: buildCoarseSummary(result),
    error: result ? '' : responseError(response, '未知错误'),
  }
}

export async function executeSmartMapAnalyticRefinement(payload: SmartMapAlgorithmPayload) {
  const response = await runAnalyticSourceInversion(payload)
  const result = responseOk(response) ? response.data as AlgorithmRecord : null
  return {
    result,
    error: result ? '' : responseError(response, '未知错误'),
  }
}

export async function executeSmartMapParticleFilter(payload: SmartMapAlgorithmPayload) {
  const response = await runParticleFilterInversion(payload)
  const result = responseOk(response) ? response.data as AlgorithmRecord : null
  if (!result?.estimatedSource || typeof result.estimatedSource !== 'object') {
    return {
      result: null,
      error: responseError(response, '未返回估计源点'),
    }
  }
  const estimatedSource = result.estimatedSource as SmartMapRecord
  if (!estimatedSource.mapPoint) {
    return {
      result: null,
      error: responseError(response, '未返回估计源点'),
    }
  }
  return { result, error: '' }
}

export async function executeSmartMapEvacuationPlanning(payload: SmartMapAlgorithmPayload) {
  const response = await runEvacuationPlanning(payload)
  return {
    result: responseOk(response) ? response.data as AlgorithmRecord : null,
    error: responseError(response, '算法服务异常'),
  }
}
