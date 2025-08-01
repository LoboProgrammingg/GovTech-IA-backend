/**
 * Teste do sistema de armazenamento de tokens JWT
 * Execute este script no console do navegador para testar
 */

// Simular dados de token
const mockTokenData = {
  access_token: 'eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiZXhwIjoxNzM1Njg5NjAwfQ.example',
  refresh_token: 'refresh_token_example',
  id_token: 'id_token_example',
  expires_in: 3600,
  token_type: 'Bearer',
  scope: 'openid email profile',
  timestamp: Date.now(),
};

const mockUserInfo = {
  id: '123',
  email: 'usuario@uggov.mt.gov.br',
  full_name: 'Usuário Teste',
  roles: ['user'],
  is_active: true,
  organization: 'MTI',
  department: 'TI',
  employee_id: 'EMP001',
};

// Função para testar localStorage
function testLocalStorage() {
  console.log('🧪 TESTANDO LOCALSTORAGE');
  console.log('=' * 40);
  
  try {
    // Limpar dados anteriores
    localStorage.removeItem('uggov_token_data');
    localStorage.removeItem('uggov_access_token');
    localStorage.removeItem('uggov_refresh_token');
    localStorage.removeItem('uggov_id_token');
    localStorage.removeItem('uggov_user_info');
    
    // Armazenar token
    const storedToken = {
      tokenData: mockTokenData,
      userInfo: mockUserInfo
    };
    
    localStorage.setItem('uggov_token_data', JSON.stringify(storedToken));
    localStorage.setItem('uggov_access_token', mockTokenData.access_token);
    localStorage.setItem('uggov_refresh_token', mockTokenData.refresh_token);
    localStorage.setItem('uggov_id_token', mockTokenData.id_token);
    localStorage.setItem('uggov_user_info', JSON.stringify(mockUserInfo));
    
    console.log('✅ Token armazenado no localStorage');
    
    // Verificar se foi armazenado
    const retrieved = localStorage.getItem('uggov_token_data');
    if (retrieved) {
      const parsed = JSON.parse(retrieved);
      console.log('✅ Token recuperado do localStorage:', parsed);
      console.log('📅 Expira em:', new Date(parsed.tokenData.timestamp + parsed.tokenData.expires_in * 1000));
    } else {
      console.log('❌ Falha ao recuperar token do localStorage');
    }
    
  } catch (error) {
    console.error('❌ Erro no localStorage:', error);
  }
}

// Função para testar sessionStorage
function testSessionStorage() {
  console.log('\n🧪 TESTANDO SESSIONSTORAGE');
  console.log('=' * 40);
  
  try {
    // Limpar dados anteriores
    sessionStorage.removeItem('uggov_session_token');
    sessionStorage.removeItem('uggov_access_token');
    sessionStorage.removeItem('uggov_refresh_token');
    sessionStorage.removeItem('uggov_id_token');
    sessionStorage.removeItem('uggov_user_info');
    
    // Armazenar token
    const storedToken = {
      tokenData: mockTokenData,
      userInfo: mockUserInfo
    };
    
    sessionStorage.setItem('uggov_session_token', JSON.stringify(storedToken));
    sessionStorage.setItem('uggov_access_token', mockTokenData.access_token);
    sessionStorage.setItem('uggov_refresh_token', mockTokenData.refresh_token);
    sessionStorage.setItem('uggov_id_token', mockTokenData.id_token);
    sessionStorage.setItem('uggov_user_info', JSON.stringify(mockUserInfo));
    
    console.log('✅ Token armazenado no sessionStorage');
    
    // Verificar se foi armazenado
    const retrieved = sessionStorage.getItem('uggov_session_token');
    if (retrieved) {
      const parsed = JSON.parse(retrieved);
      console.log('✅ Token recuperado do sessionStorage:', parsed);
      console.log('📅 Expira em:', new Date(parsed.tokenData.timestamp + parsed.tokenData.expires_in * 1000));
    } else {
      console.log('❌ Falha ao recuperar token do sessionStorage');
    }
    
  } catch (error) {
    console.error('❌ Erro no sessionStorage:', error);
  }
}

// Função para verificar expiração
function testTokenExpiration() {
  console.log('\n🧪 TESTANDO EXPIRAÇÃO DE TOKEN');
  console.log('=' * 40);
  
  try {
    // Token que expira em 1 segundo
    const expiringToken = {
      ...mockTokenData,
      expires_in: 1, // 1 segundo
      timestamp: Date.now(),
    };
    
    const storedToken = {
      tokenData: expiringToken,
      userInfo: mockUserInfo
    };
    
    localStorage.setItem('uggov_token_data', JSON.stringify(storedToken));
    
    console.log('⏰ Token armazenado com expiração em 1 segundo');
    
    // Aguardar 2 segundos
    setTimeout(() => {
      const retrieved = localStorage.getItem('uggov_token_data');
      if (retrieved) {
        const parsed = JSON.parse(retrieved);
        const now = Date.now();
        const expiresAt = parsed.tokenData.timestamp + parsed.tokenData.expires_in * 1000;
        
        if (now >= expiresAt) {
          console.log('✅ Token expirado corretamente');
          localStorage.removeItem('uggov_token_data');
        } else {
          console.log('❌ Token não expirou quando deveria');
        }
      }
    }, 2000);
    
  } catch (error) {
    console.error('❌ Erro no teste de expiração:', error);
  }
}

// Função para listar todos os tokens armazenados
function listAllTokens() {
  console.log('\n📋 LISTANDO TODOS OS TOKENS ARMAZENADOS');
  console.log('=' * 40);
  
  console.log('🔍 LocalStorage:');
  for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i);
    if (key && key.startsWith('uggov_')) {
      console.log(`  ${key}: ${localStorage.getItem(key)?.substring(0, 50)}...`);
    }
  }
  
  console.log('\n🔍 SessionStorage:');
  for (let i = 0; i < sessionStorage.length; i++) {
    const key = sessionStorage.key(i);
    if (key && key.startsWith('uggov_')) {
      console.log(`  ${key}: ${sessionStorage.getItem(key)?.substring(0, 50)}...`);
    }
  }
}

// Função para limpar todos os tokens
function clearAllTokens() {
  console.log('\n🧹 LIMPANDO TODOS OS TOKENS');
  console.log('=' * 40);
  
  const keysToRemove = [
    'uggov_token_data',
    'uggov_session_token',
    'uggov_access_token',
    'uggov_refresh_token',
    'uggov_id_token',
    'uggov_user_info',
  ];
  
  keysToRemove.forEach(key => {
    localStorage.removeItem(key);
    sessionStorage.removeItem(key);
  });
  
  console.log('✅ Todos os tokens foram removidos');
}

// Função principal para executar todos os testes
function runAllTests() {
  console.log('🚀 INICIANDO TESTES DO SISTEMA DE TOKENS');
  console.log('=' * 50);
  
  testLocalStorage();
  testSessionStorage();
  testTokenExpiration();
  
  setTimeout(() => {
    listAllTokens();
  }, 3000);
}

// Executar testes
runAllTests();

// Exportar funções para uso no console
window.tokenTests = {
  testLocalStorage,
  testSessionStorage,
  testTokenExpiration,
  listAllTokens,
  clearAllTokens,
  runAllTests,
};

console.log('\n💡 Use window.tokenTests para executar testes específicos');
console.log('   Exemplo: window.tokenTests.listAllTokens()'); 