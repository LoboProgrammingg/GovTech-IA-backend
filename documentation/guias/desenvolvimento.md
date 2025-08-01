# Guia de Desenvolvimento - IA-MARKDOWN

## 🚀 Comandos de Desenvolvimento para Windows

Como você está no Windows e o `make` não está disponível, criamos scripts alternativos para facilitar o desenvolvimento.

### 📋 Comandos Disponíveis

#### **Formatação e Linting**
```powershell
# Formatar código (black + isort)
.\dev.bat format

# Executar linting completo (black, isort, flake8)
.\dev.bat lint

# Executar type checking (mypy)
.\dev.bat type-check

# Executar todas as verificações
.\dev.bat all
```

#### **Testes**
```powershell
# Executar testes
.\dev.bat test

# Executar testes com coverage
.\dev.bat test-cov
```

#### **Servidor de Desenvolvimento**
```powershell
# Iniciar servidor em modo desenvolvimento (com reload)
.\dev.bat dev

# Iniciar servidor principal
.\dev.bat main
```

#### **Dependências**
```powershell
# Instalar dependências
.\dev.bat install

# Instalar dependências de desenvolvimento
.\dev.bat install-dev

# Atualizar dependências
.\dev.bat update-deps

# Mostrar dependências
.\dev.bat show-deps

# Mostrar dependências desatualizadas
.\dev.bat show-outdated
```

#### **Docker**
```powershell
# Build da imagem Docker
.\dev.bat docker-build

# Iniciar serviços Docker Compose
.\dev.bat docker-compose-up

# Parar serviços Docker Compose
.\dev.bat docker-compose-down
```

#### **Limpeza**
```powershell
# Limpar arquivos temporários
.\dev.bat clean
```

### 🔧 Como Usar

#### **Opção 1: Usando o arquivo .bat (mais simples)**
```powershell
.\dev.bat [comando]
```

#### **Opção 2: Usando PowerShell diretamente**
```powershell
powershell -ExecutionPolicy Bypass -File "scripts\dev.ps1" [comando]
```

### 📝 Exemplos Práticos

```powershell
# 1. Formatar código
.\dev.bat format

# 2. Executar testes
.\dev.bat test

# 3. Iniciar servidor de desenvolvimento
.\dev.bat dev

# 4. Executar todas as verificações
.\dev.bat all
```

### 🛠️ Pré-requisitos

1. **Poetry instalado**: `poetry --version`
2. **Python 3.10+**: `python --version`
3. **Dependências instaladas**: `poetry install`

### 🔍 Troubleshooting

#### **Problema**: "ExecutionPolicy" bloqueado
**Solução**: Execute no PowerShell como administrador:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### **Problema**: Comandos não encontrados
**Solução**: Verifique se as dependências estão instaladas:
```powershell
poetry install --with dev,test
```

#### **Problema**: Erro de encoding
**Solução**: Use o PowerShell diretamente:
```powershell
powershell -ExecutionPolicy Bypass -File "scripts\dev.ps1" [comando]
```

### 📚 Comandos Equivalentes ao Makefile

| Makefile | Windows Script |
|----------|----------------|
| `make format` | `.\dev.bat format` |
| `make lint` | `.\dev.bat lint` |
| `make test` | `.\dev.bat test` |
| `make dev` | `.\dev.bat dev` |
| `make clean` | `.\dev.bat clean` |
| `make install` | `.\dev.bat install` |

### 🎯 Fluxo de Desenvolvimento Recomendado

1. **Formatar código**: `.\dev.bat format`
2. **Executar testes**: `.\dev.bat test`
3. **Verificar linting**: `.\dev.bat lint`
4. **Iniciar servidor**: `.\dev.bat dev`

### 📁 Estrutura dos Scripts

- `dev.bat` - Arquivo batch para facilitar o uso
- `scripts/dev.ps1` - Script PowerShell com todas as funcionalidades
- `Makefile` - Original (funciona apenas no Linux/Mac)

### 🚨 Notas Importantes

- Os scripts foram testados no PowerShell do Windows
- Use `Ctrl+C` para parar o servidor de desenvolvimento
- Para problemas de encoding, use o PowerShell diretamente
- Todos os comandos Poetry são executados automaticamente 