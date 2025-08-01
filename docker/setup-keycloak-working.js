const axios = require('axios');

const KEYCLOAK_URL = 'http://localhost:8080';
const ADMIN_USERNAME = 'admin';
const ADMIN_PASSWORD = 'admin';
const REALM_NAME = 'ia-markdown';
const CLIENT_ID = 'ia-markdown-client';

async function waitForKeycloak() {
    console.log('⏳ Aguardando Keycloak estar pronto...');
    let attempts = 0;
    while (attempts < 30) {
        try {
            await axios.get(`${KEYCLOAK_URL}/health`);
            console.log('✅ Keycloak está pronto!');
            return true;
        } catch (error) {
            attempts++;
            console.log(`⏳ Tentativa ${attempts}/30...`);
            await new Promise(resolve => setTimeout(resolve, 2000));
        }
    }
    throw new Error('Keycloak não ficou pronto em 60 segundos');
}

async function setupKeycloakWorking() {
    try {
        console.log('🔐 Configurando Keycloak COMPLETO...');

        // Aguardar Keycloak estar pronto
        await waitForKeycloak();

        // 1. Login como admin
        console.log('📝 Fazendo login como admin...');
        const loginResponse = await axios.post(`${KEYCLOAK_URL}/realms/master/protocol/openid-connect/token`, 
            `username=${ADMIN_USERNAME}&password=${ADMIN_PASSWORD}&grant_type=password&client_id=admin-cli`,
            {
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
            }
        );

        const accessToken = loginResponse.data.access_token;
        console.log('✅ Login realizado com sucesso');

        // 2. Criar realm
        console.log('🏗️ Criando realm...');
        try {
            await axios.post(`${KEYCLOAK_URL}/admin/realms`, {
                realm: REALM_NAME,
                enabled: true,
                displayName: 'IA Markdown',
                registrationAllowed: false,
                resetPasswordAllowed: true,
                rememberMe: true,
                loginWithEmailAllowed: true,
                duplicateEmailsAllowed: false,
                eventsEnabled: true,
                eventsListeners: ['jboss-logging']
            }, {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            });
            console.log('✅ Realm criado');
        } catch (error) {
            if (error.response?.status === 409) {
                console.log('⚠️ Realm já existe, continuando...');
            } else {
                throw error;
            }
        }

        // 3. Criar client
        console.log('🔧 Criando client...');
        let clientId;
        try {
            const clientResponse = await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/clients`, {
                clientId: CLIENT_ID,
                name: 'IA Markdown Client',
                enabled: true,
                publicClient: true,
                standardFlowEnabled: true,
                directAccessGrantsEnabled: true,
                serviceAccountsEnabled: true,
                redirectUris: ['http://localhost:3000/*', 'http://localhost:3000'],
                webOrigins: ['http://localhost:3000', '+'],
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
            }, {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            });
            clientId = clientResponse.data.id;
            console.log('✅ Client criado');
        } catch (error) {
            if (error.response?.status === 409) {
                console.log('⚠️ Client já existe, buscando ID...');
                const clientsResponse = await axios.get(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/clients?clientId=${CLIENT_ID}`, {
                    headers: { 'Authorization': `Bearer ${accessToken}` }
                });
                clientId = clientsResponse.data[0].id;
            } else {
                throw error;
            }
        }

        // 4. Criar roles do realm
        console.log('👑 Criando roles do realm...');
        const realmRoles = [
            { name: 'admin', description: 'Administrador do sistema' },
            { name: 'user', description: 'Usuário padrão' },
            { name: 'analyst', description: 'Analista de dados' },
            { name: 'manager', description: 'Gerente' },
            { name: 'viewer', description: 'Visualizador' }
        ];

        for (const role of realmRoles) {
            try {
                await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/roles`, role, {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`,
                        'Content-Type': 'application/json'
                    }
                });
                console.log(`✅ Role ${role.name} criada`);
            } catch (error) {
                if (error.response?.status === 409) {
                    console.log(`⚠️ Role ${role.name} já existe`);
                } else {
                    console.log(`❌ Erro ao criar role ${role.name}:`, error.response?.data);
                }
            }
        }

        // 5. Criar grupos
        console.log('👥 Criando grupos...');
        const groups = [
            { name: 'Administradores' },
            { name: 'Usuários' },
            { name: 'Analistas' },
            { name: 'Gerentes' }
        ];

        for (const group of groups) {
            try {
                await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/groups`, group, {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`,
                        'Content-Type': 'application/json'
                    }
                });
                console.log(`✅ Grupo ${group.name} criado`);
            } catch (error) {
                if (error.response?.status === 409) {
                    console.log(`⚠️ Grupo ${group.name} já existe`);
                } else {
                    console.log(`❌ Erro ao criar grupo ${group.name}:`, error.response?.data);
                }
            }
        }

        // 6. Criar usuário admin
        console.log('👤 Criando usuário admin...');
        let userId;
        try {
            const userResponse = await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/users`, {
                username: 'admin.mti',
                email: 'admin.mti@mti.gov.br',
                firstName: 'Administrador',
                lastName: 'MTI',
                enabled: true,
                emailVerified: true,
                credentials: [{
                    type: 'password',
                    value: 'admin123',
                    temporary: false
                }]
            }, {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            });
            userId = userResponse.data.id;
            console.log('✅ Usuário admin criado');
        } catch (error) {
            if (error.response?.status === 409) {
                console.log('⚠️ Usuário admin já existe, buscando ID...');
                const usersResponse = await axios.get(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/users?username=admin.mti`, {
                    headers: { 'Authorization': `Bearer ${accessToken}` }
                });
                userId = usersResponse.data[0].id;
            } else {
                console.log('❌ Erro ao criar usuário:', error.response?.data);
                throw error;
            }
        }

        // 7. Adicionar role admin ao usuário
        console.log('🎭 Adicionando role admin ao usuário...');
        try {
            const adminRole = await axios.get(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/roles/admin`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });

            await axios.post(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/users/${userId}/role-mappings/realm`, [adminRole.data], {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            });
            console.log('✅ Role admin adicionada ao usuário');
        } catch (error) {
            console.log('⚠️ Erro ao adicionar role:', error.response?.data);
        }

        // 8. Adicionar usuário ao grupo Administradores
        console.log('👥 Adicionando usuário ao grupo Administradores...');
        try {
            const groupsResponse = await axios.get(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/groups?search=Administradores`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            
            if (groupsResponse.data.length > 0) {
                const adminGroupId = groupsResponse.data[0].id;
                await axios.put(`${KEYCLOAK_URL}/admin/realms/${REALM_NAME}/users/${userId}/groups/${adminGroupId}`, {}, {
                    headers: { 'Authorization': `Bearer ${accessToken}` }
                });
                console.log('✅ Usuário adicionado ao grupo Administradores');
            }
        } catch (error) {
            console.log('⚠️ Erro ao adicionar ao grupo:', error.response?.data);
        }

        console.log('🎉 Keycloak configurado COMPLETAMENTE!');
        console.log('📋 Credenciais:');
        console.log('   Username: admin.mti');
        console.log('   Password: admin123');
        console.log('   Realm: ia-markdown');
        console.log('   Client: ia-markdown-client');
        console.log('   URL: http://localhost:8080');
        console.log('   Admin Console: http://localhost:8080/admin');

    } catch (error) {
        console.error('❌ Erro ao configurar Keycloak:', error.response?.data || error.message);
        console.error('Stack:', error.stack);
    }
}

setupKeycloakWorking(); 