# IA-MARKDOWN Frontend

Frontend moderno para o sistema IA-MARKDOWN, construído com React, TypeScript e Tailwind CSS.

## 🚀 Tecnologias

- **React 18** - Biblioteca de interface
- **TypeScript** - Tipagem estática
- **Tailwind CSS** - Framework CSS utilitário
- **Vite** - Build tool rápida
- **React Router** - Roteamento
- **React Query** - Gerenciamento de estado do servidor
- **Axios** - Cliente HTTP
- **Lucide React** - Ícones
- **React Hot Toast** - Notificações

## 📦 Instalação

```bash
# Instalar dependências
npm install

# Executar em desenvolvimento
npm run dev

# Build para produção
npm run build

# Preview da build
npm run preview
```

## 🏗️ Estrutura do Projeto

```
src/
├── components/          # Componentes reutilizáveis
│   ├── ui/             # Componentes base (Button, Input, Card)
│   ├── Chat/           # Interface de chat
│   └── Layout/         # Layout principal
├── contexts/           # Contextos React (Auth)
├── lib/                # Utilitários e configurações
│   └── api.ts          # Cliente HTTP
├── types/              # Tipos TypeScript
│   └── api.ts          # Tipos da API
├── App.tsx             # Componente principal
└── main.tsx            # Ponto de entrada
```

## 🔧 Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
VITE_API_URL=http://localhost:8000
VITE_KEYCLOAK_URL=http://localhost:8080
VITE_KEYCLOAK_REALM=ia-markdown
VITE_KEYCLOAK_CLIENT_ID=ia-markdown-frontend
```

### Proxy de Desenvolvimento

O Vite está configurado para fazer proxy das requisições `/api` para `http://localhost:8000`:

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, ''),
    },
  },
}
```

## 🎨 Design System

### Cores

- **Primary**: Azul (#3B82F6)
- **Secondary**: Cinza (#64748B)
- **Success**: Verde (#10B981)
- **Warning**: Amarelo (#F59E0B)
- **Error**: Vermelho (#EF4444)

### Componentes Base

- **Button**: Botões com variantes (primary, secondary, outline, ghost, destructive)
- **Input**: Campos de entrada com validação
- **Card**: Containers com sombra e borda
- **Layout**: Layout responsivo com header

## 🔐 Autenticação

O sistema usa Keycloak para autenticação:

1. **Login**: Redirecionamento para Keycloak
2. **Tokens**: JWT armazenados no localStorage
3. **Refresh**: Renovação automática de tokens
4. **Logout**: Limpeza de tokens e redirecionamento

## 📱 Funcionalidades

### Chat Interface
- Conversação com IA
- Busca na web opcional
- Histórico de mensagens
- Indicadores de carregamento

### Gestão de Usuários
- Perfil do usuário
- Configurações de conta
- Alteração de senha

### Documentos
- Listagem de documentos
- Visualização de conteúdo
- Upload de arquivos

### Configurações (Admin)
- Gestão de prompts
- Gestão de templates
- Configuração de pipelines
- Configuração de retrievers

## 🧪 Testes

```bash
# Executar testes
npm test

# Verificar tipos
npm run type-check

# Linting
npm run lint
```

## 📦 Build e Deploy

### Build de Produção

```bash
npm run build
```

O build será gerado na pasta `dist/`.

### Docker

```dockerfile
FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=0 /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## 🔄 Integração com Backend

### Endpoints Principais

- `POST /api/chat/test` - Chat sem autenticação
- `POST /api/chat/multi` - Chat com todos os vectorstores
- `GET /api/users/profile` - Perfil do usuário
- `GET /api/documents/` - Lista de documentos
- `GET /api/prompts/` - Lista de prompts (admin)
- `GET /api/templates/` - Lista de templates (admin)

### Autenticação

Todas as requisições autenticadas incluem o header:
```
Authorization: Bearer <access_token>
```

## 🚀 Próximos Passos

1. **Página de Login**: Integração completa com Keycloak
2. **Dashboard**: Visão geral do sistema
3. **Gestão de Documentos**: Upload e visualização
4. **Configurações Avançadas**: Para administradores
5. **Testes**: Cobertura completa de testes
6. **PWA**: Funcionalidades offline

## �� Licença

MTI - GOV 