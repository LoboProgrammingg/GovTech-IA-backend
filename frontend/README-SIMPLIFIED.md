# 🎨 IA-MARKDOWN Frontend - Versão Simplificada

Frontend React focado apenas em **Chat** e **Login** para o sistema IA-MARKDOWN.

## 🚀 Funcionalidades

### ✅ Implementado
- **Login com Keycloak** - Autenticação real
- **Chat Interface** - Conversação com IA
- **Busca na Web** - Toggle opcional
- **Logout** - Sair do sistema
- **Design Responsivo** - Mobile/Desktop

### 🎯 Foco
- Interface limpa e direta
- Apenas chat e autenticação
- Sem complexidades desnecessárias
- Fácil de testar e usar

## 📦 Instalação

```bash
# Instalar dependências
npm install

# Executar em desenvolvimento
npm run dev

# Ou usar os scripts
./scripts/test-frontend.sh    # Linux/Mac
scripts/test-frontend.bat     # Windows
```

## 🔧 Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` na pasta `frontend/`:

```env
VITE_API_URL=http://localhost:8000
VITE_KEYCLOAK_URL=http://localhost:8080
VITE_KEYCLOAK_REALM=ia-markdown
VITE_KEYCLOAK_CLIENT_ID=ia-markdown-frontend
```

### Backend Necessário

O front-end precisa do backend rodando:

```bash
# Backend (Docker)
cd docker
docker-compose -f docker-compose.dev.yml up -d

# Ou backend local
cd src
uvicorn src.api.main:app --reload --port 8000
```

## 🎨 Interface

### Login Page
- Design limpo e moderno
- Botão único para login com Keycloak
- Redirecionamento automático

### Chat Interface
- Header com informações do usuário
- Toggle para busca na web
- Botão de logout
- Histórico de mensagens
- Indicadores de carregamento

## 🔐 Autenticação

### Keycloak
- **URL**: http://localhost:8080
- **Realm**: ia-markdown
- **Client**: ia-markdown-frontend
- **Usuário**: admin / admin123

### Fluxo
1. Usuário clica em "Entrar com Keycloak"
2. Redirecionamento para Keycloak
3. Login com credenciais
4. Retorno para aplicação
5. Acesso ao chat

## 📱 Como Usar

### 1. Iniciar Backend
```bash
cd docker
docker-compose -f docker-compose.dev.yml up -d
```

### 2. Iniciar Frontend
```bash
cd frontend
npm run dev
```

### 3. Acessar Sistema
- **URL**: http://localhost:3000
- **Login**: admin / admin123
- **Chat**: Faça perguntas sobre documentos

### 4. Testar Chat
- Digite perguntas no campo de texto
- Ative/desative busca na web
- Veja respostas da IA
- Use o botão "Sair" para logout

## 🛠️ Tecnologias

- **React 18** - Interface
- **TypeScript** - Tipagem
- **Tailwind CSS** - Estilização
- **Vite** - Build tool
- **Keycloak JS** - Autenticação
- **Axios** - HTTP client
- **React Router** - Navegação
- **React Hot Toast** - Notificações

## 📁 Estrutura

```
frontend/
├── src/
│   ├── components/
│   │   ├── ui/           # Componentes base
│   │   └── Chat/         # Interface de chat
│   ├── pages/
│   │   └── LoginPage.tsx # Página de login
│   ├── contexts/
│   │   └── AuthContext.tsx # Contexto de auth
│   ├── lib/
│   │   ├── api.ts        # Cliente HTTP
│   │   └── keycloak.ts   # Integração Keycloak
│   └── types/
│       └── api.ts        # Tipos TypeScript
├── public/
│   └── silent-check-sso.html # Keycloak SSO
└── scripts/
    ├── test-frontend.sh  # Script Linux/Mac
    └── test-frontend.bat # Script Windows
```

## 🔄 Endpoints Utilizados

### Chat
- `POST /chat/test` - Chat sem autenticação
- `POST /chat/multi` - Chat com autenticação

### Autenticação
- Keycloak SSO para login
- Refresh automático de tokens
- Logout via Keycloak

## 🧪 Testes

```bash
# Verificar tipos
npm run type-check

# Linting
npm run lint

# Build
npm run build
```

## 🚀 Deploy

### Docker
```bash
# Build da imagem
docker build -t ia-markdown-frontend .

# Executar container
docker run -p 3000:80 ia-markdown-frontend
```

### Produção
```bash
# Build
npm run build

# Servir arquivos
npx serve -s dist -l 3000
```

## 📋 Checklist

- ✅ Login com Keycloak
- ✅ Chat interface
- ✅ Busca na web toggle
- ✅ Logout
- ✅ Design responsivo
- ✅ TypeScript
- ✅ Tailwind CSS
- ✅ Docker ready
- ✅ Scripts de teste

## 🎯 Próximos Passos

1. **Testar com backend real**
2. **Adicionar mais funcionalidades de chat**
3. **Melhorar UX/UI**
4. **Adicionar testes**
5. **Configurar CI/CD**

---

**IA-MARKDOWN Frontend** - Interface simples e funcional 🚀 