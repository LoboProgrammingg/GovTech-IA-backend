// Tipos base para usuários
export interface User {
  id: number;
  email: string;
  full_name?: string;
  is_active: boolean;
  role: string;
}

export interface UserCreate {
  email: string;
  full_name?: string;
  password: string;
  role?: string;
}

export interface UserUpdate {
  email?: string;
  full_name?: string;
  is_active?: boolean;
  role?: string;
}

export interface ProfileUpdate {
  full_name?: string;
  email?: string;
}

export interface PasswordUpdate {
  current_password: string;
  new_password: string;
}

// Tipos para chat
export interface ChatRequest {
  pergunta: string;
  session_id: string;
  use_web_search?: boolean;
  use_reflection?: boolean;
}

export interface ChatResponse {
  resposta: string;
  session_id: string;
  web_search_used: boolean;
  reflection_used: boolean;
}

// Tipos para documentos
export interface Document {
  file_name: string;
  content: string;
}

export interface DocumentMetadata {
  file_name: string;
}

export interface DocumentListResponse {
  documents: DocumentMetadata[];
}

// Tipos para prompts
export interface Prompt {
  id: number;
  name: string;
  content: string;
  description?: string;
  created_at: string;
  updated_at: string;
}

// Tipos para templates
export interface Template {
  id: number;
  name: string;
  content: string;
  description?: string;
  created_at: string;
  updated_at: string;
}

// Tipos para pipelines
export interface PipelineConfig {
  name: string;
  config: Record<string, any>;
}

export interface PipelineConfigUpdate {
  config: Record<string, any>;
}

export interface AllPipelineConfigsResponse {
  configurations: PipelineConfig[];
}

// Tipos para retrievers
export interface RetrieverConfig {
  section: string;
  config: Record<string, any>;
}

export interface RetrieverConfigUpdate {
  config: Record<string, any>;
}

export interface AllRetrieverConfigsResponse {
  configurations: RetrieverConfig[];
}

// Tipos para contextos
export interface ContextCreate {
  nome: string;
  descricao?: string;
  dados: Record<string, any>;
}

// Tipos para sistema
export interface ReindexResponse {
  message: string;
  task_id?: string;
}

// Tipos para autenticação
export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  expires_in: number;
  token_type: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}

// Tipos para respostas da API
export interface ApiResponse<T = any> {
  message: string;
  data?: T;
  errors?: string[];
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
} 