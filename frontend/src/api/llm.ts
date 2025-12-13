import { useAuthStore } from '@/stores/auth';

const API_PREFIX = '/api';
const LLM_BASE = `${API_PREFIX}/llm-config`;

export type CouncilVoteStrategy = 'two_thirds' | 'majority' | 'consensus';

export interface CouncilModelConfig {
  slot: string;
  label?: string | null;
  provider?: string | null;
  base_url?: string | null;
  model?: string | null;
  temperature?: number | null;
  weight?: number | null;
}

export interface CouncilConfig {
  enabled: boolean;
  vote_strategy: CouncilVoteStrategy;
  models: CouncilModelConfig[];
}

export interface FlowLLMOverride {
  flow: 'concept' | 'blueprint' | 'outline' | 'writing' | 'evaluation' | 'extraction' | 'inspiration' | 'assistant' | 'council';
  provider?: string | null;
  base_url?: string | null;
  model?: string | null;
  api_key?: string | null;
}

export interface LLMConfig {
  user_id: number;
  llm_provider_url: string | null;
  llm_provider_api_key: string | null;
  llm_provider_model: string | null;
  embedding_provider: string | null;
  embedding_base_url: string | null;
  embedding_api_key: string | null;
  embedding_model: string | null;
  rerank_provider: string | null;
  rerank_model: string | null;
  council_config: CouncilConfig | null;
  flow_overrides: FlowLLMOverride[] | null;
}

export interface LLMConfigCreate {
  llm_provider_url?: string | null;
  llm_provider_api_key?: string | null;
  llm_provider_model?: string | null;
  embedding_provider?: string | null;
  embedding_base_url?: string | null;
  embedding_api_key?: string | null;
  embedding_model?: string | null;
  rerank_provider?: string | null;
  rerank_model?: string | null;
  council_config?: CouncilConfig | null;
  flow_overrides?: FlowLLMOverride[] | null;
}

const getHeaders = () => {
  const authStore = useAuthStore();
  return {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${authStore.token}`,
  };
};

export const getLLMConfig = async (): Promise<LLMConfig | null> => {
  const response = await fetch(LLM_BASE, {
    method: 'GET',
    headers: getHeaders(),
  });
  if (response.status === 404) {
    return null;
  }
  if (!response.ok) {
    throw new Error('Failed to fetch LLM config');
  }
  return response.json();
};

export const createOrUpdateLLMConfig = async (config: LLMConfigCreate): Promise<LLMConfig> => {
  const response = await fetch(LLM_BASE, {
    method: 'PUT',
    headers: getHeaders(),
    body: JSON.stringify(config),
  });
  if (!response.ok) {
    throw new Error('Failed to save LLM config');
  }
  return response.json();
};

export const testLLMConfig = async (config: LLMConfigCreate): Promise<{ status: string; model?: string; base_url?: string; preview?: string }> => {
  const headers = getHeaders();
  const response = await fetch(`${LLM_BASE}/test`, {
    method: 'POST',
    headers,
    body: JSON.stringify(config),
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    const message = (errorData && errorData.detail) ? errorData.detail : '連線測試失敗';
    throw new Error(message);
  }
  return response.json();
};

export const testEmbeddingConfig = async (config: LLMConfigCreate): Promise<{ status: string; provider?: string; model?: string; base_url?: string; dimension?: number }> => {
  const headers = getHeaders();
  const response = await fetch(`${LLM_BASE}/test-embedding`, {
    method: 'POST',
    headers,
    body: JSON.stringify(config),
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    const message = (errorData && errorData.detail) ? errorData.detail : '嵌入模型測試失敗';
    throw new Error(message);
  }
  return response.json();
};

export const deleteLLMConfig = async (): Promise<void> => {
  const response = await fetch(LLM_BASE, {
    method: 'DELETE',
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to delete LLM config');
  }
};
