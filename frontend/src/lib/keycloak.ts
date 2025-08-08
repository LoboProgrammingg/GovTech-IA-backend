import Keycloak from 'keycloak-js';
import tokenStorage from './tokenStorage';

const keycloakConfig = {
  url: import.meta.env.VITE_KEYCLOAK_URL || 'https://hml.login.mt.gov.br/auth',
  realm: import.meta.env.VITE_KEYCLOAK_REALM || 'mt-realm',
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'projeto-template-integracao',
};

console.log('🔧 Configuração MT Login:', {
  url: keycloakConfig.url,
  realm: keycloakConfig.realm,
  clientId: keycloakConfig.clientId,
});

const keycloak = new Keycloak(keycloakConfig);

export const initKeycloak = async (): Promise<boolean> => {
  try {
    console.log('🔧 Inicializando Keycloak para MT Login...');
    console.log('🔗 URL:', keycloakConfig.url);
    console.log('🏰 Realm:', keycloakConfig.realm);
    console.log('🆔 Client ID:', keycloakConfig.clientId);
    
    const storedToken = tokenStorage.getToken();
    if (storedToken) {
      console.log('🔍 Token encontrado no storage, restaurando sessão MT Login...');
      
      keycloak.token = storedToken.tokenData.access_token;
      keycloak.refreshToken = storedToken.tokenData.refresh_token;
      keycloak.idToken = storedToken.tokenData.id_token;
      keycloak.tokenParsed = JSON.parse(atob(storedToken.tokenData.access_token.split('.')[1]));
      
      console.log('✅ Sessão MT Login restaurada do storage');
      return true;
    }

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
      silentCheckSsoFallback: false,
    });

    if (authenticated && keycloak.token && keycloak.tokenParsed) {
      console.log('✅ Usuário autenticado via MT Login:', keycloak.tokenParsed);
      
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
      
      console.log('Auditoria: Usuário logado no sistema MTI via MT Login', {
        userId: keycloak.subject,
        email: keycloak.tokenParsed?.email,
        cpf: keycloak.tokenParsed?.cpf,
        roles: keycloak.tokenParsed?.realm_access?.roles,
        timestamp: new Date().toISOString()
      });
    }

    return authenticated;
  } catch (error) {
    console.error('❌ Erro ao inicializar Keycloak para MT Login:', error);
    return false;
  }
};

export const login = async (username?: string, password?: string): Promise<void> => {
  try {
    console.log('🔑 Iniciando login no MT Login...');
    console.log('👤 Username:', username ? '***' : 'undefined');
    console.log('🔒 Password:', password ? '***' : 'undefined');
    
    if (username && password) {
      console.log('🔐 Fazendo login programático no MT Login...');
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

      console.log('📡 Resposta do MT Login:', response.status, response.statusText);

      if (!response.ok) {
        const errorText = await response.text();
        console.error('❌ Erro na resposta do MT Login:', errorText);
        throw new Error('Credenciais inválidas no MT Login');
      }

      const tokenData = await response.json();
      console.log('🎫 Token recebido com sucesso do MT Login');
      
      keycloak.token = tokenData.access_token;
      keycloak.refreshToken = tokenData.refresh_token;
      keycloak.idToken = tokenData.id_token;
      
      keycloak.tokenParsed = JSON.parse(atob(tokenData.access_token.split('.')[1]));
      
      const storageTokenData = {
        access_token: tokenData.access_token,
        refresh_token: tokenData.refresh_token,
        id_token: tokenData.id_token,
        expires_in: tokenData.expires_in,
        token_type: tokenData.token_type,
        scope: tokenData.scope,
        timestamp: Date.now(),
      };

      const userInfo = getUserInfo();
      console.log('👤 UserInfo obtido do MT Login:', userInfo);
      
      if (userInfo) {
        tokenStorage.storeToken(storageTokenData, userInfo);
      } else {
        console.log('⚠️ UserInfo não encontrado, armazenando apenas token');
        const basicUserInfo = {
          id: keycloak.tokenParsed?.sub || 'unknown',
          email: keycloak.tokenParsed?.email || '',
          full_name: keycloak.tokenParsed?.name || '',
          cpf: keycloak.tokenParsed?.cpf || '',
          roles: keycloak.tokenParsed?.realm_access?.roles || [],
          is_active: true,
          organization: 'MTI',
          department: 'N/A',
          employee_id: 'N/A',
        };
        tokenStorage.storeToken(storageTokenData, basicUserInfo);
      }
      
      console.log('✅ Login programático realizado com sucesso no MT Login');
    } else {
      console.log('🔄 Fazendo login com redirecionamento para MT Login...');
      await keycloak.login({
        redirectUri: window.location.origin + '/',
      });
    }
  } catch (error) {
    console.error('❌ Erro no login do MT Login:', error);
    throw error;
  }
};

export const logout = async (): Promise<void> => {
  try {
    console.log('🚪 Iniciando logout do MT Login...');
    
    // Verificar se o keycloak está inicializado
    if (!keycloak) {
      console.error('❌ Keycloak não está inicializado');
      tokenStorage.clearAll();
      return;
    }

    console.log('Auditoria: Usuário fazendo logout do sistema MTI via MT Login', {
      userId: keycloak.subject,
      email: keycloak.tokenParsed?.email,
      cpf: keycloak.tokenParsed?.cpf,
      timestamp: new Date().toISOString()
    });
    
    // Limpar tokens do storage primeiro
    tokenStorage.clearAll();
    
    // Verificar se o keycloak tem o método logout
    if (typeof keycloak.logout === 'function') {
      console.log('🔐 Chamando logout do Keycloak...');
      await keycloak.logout({
        redirectUri: window.location.origin,
      });
      console.log('✅ Logout do Keycloak concluído');
    } else {
      console.warn('⚠️ Método logout não disponível no Keycloak, apenas limpando storage');
    }
  } catch (error) {
    console.error('❌ Erro no logout do MT Login:', error);
    
    // Mesmo com erro, limpar o storage
    try {
      tokenStorage.clearAll();
      console.log('✅ Storage limpo mesmo com erro no logout');
    } catch (storageError) {
      console.error('❌ Erro ao limpar storage:', storageError);
    }
    
    throw error;
  }
};

export const refreshToken = async (): Promise<boolean> => {
  try {
    console.log('🔄 Iniciando refresh do token do MT Login...');
    console.log('🔑 Token atual:', keycloak.token ? 'Presente' : 'Ausente');
    console.log('🔄 Refresh token:', keycloak.refreshToken ? 'Presente' : 'Ausente');
    
    const refreshed = await keycloak.updateToken(300);
    console.log('✅ Refresh result:', refreshed);
    
    if (refreshed && keycloak.token && keycloak.tokenParsed) {
      console.log('✅ Token renovado com sucesso no MT Login');
      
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
      console.log('⚠️ Token não foi renovado no MT Login');
    }
    
    return refreshed;
  } catch (error) {
    console.error('❌ Erro ao renovar token do MT Login:', error);
    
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
  console.log('🔍 getToken() chamado para MT Login');
  console.log('🔑 keycloak.token:', keycloak.token ? 'Presente' : 'Ausente');
  console.log('🔑 keycloak.tokenParsed:', keycloak.tokenParsed ? 'Presente' : 'Ausente');
  
  if (keycloak.token) {
    console.log('✅ Token encontrado no Keycloak MT Login');
    return keycloak.token;
  }
  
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
  if (keycloak.refreshToken) {
    return keycloak.refreshToken;
  }
  
  return tokenStorage.getRefreshToken() || undefined;
};

export const isAuthenticated = (): boolean => {
  if (keycloak.token) {
    return true;
  }
  
  return tokenStorage.hasValidToken();
};

export const getUserInfo = () => {
  console.log('🔍 getUserInfo chamado para MT Login');
  console.log('🎫 Token parsed:', keycloak.tokenParsed);
  console.log('🆔 Subject:', keycloak.subject);
  console.log('🎫 Token completo:', keycloak.token);
  
  if (keycloak.tokenParsed) {
    console.log('🔍 Token parsed details do MT Login:');
    console.log('  - sub:', keycloak.tokenParsed.sub);
    console.log('  - email:', keycloak.tokenParsed.email);
    console.log('  - name:', keycloak.tokenParsed.name);
    console.log('  - cpf:', keycloak.tokenParsed.cpf);
    console.log('  - given_name:', keycloak.tokenParsed.given_name);
    console.log('  - family_name:', keycloak.tokenParsed.family_name);
    console.log('  - realm_access:', keycloak.tokenParsed.realm_access);
    
    const userInfo = {
      id: keycloak.subject || keycloak.tokenParsed.sub,
      email: keycloak.tokenParsed.email,
      full_name: keycloak.tokenParsed.name || `${keycloak.tokenParsed.given_name || ''} ${keycloak.tokenParsed.family_name || ''}`.trim(),
      cpf: keycloak.tokenParsed.cpf || '',
      roles: keycloak.tokenParsed.realm_access?.roles || [],
      is_active: true,
      organization: 'MTI',
      department: keycloak.tokenParsed.department || 'N/A',
      employee_id: keycloak.tokenParsed.employee_id || 'N/A',
    };
    console.log('✅ UserInfo criado do MT Login:', userInfo);
    return userInfo;
  }
  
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
  console.log('🔄 Configurando refresh automático de token do MT Login...');
  
  if ((window as any).tokenRefreshInterval) {
    clearInterval((window as any).tokenRefreshInterval);
  }
  
  (window as any).tokenRefreshInterval = setInterval(async () => {
    try {
      console.log('🔄 Executando refresh automático do MT Login...');
      
      if (!isAuthenticated()) {
        console.log('❌ Usuário não autenticado, parando refresh automático');
        clearInterval((window as any).tokenRefreshInterval);
        return;
      }
      
      const success = await refreshToken();
      if (!success) {
        console.log('❌ Refresh falhou, tentando restaurar sessão...');
        
        const storedToken = tokenStorage.getAccessToken();
        if (storedToken) {
          keycloak.token = storedToken;
          console.log('✅ Sessão restaurada do storage');
        } else {
          console.log('❌ Não foi possível restaurar a sessão');
          clearAllTokens();
        }
      }
    } catch (error) {
      console.error('❌ Erro no refresh automático do MT Login:', error);
    }
  }, 300000); // 5 minutos
  
  console.log('✅ Refresh automático configurado para MT Login');
};

export const forgotPassword = async (): Promise<void> => {
  try {
    await keycloak.login({
      redirectUri: window.location.origin,
      action: 'RESET_PASSWORD'
    });
  } catch (error) {
    console.error('❌ Erro ao solicitar reset de senha no MT Login:', error);
    throw error;
  }
};

export const getTokenStorageInfo = () => {
  return tokenStorage.getTokenInfo();
};

export const clearAllTokens = () => {
  tokenStorage.clearAll();
};

export default keycloak; 