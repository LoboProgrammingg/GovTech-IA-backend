import Keycloak from 'keycloak-js';
import tokenStorage from './tokenStorage';

const keycloakConfig = {
  url: import.meta.env.VITE_KEYCLOAK_URL || 'http://localhost:8080',
  realm: import.meta.env.VITE_KEYCLOAK_REALM || 'ia-markdown',
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'ia-markdown-client',
};

const keycloak = new Keycloak(keycloakConfig);

export const initKeycloak = async (): Promise<boolean> => {
  try {
    // Verificar se já existe um token válido armazenado
    const storedToken = tokenStorage.getToken();
    if (storedToken) {
      console.log('🔍 Token encontrado no storage, restaurando sessão...');
      
      // Restaurar tokens no Keycloak
      keycloak.token = storedToken.tokenData.access_token;
      keycloak.refreshToken = storedToken.tokenData.refresh_token;
      keycloak.idToken = storedToken.tokenData.id_token;
      keycloak.tokenParsed = JSON.parse(atob(storedToken.tokenData.access_token.split('.')[1]));
      
      console.log('✅ Sessão restaurada do storage');
      return true;
    }

    // Limpar qualquer estado anterior do Keycloak
    if (typeof window !== 'undefined') {
      tokenStorage.clearAll();
    }

    const authenticated = await keycloak.init({
      onLoad: 'check-sso',
      silentCheckSsoRedirectUri: window.location.origin + '/silent-check-sso.html',
      pkceMethod: 'S256',
      checkLoginIframe: false,
      redirectUri: window.location.origin + '/',
      enableLogging: true,
      scope: 'openid email profile',
      flow: 'standard',
      responseMode: 'fragment',
      // Desabilitar redirecionamento automático
      silentCheckSsoFallback: false,
    });

    if (authenticated && keycloak.token && keycloak.tokenParsed) {
      console.log('Usuário autenticado:', keycloak.tokenParsed);
      
      // Armazenar token no storage
      const tokenData = {
        access_token: keycloak.token,
        refresh_token: keycloak.refreshToken || '',
        id_token: keycloak.idToken || '',
        expires_in: (keycloak.tokenParsed.exp || 0) - Math.floor(Date.now() / 1000),
        token_type: 'Bearer',
        scope: 'openid email profile',
        timestamp: Date.now(),
      };

      const userInfo = getUserInfo();
      if (userInfo) {
        tokenStorage.storeToken(tokenData, userInfo);
      }
      
      setupTokenRefresh();
      
      console.log('Auditoria: Usuário logado no sistema MTI', {
        userId: keycloak.subject,
        email: keycloak.tokenParsed?.email,
        roles: keycloak.tokenParsed?.realm_access?.roles,
        timestamp: new Date().toISOString()
      });
    }

    return authenticated;
  } catch (error) {
    console.error('Erro ao inicializar Keycloak:', error);
    return false;
  }
};

export const login = async (username?: string, password?: string): Promise<void> => {
  try {
    console.log('🔑 Iniciando login no Keycloak...');
    console.log('👤 Username:', username ? '***' : 'undefined');
    console.log('🔒 Password:', password ? '***' : 'undefined');
    
    if (username && password) {
      console.log('🔐 Fazendo login programático...');
      // Login programático com credenciais
      const response = await fetch(`${keycloakConfig.url}/realms/${keycloakConfig.realm}/protocol/openid-connect/token`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
          grant_type: 'password',
          client_id: keycloakConfig.clientId,
          username: username,
          password: password,
        }),
      });

      console.log('📡 Resposta do Keycloak:', response.status, response.statusText);

      if (!response.ok) {
        const errorText = await response.text();
        console.error('❌ Erro na resposta do Keycloak:', errorText);
        throw new Error('Credenciais inválidas');
      }

      const tokenData = await response.json();
      console.log('🎫 Token recebido com sucesso');
      
      // Atualizar o token no Keycloak
      keycloak.token = tokenData.access_token;
      keycloak.refreshToken = tokenData.refresh_token;
      keycloak.idToken = tokenData.id_token;
      
      // Forçar atualização do token parsed
      keycloak.tokenParsed = JSON.parse(atob(tokenData.access_token.split('.')[1]));
      
      // Armazenar token no storage
      const storageTokenData = {
        access_token: tokenData.access_token,
        refresh_token: tokenData.refresh_token,
        id_token: tokenData.id_token,
        expires_in: tokenData.expires_in,
        token_type: tokenData.token_type,
        scope: tokenData.scope,
        timestamp: Date.now(),
      };

      // Agora que o token parsed está configurado, podemos obter as informações do usuário
      const userInfo = getUserInfo();
      console.log('👤 UserInfo obtido:', userInfo);
      
      if (userInfo) {
        tokenStorage.storeToken(storageTokenData, userInfo);
      } else {
        console.log('⚠️ UserInfo não encontrado, armazenando apenas token');
        // Criar userInfo básico se não conseguir obter
        const basicUserInfo = {
          id: keycloak.tokenParsed?.sub || 'unknown',
          email: keycloak.tokenParsed?.email || '',
          full_name: keycloak.tokenParsed?.name || '',
          roles: keycloak.tokenParsed?.realm_access?.roles || [],
          is_active: true,
          organization: 'MTI',
          department: 'N/A',
          employee_id: 'N/A',
        };
        tokenStorage.storeToken(storageTokenData, basicUserInfo);
      }
      
      console.log('✅ Login programático realizado com sucesso');
    } else {
      console.log('🔄 Fazendo login com redirecionamento...');
      // Login padrão com redirecionamento (não usado na nova interface)
      await keycloak.login({
        redirectUri: window.location.origin + '/',
      });
    }
  } catch (error) {
    console.error('❌ Erro no login do Keycloak:', error);
    throw error;
  }
};

export const logout = async (): Promise<void> => {
  try {
    console.log('Auditoria: Usuário fazendo logout do sistema MTI', {
      userId: keycloak.subject,
      email: keycloak.tokenParsed?.email,
      timestamp: new Date().toISOString()
    });
    
    // Limpar tokens do storage
    tokenStorage.clearAll();
    
    await keycloak.logout({
      redirectUri: window.location.origin,
    });
  } catch (error) {
    console.error('Erro no logout:', error);
    throw error;
  }
};

export const refreshToken = async (): Promise<boolean> => {
  try {
    console.log('🔄 Iniciando refresh do token...');
    console.log('🔑 Token atual:', keycloak.token ? 'Presente' : 'Ausente');
    console.log('🔄 Refresh token:', keycloak.refreshToken ? 'Presente' : 'Ausente');
    
    // Aumentar o tempo mínimo para refresh (5 minutos em vez de 70 segundos)
    const refreshed = await keycloak.updateToken(300);
    console.log('✅ Refresh result:', refreshed);
    
    if (refreshed && keycloak.token && keycloak.tokenParsed) {
      console.log('✅ Token renovado com sucesso');
      
      // Atualizar token no storage
      const tokenData = {
        access_token: keycloak.token,
        refresh_token: keycloak.refreshToken || '',
        id_token: keycloak.idToken || '',
        expires_in: (keycloak.tokenParsed.exp || 0) - Math.floor(Date.now() / 1000),
        token_type: 'Bearer',
        scope: 'openid email profile',
        timestamp: Date.now(),
      };

      const userInfo = getUserInfo();
      if (userInfo) {
        tokenStorage.updateToken(tokenData);
        console.log('💾 Token atualizado no storage');
      }
    } else {
      console.log('⚠️ Token não foi renovado');
    }
    
    return refreshed;
  } catch (error) {
    console.error('❌ Erro ao renovar token:', error);
    
    // Se o refresh falhou, tentar restaurar do storage
    const storedToken = tokenStorage.getAccessToken();
    if (storedToken) {
      console.log('🔄 Tentando restaurar token do storage...');
      keycloak.token = storedToken;
      return true;
    }
    
    return false;
  }
};

export const getToken = (): string | undefined => {
  console.log('🔍 getToken() chamado');
  console.log('🔑 keycloak.token:', keycloak.token ? 'Presente' : 'Ausente');
  console.log('🔑 keycloak.tokenParsed:', keycloak.tokenParsed ? 'Presente' : 'Ausente');
  
  // Primeiro tenta obter do Keycloak
  if (keycloak.token) {
    console.log('✅ Token encontrado no Keycloak');
    return keycloak.token;
  }
  
  // Se não encontrar no Keycloak, tenta do storage
  const storageToken = tokenStorage.getAccessToken();
  console.log('🔑 Storage token:', storageToken ? 'Presente' : 'Ausente');
  
  if (storageToken) {
    console.log('✅ Token encontrado no storage');
    return storageToken;
  }
  
  console.log('❌ Nenhum token encontrado');
  return undefined;
};

export const getRefreshToken = (): string | undefined => {
  // Primeiro tenta obter do Keycloak
  if (keycloak.refreshToken) {
    return keycloak.refreshToken;
  }
  
  // Se não encontrar no Keycloak, tenta do storage
  return tokenStorage.getRefreshToken() || undefined;
};

export const isAuthenticated = (): boolean => {
  // Verificar se há token no Keycloak
  if (keycloak.token) {
    return true;
  }
  
  // Verificar se há token válido no storage
  return tokenStorage.hasValidToken();
};

export const getUserInfo = () => {
  console.log('🔍 getUserInfo chamado');
  console.log('🎫 Token parsed:', keycloak.tokenParsed);
  console.log('🆔 Subject:', keycloak.subject);
  console.log('🎫 Token completo:', keycloak.token);
  
  if (keycloak.tokenParsed) {
    console.log('🔍 Token parsed details:');
    console.log('  - sub:', keycloak.tokenParsed.sub);
    console.log('  - email:', keycloak.tokenParsed.email);
    console.log('  - name:', keycloak.tokenParsed.name);
    console.log('  - given_name:', keycloak.tokenParsed.given_name);
    console.log('  - family_name:', keycloak.tokenParsed.family_name);
    console.log('  - realm_access:', keycloak.tokenParsed.realm_access);
    
    const userInfo = {
      id: keycloak.subject || keycloak.tokenParsed.sub,
      email: keycloak.tokenParsed.email,
      full_name: keycloak.tokenParsed.full_name || `${keycloak.tokenParsed.given_name || ''} ${keycloak.tokenParsed.family_name || ''}`.trim(),
      roles: keycloak.tokenParsed.realm_access?.roles || [],
      is_active: true,
      organization: 'MTI',
      department: keycloak.tokenParsed.department || 'N/A',
      employee_id: keycloak.tokenParsed.employee_id || 'N/A',
    };
    console.log('✅ UserInfo criado:', userInfo);
    return userInfo;
  }
  
  // Se não encontrar no Keycloak, tenta do storage
  const storedUserInfo = tokenStorage.getUserInfo();
  if (storedUserInfo) {
    console.log('✅ UserInfo recuperado do storage:', storedUserInfo);
    return storedUserInfo;
  }
  
  console.log('❌ Token parsed não encontrado');
  return null;
};

export const hasRole = (role: string): boolean => {
  return keycloak.hasRealmRole(role);
};

export const hasResourceRole = (role: string, resource: string): boolean => {
  return keycloak.hasResourceRole(role, resource);
};

export const isAdmin = (): boolean => {
  return hasRole('admin');
};

export const isManager = (): boolean => {
  return hasRole('gerente') || hasRole('admin');
};

export const isAnalyst = (): boolean => {
  return hasRole('analista') || hasRole('gerente') || hasRole('admin');
};

export const setupTokenRefresh = (): void => {
  console.log('🔄 Configurando refresh automático de token...');
  
  // Verificar se já existe um intervalo ativo
  if ((window as any).tokenRefreshInterval) {
    clearInterval((window as any).tokenRefreshInterval);
  }
  
  (window as any).tokenRefreshInterval = setInterval(async () => {
    try {
      console.log('🔄 Executando refresh automático...');
      
      // Verificar se ainda está autenticado
      if (!isAuthenticated()) {
        console.log('❌ Usuário não autenticado, parando refresh automático');
        clearInterval((window as any).tokenRefreshInterval);
        return;
      }
      
      const success = await refreshToken();
      if (!success) {
        console.log('❌ Refresh falhou, tentando restaurar sessão...');
        
        // Tentar restaurar do storage
        const storedToken = tokenStorage.getAccessToken();
        if (storedToken) {
          keycloak.token = storedToken;
          console.log('✅ Sessão restaurada do storage');
        } else {
          console.log('❌ Não foi possível restaurar a sessão');
          // Limpar tokens inválidos
          clearAllTokens();
        }
      }
    } catch (error) {
      console.error('❌ Erro no refresh automático:', error);
    }
  }, 300000); // Refresh a cada 5 minutos (muito menos frequente)
  
  console.log('✅ Refresh automático configurado');
};

export const forgotPassword = async (): Promise<void> => {
  try {
    await keycloak.login({
      redirectUri: window.location.origin,
      action: 'RESET_PASSWORD'
    });
  } catch (error) {
    console.error('Erro ao solicitar reset de senha:', error);
    throw error;
  }
};

// Função para obter informações sobre os tokens armazenados
export const getTokenStorageInfo = () => {
  return tokenStorage.getTokenInfo();
};

// Função para limpar todos os tokens
export const clearAllTokens = () => {
  tokenStorage.clearAll();
};

export default keycloak; 