@echo off
echo 🧪 TESTANDO FRONT-END IA-MARKDOWN
echo ==================================

REM Verificar se o Node.js está instalado
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js não encontrado. Instale o Node.js primeiro.
    pause
    exit /b 1
)

REM Verificar se o npm está instalado
npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ npm não encontrado. Instale o npm primeiro.
    pause
    exit /b 1
)

REM Navegar para o frontend
cd frontend

REM Verificar se as dependências estão instaladas
if not exist "node_modules" (
    echo 📦 Instalando dependências...
    npm install
)

REM Verificar se o backend está rodando
echo 🔍 Verificando conexão com o backend...
curl -s http://localhost:8000/health/ >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Backend está rodando em http://localhost:8000
) else (
    echo ⚠️  Backend não está rodando em http://localhost:8000
    echo    Certifique-se de que o backend está iniciado antes de continuar.
)

REM Iniciar o servidor de desenvolvimento
echo 🌐 Iniciando servidor de desenvolvimento...
echo    Frontend: http://localhost:3000
echo    API: http://localhost:8000
echo.
echo 📋 Para testar:
echo    1. Acesse http://localhost:3000
echo    2. Clique em 'Entrar com Keycloak'
echo    3. Faça login com admin / admin123
echo    4. Teste o chat com IA
echo.
echo Pressione Ctrl+C para parar o servidor

npm run dev 