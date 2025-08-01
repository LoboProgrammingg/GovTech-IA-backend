// Teste para verificar autenticação
console.log('🔍 Testando autenticação...');

// Verificar se o Keycloak está disponível
if (typeof window !== 'undefined' && window.keycloak) {
  console.log('✅ Keycloak disponível');
  console.log('🔑 Token:', window.keycloak.token ? 'Presente' : 'Ausente');
  console.log('🆔 Subject:', window.keycloak.subject);
  console.log('✅ Autenticado:', window.keycloak.authenticated);
} else {
  console.log('❌ Keycloak não disponível');
}

// Verificar localStorage
const localStorageData = localStorage.getItem('tokenData');
if (localStorageData) {
  console.log('✅ Dados no localStorage:', JSON.parse(localStorageData));
} else {
  console.log('❌ Nenhum dado no localStorage');
}

// Verificar sessionStorage
const sessionStorageData = sessionStorage.getItem('tokenData');
if (sessionStorageData) {
  console.log('✅ Dados no sessionStorage:', JSON.parse(sessionStorageData));
} else {
  console.log('❌ Nenhum dado no sessionStorage');
}

// Testar login direto
async function testLogin() {
  try {
    console.log('🔐 Testando login direto...');
    
    const response = await fetch('http://localhost:8080/realms/ia-markdown/protocol/openid-connect/token', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: new URLSearchParams({
        grant_type: 'password',
        client_id: 'ia-markdown-client',
        username: 'admin.mti',
        password: 'admin123',
      }),
    });

    console.log('📡 Status:', response.status);
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Login bem-sucedido!');
      console.log('🔑 Access Token:', data.access_token ? 'Presente' : 'Ausente');
      console.log('🔄 Refresh Token:', data.refresh_token ? 'Presente' : 'Ausente');
      
      // Decodificar token
      const payload = JSON.parse(atob(data.access_token.split('.')[1]));
      console.log('📋 Token Info:');
      console.log('   - Subject:', payload.sub);
      console.log('   - Email:', payload.email);
      console.log('   - Exp:', new Date(payload.exp * 1000));
      console.log('   - Roles:', payload.realm_access?.roles);
      
      return data.access_token;
    } else {
      const errorText = await response.text();
      console.error('❌ Erro no login:', errorText);
      return null;
    }
  } catch (error) {
    console.error('❌ Erro ao testar login:', error);
    return null;
  }
}

// Executar teste
testLogin(); 