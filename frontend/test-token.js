// Teste para verificar se o token está sendo obtido
console.log('🔍 Testando obtenção do token...');

// Simular a função getToken do keycloak.ts
function getToken() {
  // Verificar localStorage
  const localStorageToken = localStorage.getItem('tokenData');
  if (localStorageToken) {
    const tokenData = JSON.parse(localStorageToken);
    console.log('✅ Token encontrado no localStorage:', tokenData.access_token ? 'Presente' : 'Ausente');
    return tokenData.access_token;
  }

  // Verificar sessionStorage
  const sessionStorageToken = sessionStorage.getItem('tokenData');
  if (sessionStorageToken) {
    const tokenData = JSON.parse(sessionStorageToken);
    console.log('✅ Token encontrado no sessionStorage:', tokenData.access_token ? 'Presente' : 'Ausente');
    return tokenData.access_token;
  }

  console.log('❌ Nenhum token encontrado');
  return null;
}

// Testar
const token = getToken();
console.log('🔑 Token final:', token ? 'Presente' : 'Ausente');

if (token) {
  console.log('📋 Informações do token:');
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    console.log('   - Subject:', payload.sub);
    console.log('   - Email:', payload.email);
    console.log('   - Exp:', new Date(payload.exp * 1000));
    console.log('   - Roles:', payload.realm_access?.roles);
  } catch (error) {
    console.log('❌ Erro ao decodificar token:', error);
  }
} 