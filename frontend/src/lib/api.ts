import axios, { AxiosInstance } from 'axios';
import { 
  User, UserCreate, UserUpdate, ProfileUpdate, PasswordUpdate,
  ChatRequest, ChatResponse,
  Document, DocumentListResponse,
  Prompt, Template,
  PipelineConfig, PipelineConfigUpdate, AllPipelineConfigsResponse,
  RetrieverConfig, RetrieverConfigUpdate, AllRetrieverConfigsResponse,
  ContextCreate, ReindexResponse,
  AuthTokens, RefreshTokenRequest,
  ApiResponse
} from '@/types/api';
import { getToken, refreshToken as keycloakRefreshToken } from '@/lib/keycloak';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: '/api',
      timeout: 300000, // 5 minutos (300 segundos)
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Interceptor para adicionar token de autenticação
    this.client.interceptors.request.use(
      (config) => {
        const token = getToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Interceptor para refresh automático de token
    this.client.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config;

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const refreshed = await keycloakRefreshToken();
            if (refreshed) {
              const newToken = getToken();
              if (newToken) {
                originalRequest.headers.Authorization = `Bearer ${newToken}`;
                return this.client(originalRequest);
              }
            }
          } catch (refreshError) {
            // Se o refresh falhar, redirecionar para login
            window.location.href = '/login';
          }
        }

        return Promise.reject(error);
      }
    );
  }

  // Autenticação
  async refreshToken(data: RefreshTokenRequest): Promise<AuthTokens> {
    const response = await this.client.post<AuthTokens>('/auth/refresh', data);
    return response.data;
  }

  // Usuários
  async getProfile(): Promise<User> {
    const response = await this.client.get<User>('/users/profile');
    return response.data;
  }

  async getUsers(): Promise<User[]> {
    const response = await this.client.get<User[]>('/users/');
    return response.data;
  }

  async createUser(userData: UserCreate): Promise<User> {
    const response = await this.client.post<User>('/users/', userData);
    return response.data;
  }

  async updateUser(userId: number, userData: UserUpdate): Promise<User> {
    const response = await this.client.put<User>(`/users/${userId}`, userData);
    return response.data;
  }

  async deleteUser(userId: number): Promise<void> {
    await this.client.delete(`/users/${userId}`);
  }

  async updateProfile(profileData: ProfileUpdate): Promise<User> {
    const response = await this.client.put<User>('/users/profile', profileData);
    return response.data;
  }

  async updatePassword(passwordData: PasswordUpdate): Promise<void> {
    await this.client.put('/users/password', passwordData);
  }

  // Chat
  async chatTest(request: ChatRequest): Promise<ChatResponse> {
    const response = await this.client.post<ChatResponse>('/chat/test', request);
    return response.data;
  }

  async chatMulti(request: ChatRequest): Promise<ChatResponse> {
    const response = await this.client.post<ChatResponse>('/chat/multi', request);
    return response.data;
  }

  // Documentos
  async getDocuments(): Promise<DocumentListResponse> {
    const response = await this.client.get<DocumentListResponse>('/documents/');
    return response.data;
  }

  async getDocument(fileName: string): Promise<Document> {
    const response = await this.client.get<Document>(`/documents/${fileName}`);
    return response.data;
  }

  // Prompts
  async getPrompts(): Promise<Prompt[]> {
    const response = await this.client.get<Prompt[]>('/prompts/');
    return response.data;
  }

  async createPrompt(prompt: Omit<Prompt, 'id' | 'created_at' | 'updated_at'>): Promise<Prompt> {
    const response = await this.client.post<Prompt>('/prompts/', prompt);
    return response.data;
  }

  async updatePrompt(promptId: number, prompt: Partial<Prompt>): Promise<Prompt> {
    const response = await this.client.put<Prompt>(`/prompts/${promptId}`, prompt);
    return response.data;
  }

  async deletePrompt(promptId: number): Promise<void> {
    await this.client.delete(`/prompts/${promptId}`);
  }

  // Templates
  async getTemplates(): Promise<Template[]> {
    const response = await this.client.get<Template[]>('/templates/');
    return response.data;
  }

  async createTemplate(template: Omit<Template, 'id' | 'created_at' | 'updated_at'>): Promise<Template> {
    const response = await this.client.post<Template>('/templates/', template);
    return response.data;
  }

  async updateTemplate(templateId: number, template: Partial<Template>): Promise<Template> {
    const response = await this.client.put<Template>(`/templates/${templateId}`, template);
    return response.data;
  }

  async deleteTemplate(templateId: number): Promise<void> {
    await this.client.delete(`/templates/${templateId}`);
  }

  // Pipelines
  async getPipelineConfigurations(): Promise<AllPipelineConfigsResponse> {
    const response = await this.client.get<AllPipelineConfigsResponse>('/pipelines/configurations');
    return response.data;
  }

  async getPipelineConfiguration(pipelineName: string): Promise<PipelineConfig> {
    const response = await this.client.get<PipelineConfig>(`/pipelines/configurations/${pipelineName}`);
    return response.data;
  }

  async updatePipelineConfiguration(pipelineName: string, config: PipelineConfigUpdate): Promise<PipelineConfig> {
    const response = await this.client.put<PipelineConfig>(`/pipelines/configurations/${pipelineName}`, config);
    return response.data;
  }

  // Retrievers
  async getRetrieverConfigurations(): Promise<AllRetrieverConfigsResponse> {
    const response = await this.client.get<AllRetrieverConfigsResponse>('/retrievers/configurations');
    return response.data;
  }

  async updateRetrieverConfiguration(section: string, config: RetrieverConfigUpdate): Promise<RetrieverConfig> {
    const response = await this.client.put<RetrieverConfig>(`/retrievers/configurations/${section}`, config);
    return response.data;
  }

  // Contextos
  async createContext(context: ContextCreate): Promise<ApiResponse> {
    const response = await this.client.post<ApiResponse>('/contexts/', context);
    return response.data;
  }

  // Sistema
  async reindexDocuments(): Promise<ReindexResponse> {
    const response = await this.client.post<ReindexResponse>('/system/reindex');
    return response.data;
  }

  // Health
  async healthCheck(): Promise<ApiResponse> {
    const response = await this.client.get<ApiResponse>('/health/');
    return response.data;
  }

  async readinessCheck(): Promise<ApiResponse> {
    const response = await this.client.get<ApiResponse>('/health/ready');
    return response.data;
  }
}

export const apiClient = new ApiClient();
export default apiClient; 