// Teste simples de login
console.log('🔍 Testando login simples...');

async function testSimpleLogin() {
  try {
    console.log('🔐 Testando login no Keycloak...');
    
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
      console.log('📋 Token Type:', data.token_type);
      console.log('⏰ Expires In:', data.expires_in);
      
      // Decodificar token
      const payload = JSON.parse(atob(data.access_token.split('.')[1]));
      console.log('📋 Token Info:');
      console.log('   - Subject:', payload.sub);
      console.log('   - Email:', payload.email);
      console.log('   - Exp:', new Date(payload.exp * 1000));
      console.log('   - Roles:', payload.realm_access?.roles);
      console.log('   - Client ID:', payload.azp);
      console.log('   - Issuer:', payload.iss);
      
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
testSimpleLogin(); 