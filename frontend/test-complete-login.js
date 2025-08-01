// Teste completo de login
console.log('🔍 Testando login completo...');

// 1. Testar login direto no Keycloak
async function testDirectLogin() {
  try {
    console.log('🔐 Testando login direto no Keycloak...');
    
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
      console.log('✅ Login direto bem-sucedido!');
      
      // Armazenar no localStorage
      const tokenData = {
        access_token: data.access_token,
        refresh_token: data.refresh_token,
        id_token: data.id_token,
        expires_in: data.expires_in,
        token_type: data.token_type,
        scope: data.scope,
        timestamp: Date.now(),
      };
      
      localStorage.setItem('tokenData', JSON.stringify(tokenData));
      console.log('💾 Token armazenado no localStorage');
      
      return data.access_token;
    } else {
      const errorText = await response.text();
      console.error('❌ Erro no login direto:', errorText);
      return null;
    }
  } catch (error) {
    console.error('❌ Erro ao testar login direto:', error);
    return null;
  }
}

// 2. Testar API com token
async function testAPIWithToken(token) {
  if (!token) {
    console.log('❌ Sem token para testar API');
    return;
  }
  
  try {
    console.log('🔗 Testando API com token...');
    
    const response = await fetch('http://localhost:8000/health', {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
    });

    console.log('📡 Status da API:', response.status);
    
    if (response.ok) {
      const data = await response.text();
      console.log('✅ API funcionando com token!');
      console.log('📋 Resposta:', data);
    } else {
      const errorText = await response.text();
      console.error('❌ Erro na API:', errorText);
    }
  } catch (error) {
    console.error('❌ Erro ao testar API:', error);
  }
}

// 3. Testar chat endpoint
async function testChatEndpoint(token) {
  if (!token) {
    console.log('❌ Sem token para testar chat');
    return;
  }
  
  try {
    console.log('💬 Testando endpoint de chat...');
    
    const response = await fetch('http://localhost:8000/chat/multi', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        pergunta: 'Olá, como você está?',
        session_id: 'test-session',
        use_web_search: false,
        use_reflection: false,
      }),
    });

    console.log('📡 Status do chat:', response.status);
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Chat funcionando!');
      console.log('📋 Resposta:', data.resposta);
    } else {
      const errorText = await response.text();
      console.error('❌ Erro no chat:', errorText);
    }
  } catch (error) {
    console.error('❌ Erro ao testar chat:', error);
  }
}

// Executar testes
async function runTests() {
  console.log('🚀 Iniciando testes...');
  
  const token = await testDirectLogin();
  if (token) {
    await testAPIWithToken(token);
    await testChatEndpoint(token);
  }
  
  console.log('🏁 Testes concluídos!');
}

runTests(); 