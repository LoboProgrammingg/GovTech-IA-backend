#!/usr/bin/env node

/**
 * Script para configurar Keycloak automaticamente
 * Executa após o Keycloak estar rodando
 */

const axios = require('axios');

const KEYCLOAK_URL = process.env.KEYCLOAK_URL || 'http://localhost:8080';
const ADMIN_USERNAME = process.env.KEYCLOAK_ADMIN || 'admin';
const ADMIN_PASSWORD = process.env.KEYCLOAK_ADMIN_PASSWORD || 'admin';
const REALM_NAME = process.env.KEYCLOAK_REALM || 'ia-markdown';

async function getAccessToken() {
  try {
    const response = await axios.post(`${KEYCLOAK_URL}/realms/master/protocol/openid-connect/token`, {
      username: ADMIN_USERNAME,
      password: ADMIN_PASSWORD,
      grant_type: 'password',
      client_id: 'admin-cli'
    }, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    });

    return response.data.access_token;
  } catch (error) {
    console.error('Erro ao obter token de admin:', error.response?.data || error.message);
    throw error;
  }
}

async function createRealm(accessToken) {
  try {
    const realmConfig = {
      realm: REALM_NAME,
      enabled: true,
      displayName: 'IA-MARKDOWN',
      displayNameHtml: '<div class="kc-logo-text"><span>IA-MARKDOWN</span></div>',
      loginWithEmailAllowed: true,
      duplicateEmailsAllowed: false,
      resetPasswordAllowed: true,
      rememberMe: true,
      loginTheme: 'keycloak',
      accountTheme: 'keycloak',
      adminTheme: 'keycloak',
      emailTheme: 'keycloak',
      internationalizationEnabled: true,
      defaultLocale: 'pt-BR',
      supportedLocales: ['pt-BR', 'en'],
      roles: {
        realm: [
          {
            name: 'user',
            description: 'Usuário padrão'
          },
          {
            name: 'admin',
            description: 'Administrador do sistema'
          }
        ]
      }
    };

    await axios.post(`${KEYCLOAK_URL}/admin/realms`, realmConfig, {
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json'
      }
    });

    console.log(`✅ Realm '${REALM_NAME}' criado com sucesso`);
  } catch (error) {
    if (error.response?.status === 409) {
      console.log(`ℹ️  Realm '${REALM_NAME}' já existe`);
    } else {
      console.error('Erro ao criar realm:', error.response?.data || error.message);
      throw error;
    }
  }
}

async function createClient(accessToken) {
  try {
    const clientConfig = {
      clientId: 'ia-markdown-frontend',
      name: 'IA-MARKDOWN Frontend',
      description: 'Cliente frontend para IA-MARKDOWN',
      enabled: true,
      publicClient: true,
      standardFlowEnabled: true,
      directAccessGrantsEnabled: true,
      serviceAccountsEnabled: false,
      redirectUris: [
        'http://localhost:3000/*',
        'http://frontend:80/*'
      ],
      webOrigins: [
        'http://localhost:3000',
        'http://frontend:80'
      ],
      protocol: 'openid-connect',
      attributes: {
        'saml.assertion.signature': 'false',
        'saml.force.post.binding': 'false',
        'saml.multivalued.roles': 'false',
        'saml.encrypt': 'false',
        'saml.server.signature': 'false',
        'saml.server.signature.keyinfo.ext': 'false',
        'exclude.session.state.from.auth.response': 'false',
        'saml_force_name_id_format': 'false',
        'saml.client.signature': 'false',
        'tls.client.certificate.bound.access.tokens': 'false',
        'saml.authnstatement': 'false',
        'display.on.consent.screen': 'false',
        'saml.onetimeuse.condition': 'false'
      }
    };

    await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/clients`, clientConfig, {
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json'
      }
    });

    console.log('✅ Cliente frontend criado com sucesso');
  } catch (error) {
    if (error.response?.status === 409) {
      console.log('ℹ️  Cliente frontend já existe');
    } else {
      console.error('Erro ao criar cliente:', error.response?.data || error.message);
      throw error;
    }
  }
}

async function createApiClient(accessToken) {
  try {
    const clientConfig = {
      clientId: 'api-client',
      name: 'IA-MARKDOWN API',
      description: 'Cliente da API para IA-MARKDOWN',
      enabled: true,
      publicClient: false,
      secret: 'your-secret-key-change-in-production',
      standardFlowEnabled: false,
      directAccessGrantsEnabled: false,
      serviceAccountsEnabled: true,
      protocol: 'openid-connect',
      attributes: {
        'saml.assertion.signature': 'false',
        'saml.force.post.binding': 'false',
        'saml.multivalued.roles': 'false',
        'saml.encrypt': 'false',
        'saml.server.signature': 'false',
        'saml.server.signature.keyinfo.ext': 'false',
        'exclude.session.state.from.auth.response': 'false',
        'saml_force_name_id_format': 'false',
        'saml.client.signature': 'false',
        'tls.client.certificate.bound.access.tokens': 'false',
        'saml.authnstatement': 'false',
        'display.on.consent.screen': 'false',
        'saml.onetimeuse.condition': 'false'
      }
    };

    await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/clients`, clientConfig, {
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json'
      }
    });

    console.log('✅ Cliente API criado com sucesso');
  } catch (error) {
    if (error.response?.status === 409) {
      console.log('ℹ️  Cliente API já existe');
    } else {
      console.error('Erro ao criar cliente API:', error.response?.data || error.message);
      throw error;
    }
  }
}

async function createUser(accessToken) {
  try {
    const userConfig = {
      username: 'admin',
      email: 'admin@ia-markdown.com',
      firstName: 'Admin',
      lastName: 'IA-MARKDOWN',
      enabled: true,
      emailVerified: true,
      credentials: [
        {
          type: 'password',
          value: 'admin123',
          temporary: false
        }
      ],
      realmRoles: ['admin']
    };

    await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/users`, userConfig, {
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json'
      }
    });

    console.log('✅ Usuário admin criado com sucesso');
  } catch (error) {
    if (error.response?.status === 409) {
      console.log('ℹ️  Usuário admin já existe');
    } else {
      console.error('Erro ao criar usuário:', error.response?.data || error.message);
      throw error;
    }
  }
}

async function main() {
  console.log('🔧 Configurando Keycloak...');
  
  try {
    // Aguardar Keycloak estar pronto
    console.log('⏳ Aguardando Keycloak estar pronto...');
    await new Promise(resolve => setTimeout(resolve, 10000));

    const accessToken = await getAccessToken();
    console.log('✅ Token de admin obtido');

    await createRealm(accessToken);
    await createClient(accessToken);
    await createApiClient(accessToken);
    await createUser(accessToken);

    console.log('🎉 Configuração do Keycloak concluída!');
    console.log('');
    console.log('📋 Informações de acesso:');
    console.log(`   URL: ${KEYCLOAK_URL}`);
    console.log(`   Realm: ${REALM_NAME}`);
    console.log('   Admin: admin / admin123');
    console.log('   Frontend Client: ia-markdown-frontend');
    console.log('   API Client: api-client');
    
  } catch (error) {
    console.error('❌ Erro na configuração:', error.message);
    process.exit(1);
  }
}

if (require.main === module) {
  main();
}

module.exports = { main }; 