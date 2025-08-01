interface TokenData {
  access_token: string;
  refresh_token: string;
  id_token: string;
  expires_in: number;
  token_type: string;
  scope: string;
  timestamp: number;
}

interface StoredToken {
  tokenData: TokenData;
  userInfo: {
    id: string;
    email: string;
    full_name: string;
    roles: string[];
    is_active: boolean;
    organization: string;
    department: string;
    employee_id: string;
  };
}

class TokenStorageService {
  private readonly ACCESS_TOKEN_KEY = 'uggov_access_token';
  private readonly REFRESH_TOKEN_KEY = 'uggov_refresh_token';
  private readonly ID_TOKEN_KEY = 'uggov_id_token';
  private readonly USER_INFO_KEY = 'uggov_user_info';
  private readonly TOKEN_DATA_KEY = 'uggov_token_data';
  private readonly SESSION_TOKEN_KEY = 'uggov_session_token';

  storeTokenInLocalStorage(tokenData: TokenData, userInfo: any): void {
    try {
      const storedToken: StoredToken = {
        tokenData,
        userInfo
      };

      localStorage.setItem(this.TOKEN_DATA_KEY, JSON.stringify(storedToken));
      localStorage.setItem(this.ACCESS_TOKEN_KEY, tokenData.access_token);
      localStorage.setItem(this.REFRESH_TOKEN_KEY, tokenData.refresh_token);
      localStorage.setItem(this.ID_TOKEN_KEY, tokenData.id_token);
      localStorage.setItem(this.USER_INFO_KEY, JSON.stringify(userInfo));

      console.log('✅ Token armazenado no localStorage');
      console.log('📅 Expira em:', new Date(tokenData.timestamp + tokenData.expires_in * 1000));
    } catch (error) {
      console.error('❌ Erro ao armazenar token no localStorage:', error);
    }
  }

  storeTokenInSessionStorage(tokenData: TokenData, userInfo: any): void {
    try {
      const storedToken: StoredToken = {
        tokenData,
        userInfo
      };

      sessionStorage.setItem(this.SESSION_TOKEN_KEY, JSON.stringify(storedToken));
      sessionStorage.setItem(this.ACCESS_TOKEN_KEY, tokenData.access_token);
      sessionStorage.setItem(this.REFRESH_TOKEN_KEY, tokenData.refresh_token);
      sessionStorage.setItem(this.ID_TOKEN_KEY, tokenData.id_token);
      sessionStorage.setItem(this.USER_INFO_KEY, JSON.stringify(userInfo));

      console.log('✅ Token armazenado no sessionStorage');
      console.log('📅 Expira em:', new Date(tokenData.timestamp + tokenData.expires_in * 1000));
    } catch (error) {
      console.error('❌ Erro ao armazenar token no sessionStorage:', error);
    }
  }

  /**
   * Armazena o token em ambos os storages
   */
  storeToken(tokenData: TokenData, userInfo: any): void {
    console.log('🔐 storeToken chamado');
    console.log('📦 tokenData:', tokenData);
    console.log('👤 userInfo:', userInfo);
    
    this.storeTokenInLocalStorage(tokenData, userInfo);
    this.storeTokenInSessionStorage(tokenData, userInfo);
  }

  getTokenFromLocalStorage(): StoredToken | null {
    try {
      const tokenData = localStorage.getItem(this.TOKEN_DATA_KEY);
      if (!tokenData) {
        return null;
      }

      const storedToken: StoredToken = JSON.parse(tokenData);
      
      const now = Date.now();
      const expiresAt = storedToken.tokenData.timestamp + storedToken.tokenData.expires_in * 1000;
      
      if (now >= expiresAt) {
        console.log('⚠️ Token do localStorage expirado');
        this.clearLocalStorage();
        return null;
      }

      console.log('✅ Token recuperado do localStorage');
      return storedToken;
    } catch (error) {
      console.error('❌ Erro ao recuperar token do localStorage:', error);
      return null;
    }
  }

  /**
   * Recupera o token do sessionStorage
   */
  getTokenFromSessionStorage(): StoredToken | null {
    try {
      const tokenData = sessionStorage.getItem(this.SESSION_TOKEN_KEY);
      if (!tokenData) {
        return null;
      }

      const storedToken: StoredToken = JSON.parse(tokenData);
      
      // Verificar se o token não expirou
      const now = Date.now();
      const expiresAt = storedToken.tokenData.timestamp + storedToken.tokenData.expires_in * 1000;
      
      if (now >= expiresAt) {
        console.log('⚠️ Token do sessionStorage expirado');
        this.clearSessionStorage();
        return null;
      }

      console.log('✅ Token recuperado do sessionStorage');
      return storedToken;
    } catch (error) {
      console.error('❌ Erro ao recuperar token do sessionStorage:', error);
      return null;
    }
  }

  /**
   * Recupera o token (prioriza sessionStorage, depois localStorage)
   */
  getToken(): StoredToken | null {
    // Primeiro tenta sessionStorage
    const sessionToken = this.getTokenFromSessionStorage();
    if (sessionToken) {
      return sessionToken;
    }

    // Se não encontrar no sessionStorage, tenta localStorage
    const localToken = this.getTokenFromLocalStorage();
    if (localToken) {
      // Se encontrou no localStorage, copia para sessionStorage
      this.storeTokenInSessionStorage(localToken.tokenData, localToken.userInfo);
      return localToken;
    }

    return null;
  }

  /**
   * Recupera apenas o access token
   */
  getAccessToken(): string | null {
    const token = this.getToken();
    return token?.tokenData.access_token || null;
  }

  /**
   * Recupera apenas o refresh token
   */
  getRefreshToken(): string | null {
    const token = this.getToken();
    return token?.tokenData.refresh_token || null;
  }

  /**
   * Recupera informações do usuário
   */
  getUserInfo(): any | null {
    const token = this.getToken();
    return token?.userInfo || null;
  }

  /**
   * Verifica se existe um token válido
   */
  hasValidToken(): boolean {
    const token = this.getToken();
    return !!token;
  }

  /**
   * Atualiza o token (útil para refresh)
   */
  updateToken(newTokenData: TokenData): void {
    const currentToken = this.getToken();
    if (currentToken) {
      this.storeToken(newTokenData, currentToken.userInfo);
    }
  }

  /**
   * Limpa localStorage
   */
  clearLocalStorage(): void {
    try {
      localStorage.removeItem(this.TOKEN_DATA_KEY);
      localStorage.removeItem(this.ACCESS_TOKEN_KEY);
      localStorage.removeItem(this.REFRESH_TOKEN_KEY);
      localStorage.removeItem(this.ID_TOKEN_KEY);
      localStorage.removeItem(this.USER_INFO_KEY);
      console.log('✅ localStorage limpo');
    } catch (error) {
      console.error('❌ Erro ao limpar localStorage:', error);
    }
  }

  /**
   * Limpa sessionStorage
   */
  clearSessionStorage(): void {
    try {
      sessionStorage.removeItem(this.SESSION_TOKEN_KEY);
      sessionStorage.removeItem(this.ACCESS_TOKEN_KEY);
      sessionStorage.removeItem(this.REFRESH_TOKEN_KEY);
      sessionStorage.removeItem(this.ID_TOKEN_KEY);
      sessionStorage.removeItem(this.USER_INFO_KEY);
      console.log('✅ sessionStorage limpo');
    } catch (error) {
      console.error('❌ Erro ao limpar sessionStorage:', error);
    }
  }

  /**
   * Limpa todos os storages
   */
  clearAll(): void {
    this.clearLocalStorage();
    this.clearSessionStorage();
    console.log('✅ Todos os storages limpos');
  }

  /**
   * Obtém informações sobre os tokens armazenados
   */
  getTokenInfo(): {
    hasLocalToken: boolean;
    hasSessionToken: boolean;
    localTokenExpiry?: Date;
    sessionTokenExpiry?: Date;
  } {
    const localToken = this.getTokenFromLocalStorage();
    const sessionToken = this.getTokenFromSessionStorage();

    return {
      hasLocalToken: !!localToken,
      hasSessionToken: !!sessionToken,
      localTokenExpiry: localToken 
        ? new Date(localToken.tokenData.timestamp + localToken.tokenData.expires_in * 1000)
        : undefined,
      sessionTokenExpiry: sessionToken
        ? new Date(sessionToken.tokenData.timestamp + sessionToken.tokenData.expires_in * 1000)
        : undefined,
    };
  }
}

// Instância singleton
const tokenStorage = new TokenStorageService();

export default tokenStorage; 