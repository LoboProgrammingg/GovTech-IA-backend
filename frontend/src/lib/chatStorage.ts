interface ChatMessage {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  webSearchUsed?: boolean;
  reflectionUsed?: boolean;
}

interface ChatSession {
  sessionId: string;
  userId: string;
  userEmail: string;
  messages: ChatMessage[];
  createdAt: Date;
  lastActivity: Date;
  isActive: boolean;
}

class ChatStorageService {
  private readonly CHAT_SESSIONS_KEY = 'uggov_chat_sessions';
  private readonly ACTIVE_SESSION_KEY = 'uggov_active_session';
  private readonly MAX_SESSIONS_PER_USER = 10;
  private readonly MAX_MESSAGES_PER_SESSION = 100;

  /**
   * Gera um session_id único para o usuário
   */
  generateSessionId(userId: string): string {
    const timestamp = Date.now();
    const random = Math.random().toString(36).substring(2, 15);
    return `${userId}_${timestamp}_${random}`;
  }

  /**
   * Obtém ou cria uma sessão ativa para o usuário
   */
  getOrCreateActiveSession(userId: string, userEmail: string): string {
    try {
      // Verificar se já existe uma sessão ativa
      const activeSessionId = sessionStorage.getItem(this.ACTIVE_SESSION_KEY);
      
      if (activeSessionId) {
        const sessions = this.getAllSessions();
        const activeSession = sessions.find(s => s.sessionId === activeSessionId && s.userId === userId);
        
        if (activeSession && activeSession.isActive) {
          // Atualizar última atividade
          activeSession.lastActivity = new Date();
          this.updateSession(activeSession);
          return activeSessionId;
        }
      }

      // Criar nova sessão
      const newSessionId = this.generateSessionId(userId);
      const newSession: ChatSession = {
        sessionId: newSessionId,
        userId,
        userEmail,
        messages: [],
        createdAt: new Date(),
        lastActivity: new Date(),
        isActive: true
      };

      // Salvar nova sessão
      this.saveSession(newSession);
      
      // Definir como sessão ativa
      sessionStorage.setItem(this.ACTIVE_SESSION_KEY, newSessionId);
      
      console.log('✅ Nova sessão criada:', newSessionId);
      return newSessionId;
    } catch (error) {
      console.error('❌ Erro ao criar sessão:', error);
      return this.generateSessionId(userId);
    }
  }

  /**
   * Salva uma sessão
   */
  private saveSession(session: ChatSession): void {
    try {
      const sessions = this.getAllSessions();
      
      // Remover sessão existente se já existe
      const existingIndex = sessions.findIndex(s => s.sessionId === session.sessionId);
      if (existingIndex !== -1) {
        sessions[existingIndex] = session;
      } else {
        sessions.push(session);
      }

      // Limitar número de sessões por usuário
      const userSessions = sessions.filter(s => s.userId === session.userId);
      if (userSessions.length > this.MAX_SESSIONS_PER_USER) {
        // Remover sessões mais antigas
        const sessionsToRemove = userSessions
          .sort((a, b) => new Date(a.lastActivity).getTime() - new Date(b.lastActivity).getTime())
          .slice(0, userSessions.length - this.MAX_SESSIONS_PER_USER);
        
        sessionsToRemove.forEach(s => {
          const index = sessions.findIndex(existing => existing.sessionId === s.sessionId);
          if (index !== -1) {
            sessions.splice(index, 1);
          }
        });
      }

      localStorage.setItem(this.CHAT_SESSIONS_KEY, JSON.stringify(sessions));
      console.log('✅ Sessão salva:', session.sessionId);
    } catch (error) {
      console.error('❌ Erro ao salvar sessão:', error);
    }
  }

  /**
   * Atualiza uma sessão existente
   */
  private updateSession(session: ChatSession): void {
    this.saveSession(session);
  }

  /**
   * Obtém todas as sessões
   */
  private getAllSessions(): ChatSession[] {
    try {
      const sessionsData = localStorage.getItem(this.CHAT_SESSIONS_KEY);
      if (!sessionsData) {
        return [];
      }

      const sessions: ChatSession[] = JSON.parse(sessionsData);
      
      // Converter strings de data de volta para objetos Date
      return sessions.map(session => ({
        ...session,
        createdAt: new Date(session.createdAt),
        lastActivity: new Date(session.lastActivity),
        messages: session.messages.map(msg => ({
          ...msg,
          timestamp: new Date(msg.timestamp)
        }))
      }));
    } catch (error) {
      console.error('❌ Erro ao recuperar sessões:', error);
      return [];
    }
  }

  /**
   * Obtém a sessão ativa
   */
  getActiveSession(): ChatSession | null {
    try {
      const activeSessionId = sessionStorage.getItem(this.ACTIVE_SESSION_KEY);
      if (!activeSessionId) {
        return null;
      }

      const sessions = this.getAllSessions();
      return sessions.find(s => s.sessionId === activeSessionId) || null;
    } catch (error) {
      console.error('❌ Erro ao obter sessão ativa:', error);
      return null;
    }
  }

  /**
   * Obtém todas as sessões de um usuário
   */
  getUserSessions(userId: string): ChatSession[] {
    const sessions = this.getAllSessions();
    return sessions
      .filter(s => s.userId === userId)
      .sort((a, b) => new Date(b.lastActivity).getTime() - new Date(a.lastActivity).getTime());
  }

  /**
   * Adiciona uma mensagem à sessão ativa
   */
  addMessage(message: ChatMessage): void {
    try {
      const activeSession = this.getActiveSession();
      if (!activeSession) {
        console.warn('⚠️ Nenhuma sessão ativa encontrada');
        return;
      }

      // Adicionar mensagem
      activeSession.messages.push(message);
      activeSession.lastActivity = new Date();

      // Limitar número de mensagens por sessão
      if (activeSession.messages.length > this.MAX_MESSAGES_PER_SESSION) {
        activeSession.messages = activeSession.messages.slice(-this.MAX_MESSAGES_PER_SESSION);
      }

      this.updateSession(activeSession);
      console.log('✅ Mensagem adicionada à sessão:', activeSession.sessionId);
    } catch (error) {
      console.error('❌ Erro ao adicionar mensagem:', error);
    }
  }

  /**
   * Obtém todas as mensagens da sessão ativa
   */
  getActiveSessionMessages(): ChatMessage[] {
    const activeSession = this.getActiveSession();
    return activeSession?.messages || [];
  }

  /**
   * Carrega mensagens da sessão ativa
   */
  loadActiveSessionMessages(): ChatMessage[] {
    const messages = this.getActiveSessionMessages();
    console.log('📚 Carregadas', messages.length, 'mensagens da sessão ativa');
    return messages;
  }

  /**
   * Limpa a sessão ativa
   */
  clearActiveSession(): void {
    try {
      const activeSession = this.getActiveSession();
      if (activeSession) {
        activeSession.messages = [];
        activeSession.lastActivity = new Date();
        this.updateSession(activeSession);
        console.log('✅ Sessão ativa limpa');
      }
    } catch (error) {
      console.error('❌ Erro ao limpar sessão ativa:', error);
    }
  }

  /**
   * Desativa a sessão atual
   */
  deactivateActiveSession(): void {
    try {
      const activeSession = this.getActiveSession();
      if (activeSession) {
        activeSession.isActive = false;
        this.updateSession(activeSession);
      }
      sessionStorage.removeItem(this.ACTIVE_SESSION_KEY);
      console.log('✅ Sessão ativa desativada');
    } catch (error) {
      console.error('❌ Erro ao desativar sessão ativa:', error);
    }
  }

  /**
   * Remove uma sessão específica
   */
  removeSession(sessionId: string): void {
    try {
      const sessions = this.getAllSessions();
      const filteredSessions = sessions.filter(s => s.sessionId !== sessionId);
      localStorage.setItem(this.CHAT_SESSIONS_KEY, JSON.stringify(filteredSessions));
      
      // Se era a sessão ativa, remover do sessionStorage
      const activeSessionId = sessionStorage.getItem(this.ACTIVE_SESSION_KEY);
      if (activeSessionId === sessionId) {
        sessionStorage.removeItem(this.ACTIVE_SESSION_KEY);
      }
      
      console.log('✅ Sessão removida:', sessionId);
    } catch (error) {
      console.error('❌ Erro ao remover sessão:', error);
    }
  }

  /**
   * Remove todas as sessões de um usuário
   */
  removeAllUserSessions(userId: string): void {
    try {
      const sessions = this.getAllSessions();
      const filteredSessions = sessions.filter(s => s.userId !== userId);
      localStorage.setItem(this.CHAT_SESSIONS_KEY, JSON.stringify(filteredSessions));
      
      // Se havia uma sessão ativa do usuário, remover
      const activeSessionId = sessionStorage.getItem(this.ACTIVE_SESSION_KEY);
      if (activeSessionId && activeSessionId.startsWith(userId + '_')) {
        sessionStorage.removeItem(this.ACTIVE_SESSION_KEY);
      }
      
      console.log('✅ Todas as sessões do usuário removidas:', userId);
    } catch (error) {
      console.error('❌ Erro ao remover sessões do usuário:', error);
    }
  }

  /**
   * Obtém estatísticas das sessões
   */
  getSessionStats(userId: string): {
    totalSessions: number;
    activeSessions: number;
    totalMessages: number;
    lastActivity: Date | null;
  } {
    const userSessions = this.getUserSessions(userId);
    const totalMessages = userSessions.reduce((sum, session) => sum + session.messages.length, 0);
    const lastActivity = userSessions.length > 0 ? userSessions[0].lastActivity : null;

    return {
      totalSessions: userSessions.length,
      activeSessions: userSessions.filter(s => s.isActive).length,
      totalMessages,
      lastActivity
    };
  }

  /**
   * Exporta dados da sessão ativa
   */
  exportActiveSession(): string {
    const activeSession = this.getActiveSession();
    if (!activeSession) {
      return '';
    }

    return JSON.stringify(activeSession, null, 2);
  }

  /**
   * Importa dados de uma sessão
   */
  importSession(sessionData: string): boolean {
    try {
      const session: ChatSession = JSON.parse(sessionData);
      
      // Validar dados da sessão
      if (!session.sessionId || !session.userId || !session.messages) {
        throw new Error('Dados da sessão inválidos');
      }

      // Converter strings de data
      session.createdAt = new Date(session.createdAt);
      session.lastActivity = new Date(session.lastActivity);
      session.messages = session.messages.map(msg => ({
        ...msg,
        timestamp: new Date(msg.timestamp)
      }));

      this.saveSession(session);
      console.log('✅ Sessão importada:', session.sessionId);
      return true;
    } catch (error) {
      console.error('❌ Erro ao importar sessão:', error);
      return false;
    }
  }
}

// Instância singleton
const chatStorage = new ChatStorageService();

export default chatStorage;
export type { ChatMessage, ChatSession }; 