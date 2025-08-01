async function testAPIConnection() {
  console.log('🧪 TESTANDO CONEXÃO COM A API');
  console.log('=' * 40);
  
  try {
    console.log('📡 Teste 1: Verificando acessibilidade da API...');
    const healthResponse = await fetch('/api/health');
    console.log('✅ Health check:', healthResponse.status, healthResponse.statusText);
    
    if (healthResponse.ok) {
      const healthData = await healthResponse.json();
      console.log('📊 Health data:', healthData);
    }
    
    console.log('\n📡 Teste 2: Testando endpoint de chat...');
    const chatResponse = await fetch('/api/chat/multi', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        pergunta: 'Teste de conexão',
        session_id: 'test-session',
        use_web_search: false,
        use_reflection: false,
      }),
    });
    
    console.log('📊 Chat response status:', chatResponse.status, chatResponse.statusText);
    
    if (chatResponse.ok) {
      const chatData = await chatResponse.json();
      console.log('✅ Chat data:', chatData);
    } else {
      const errorText = await chatResponse.text();
      console.log('❌ Chat error:', errorText);
    }
    
    console.log('\n📡 Teste 3: Verificando headers...');
    console.log('Content-Type:', chatResponse.headers.get('content-type'));
    console.log('CORS headers:', chatResponse.headers.get('access-control-allow-origin'));
    
  } catch (error) {
    console.error('❌ Erro no teste de API:', error);
  }
}

async function testWithWebSearch() {
  console.log('\n🧪 TESTANDO COM WEB SEARCH');
  console.log('=' * 40);
  
  try {
    const response = await fetch('/api/chat/multi', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        pergunta: 'Quais são as melhores práticas de gestão de projetos?',
        session_id: 'test-session',
        use_web_search: true,
        use_reflection: false,
      }),
    });
    
    console.log('📊 Response status:', response.status, response.statusText);
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Response data:', data);
      console.log('📝 Resposta:', data.resposta?.substring(0, 200) + '...');
    } else {
      const errorText = await response.text();
      console.log('❌ Error:', errorText);
    }
    
  } catch (error) {
    console.error('❌ Erro no teste com web search:', error);
  }
}

async function testWithReflection() {
  console.log('\n🧪 TESTANDO COM REFLECTION');
  console.log('=' * 40);
  
  try {
    const response = await fetch('/api/chat/multi', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        pergunta: 'Explique detalhadamente como funciona a gestão de riscos',
        session_id: 'test-session',
        use_web_search: false,
        use_reflection: true,
      }),
    });
    
    console.log('📊 Response status:', response.status, response.statusText);
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Response data:', data);
      console.log('📝 Resposta:', data.resposta?.substring(0, 200) + '...');
    } else {
      const errorText = await response.text();
      console.log('❌ Error:', errorText);
    }
    
  } catch (error) {
    console.error('❌ Erro no teste com reflection:', error);
  }
}

async function testWithBothTools() {
  console.log('\n🧪 TESTANDO COM AMBAS AS TOOLS');
  console.log('=' * 40);
  
  try {
    const response = await fetch('/api/chat/multi', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        pergunta: 'Compare as metodologias ágeis com as tradicionais',
        session_id: 'test-session',
        use_web_search: true,
        use_reflection: true,
      }),
    });
    
    console.log('📊 Response status:', response.status, response.statusText);
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Response data:', data);
      console.log('📝 Resposta:', data.resposta?.substring(0, 200) + '...');
    } else {
      const errorText = await response.text();
      console.log('❌ Error:', errorText);
    }
    
  } catch (error) {
    console.error('❌ Erro no teste com ambas as tools:', error);
  }
}

async function runAllTests() {
  console.log('🚀 INICIANDO TESTES COMPLETOS DA API');
  console.log('=' * 50);
  
  await testAPIConnection();
  await testWithWebSearch();
  await testWithReflection();
  await testWithBothTools();
  
  console.log('\n🎯 TESTES CONCLUÍDOS');
}

runAllTests();

window.apiTests = {
  testAPIConnection,
  testWithWebSearch,
  testWithReflection,
  testWithBothTools,
  runAllTests,
};

console.log('\n💡 Use window.apiTests para executar testes específicos');
console.log('   Exemplo: window.apiTests.testAPIConnection()'); 