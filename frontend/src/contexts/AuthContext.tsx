import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User } from '@/types/api';
import { initKeycloak, login as keycloakLogin, logout as keycloakLogout, getUserInfo, isAuthenticated as keycloakIsAuthenticated, setupTokenRefresh, getTokenStorageInfo, clearAllTokens } from '@/lib/keycloak';
import keycloak from '@/lib/keycloak';
import tokenStorage from '@/lib/tokenStorage';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (username?: string, password?: string) => Promise<void>;
  logout: () => Promise<void>;
  updateUser: (userData: Partial<User>) => void;
  tokenInfo: ReturnType<typeof getTokenStorageInfo>;
  // Funcionalidades de tema
  isDarkMode: boolean;
  toggleTheme: () => void;
  setDarkMode: (dark: boolean) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [tokenInfo, setTokenInfo] = useState(getTokenStorageInfo());

  // Estado do tema
  const [isDarkMode, setIsDarkMode] = useState(() => {
    // Verificar localStorage primeiro
    const saved = localStorage.getItem('theme');
    if (saved) {
      return saved === 'dark';
    }
    
    // Verificar preferência do sistema
    if (typeof window !== 'undefined') {
      return window.matchMedia('(prefers-color-scheme: dark)').matches;
    }
    
    // Padrão para dark mode
    return true;
  });

  // Verificar autenticação real do Keycloak
  const isAuthenticated = !!user && keycloakIsAuthenticated();

  const login = async (username?: string, password?: string): Promise<void> => {
    try {
      console.log('🔐 Iniciando processo de login...');
      
      // Verificar se o Keycloak já está inicializado
      const isAlreadyInitialized = keycloakIsAuthenticated() || keycloak.token;
      
      if (!isAlreadyInitialized) {
        console.log('🔧 Inicializando Keycloak...');
        await initKeycloak();
      } else {
        console.log('✅ Keycloak já inicializado');
      }
      
      if (username && password) {
        console.log('🔑 Fazendo login programático...');
        // Login direto com credenciais
        await keycloakLogin(username, password);
        // Configurar refresh automático de token
        setupTokenRefresh();
        // Buscar informações do usuário após login
        console.log('👤 Buscando informações do usuário...');
        await fetchUser();
        console.log('✅ Login concluído com sucesso!');
      } else {
        // Login padrão (redirecionamento)
        await keycloakLogin();
      }
      
      // Atualizar informações do token
      setTokenInfo(getTokenStorageInfo());
    } catch (error) {
      console.error('❌ Erro no login:', error);
      throw error;
    }
  };

  const logout = async (): Promise<void> => {
    try {
      console.log('🚪 Iniciando logout...');
      
      // Limpar estado primeiro
      setUser(null);
      setTokenInfo({ hasLocalToken: false, hasSessionToken: false });
      
      // Chamar logout do Keycloak
      await keycloakLogout();
      
      console.log('✅ Logout concluído');
    } catch (error) {
      console.error('❌ Erro no logout:', error);
      
      // Mesmo com erro, limpar o estado
      setUser(null);
      setTokenInfo({ hasLocalToken: false, hasSessionToken: false });
      
      throw error;
    }
  };

  const updateUser = (userData: Partial<User>) => {
    if (user) {
      setUser({ ...user, ...userData });
    }
  };

  const fetchUser = async () => {
    try {
      console.log('🔍 Verificando autenticação...');
      const authenticated = keycloakIsAuthenticated();
      console.log('🔐 Usuário autenticado:', authenticated);
      
      if (authenticated) {
        console.log('📋 Obtendo informações do usuário...');
        const userInfo = getUserInfo();
        console.log('👤 Informações do usuário:', userInfo);
        console.log('🆔 ID do usuário:', userInfo?.id);
        console.log('📧 Email do usuário:', userInfo?.email);
        console.log('👤 Nome do usuário:', userInfo?.full_name);
        console.log('🎭 Roles do usuário:', userInfo?.roles);
        
        if (userInfo && userInfo.id) {
          const user = {
            id: parseInt(userInfo.id) || 1,
            email: userInfo.email || '',
            full_name: userInfo.full_name || '',
            is_active: userInfo.is_active,
            role: userInfo.roles.includes('admin') ? 'admin' : 'user'
          };
          console.log('✅ Usuário configurado:', user);
          setUser(user);
        } else {
          console.log('⚠️ Informações do usuário incompletas');
          console.log('❌ ID ausente ou inválido:', userInfo?.id);
          setUser(null);
        }
      } else {
        console.log('❌ Usuário não autenticado');
        setUser(null);
      }
    } catch (error) {
      console.error('❌ Erro ao buscar perfil do usuário:', error);
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    const initializeAuth = async () => {
      try {
        // Verificar se há token armazenado
        const storedToken = tokenStorage.getToken();
        if (storedToken) {
          console.log('🔍 Token encontrado no storage, restaurando sessão...');
          await fetchUser();
        } else {
          console.log('🔍 Nenhum token encontrado no storage');
          setIsLoading(false);
        }
      } catch (error) {
        console.error('Erro ao inicializar autenticação:', error);
        setIsLoading(false);
      }
    };

    initializeAuth();
  }, []);

  // Atualizar informações do token periodicamente (menos frequente)
  useEffect(() => {
    const interval = setInterval(() => {
      setTokenInfo(getTokenStorageInfo());
      
      // Verificar se ainda está autenticado
      if (!keycloakIsAuthenticated() && user) {
        console.log('⚠️ Usuário desconectado detectado no AuthContext');
        setUser(null);
      }
    }, 300000); // Atualizar a cada 5 minutos (muito menos frequente)

    return () => clearInterval(interval);
  }, [user]);

  // Aplicar tema ao documento
  useEffect(() => {
    const root = document.documentElement;
    
    if (isDarkMode) {
      root.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      root.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [isDarkMode]);

  // Escutar mudanças na preferência do sistema
  useEffect(() => {
    if (typeof window === 'undefined') return;

    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    const handleChange = (e: MediaQueryListEvent) => {
      // Só aplicar se não houver preferência salva no localStorage
      if (!localStorage.getItem('theme')) {
        setIsDarkMode(e.matches);
      }
    };

    mediaQuery.addEventListener('change', handleChange);
    return () => mediaQuery.removeEventListener('change', handleChange);
  }, []);

  // Funções de controle do tema
  const toggleTheme = () => {
    setIsDarkMode(prev => !prev);
  };

  const setDarkMode = (dark: boolean) => {
    setIsDarkMode(dark);
  };

  const value: AuthContextType = {
    user,
    isLoading,
    isAuthenticated,
    login,
    logout,
    updateUser,
    tokenInfo,
    // Funcionalidades de tema
    isDarkMode,
    toggleTheme,
    setDarkMode,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}; 