# Implementação Técnica - IA-MARKDOWN

## 🏗️ Visão Geral da Implementação

Este documento detalha a implementação técnica do IA-MARKDOWN, incluindo arquitetura, padrões de design e decisões técnicas.

## 🧠 Arquitetura de IA

### Pipeline de Processamento
```mermaid
graph TD
    A[Input] --> B[Preprocessing]
    B --> C[Intent Analysis]
    C --> D[Retriever Selection]
    D --> E[Vector Search]
    E --> F[Context Assembly]
    F --> G[LLM Processing]
    G --> H[Response Generation]
    H --> I[Post-processing]
    I --> J[Output]
```

### Componentes Principais

#### 1. Pipeline Handler (`src/ai/pipeline/handler.py`)
```python
class PipelineHandler:
    """Gerenciador principal do pipeline de IA."""
    
    def __init__(self, config: PipelineConfig):
        self.config = config
        self.retriever = self._setup_retriever()
        self.llm = self._setup_llm()
        self.memory = self._setup_memory()
    
    async def process(self, message: str, context_id: str = None) -> PipelineResponse:
        """Processa uma mensagem através do pipeline completo."""
        
        # 1. Análise de intenção
        intent = await self._analyze_intent(message)
        
        # 2. Seleção de retriever
        retriever = self._select_retriever(intent)
        
        # 3. Busca vetorial
        documents = await retriever.retrieve(message)
        
        # 4. Montagem de contexto
        context = self._assemble_context(documents, context_id)
        
        # 5. Processamento LLM
        response = await self.llm.generate(context, message)
        
        # 6. Pós-processamento
        final_response = self._post_process(response)
        
        return PipelineResponse(
            response=final_response,
            sources=documents,
            metadata=self._create_metadata()
        )
```

#### 2. Retriever System (`src/ai/retriever/`)
```python
class PGVectorRetriever:
    """Retriever baseado em PostgreSQL com pgvector."""
    
    def __init__(self, collection_name: str, config: RetrieverConfig):
        self.collection_name = collection_name
        self.config = config
        self.vectorstore = self._load_vectorstore()
    
    async def retrieve(self, query: str, k: int = 5) -> List[Document]:
        """Recupera documentos relevantes."""
        
        # 1. Embedding da query
        query_embedding = await self._get_embedding(query)
        
        # 2. Busca vetorial
        results = await self.vectorstore.similarity_search_with_score(
            query_embedding,
            k=k
        )
        
        # 3. Filtragem por threshold
        filtered_results = [
            doc for doc, score in results 
            if score >= self.config.similarity_threshold
        ]
        
        return filtered_results
```

#### 3. Memory System (`src/ai/memory/`)
```python
class MemoryHandler:
    """Gerenciador de memória para contexto de conversa."""
    
    def __init__(self, config: MemoryConfig):
        self.config = config
        self.redis_client = self._setup_redis()
    
    async def get_context(self, context_id: str) -> List[Message]:
        """Obtém contexto de uma conversa."""
        context_data = await self.redis_client.get(f"context:{context_id}")
        if context_data:
            return json.loads(context_data)
        return []
    
    async def add_message(self, context_id: str, message: Message):
        """Adiciona mensagem ao contexto."""
        context = await self.get_context(context_id)
        context.append(message)
        
        # Compressão se necessário
        if len(context) > self.config.max_messages:
            context = await self._compress_context(context)
        
        await self.redis_client.set(
            f"context:{context_id}",
            json.dumps(context),
            ex=self.config.ttl
        )
```

## 🌐 Implementação da API

### FastAPI Application (`src/api/main.py`)
```python
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(
    title="IA-MARKDOWN API",
    description="API para sistema de IA com RAG",
    version="3.0.0"
)

# Middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])

# Rate limiting
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    user_id = get_user_id_from_token(request)
    if not await check_rate_limit(user_id):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    response = await call_next(request)
    return response
```

### Router Implementation (`src/api/routers/chat.py`)
```python
from fastapi import APIRouter, Depends, HTTPException
from src.api.schemas.chat import ChatRequest, ChatResponse
from src.api.security import get_current_user
from src.ai.pipeline.handler import PipelineHandler

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
    pipeline_handler: PipelineHandler = Depends(get_pipeline_handler)
):
    """Processa mensagem de chat."""
    
    try:
        # Processar através do pipeline
        response = await pipeline_handler.process(
            message=request.message,
            context_id=request.context_id,
            pipeline=request.pipeline
        )
        
        return ChatResponse(
            response=response.response,
            context_id=response.context_id,
            sources=response.sources,
            metadata=response.metadata
        )
        
    except Exception as e:
        logger.error(f"Erro no processamento de chat: {e}")
        raise HTTPException(status_code=500, detail="Erro interno do servidor")
```

## 📊 Implementação do Vectorstore

### Vectorstore Handler (`src/data/vectorstore/vectorstore_handler.py`)
```python
from langchain_community.vectorstores import PGVector
from langchain_google_genai import GoogleGenerativeAIEmbeddings

class VectorstoreHandler:
    """Gerenciador de vectorstores PostgreSQL."""
    
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.GEMINI_API_KEY
        )
    
    def create_vectorstore(self, documents: List[Document], collection_name: str):
        """Cria um novo vectorstore."""
        
        connection_string = self._get_connection_string()
        
        vectorstore = PGVector.from_documents(
            documents=documents,
            embedding=self.embeddings,
            collection_name=collection_name,
            connection_string=connection_string,
            pre_delete_collection=True
        )
        
        return vectorstore
    
    def load_vectorstore(self, collection_name: str) -> Optional[PGVector]:
        """Carrega um vectorstore existente."""
        
        try:
            connection_string = self._get_connection_string()
            return PGVector(
                collection_name=collection_name,
                connection_string=connection_string,
                embedding_function=self.embeddings
            )
        except Exception as e:
            logger.warning(f"Vectorstore '{collection_name}' não encontrado: {e}")
            return None
```

### Document Processing (`src/data/vectorstore/ingestion.py`)
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.document_loaders import UnstructuredMarkdownLoader

class DocumentProcessor:
    """Processador de documentos para ingestão."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def process_document(self, file_path: str, collection: str) -> List[Document]:
        """Processa um documento para ingestão."""
        
        # 1. Carregar documento
        loader = UnstructuredMarkdownLoader(file_path)
        raw_documents = loader.load()
        
        # 2. Dividir em chunks
        chunks = self.text_splitter.split_documents(raw_documents)
        
        # 3. Adicionar metadados
        for chunk in chunks:
            chunk.metadata.update({
                "source": file_path,
                "collection": collection,
                "processed_at": datetime.now().isoformat()
            })
        
        return chunks
```

## 🔧 Implementação de Configuração

### Settings Management (`src/core/config.py`)
```python
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Configurações da aplicação."""
    
    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    
    # AI
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    
    # Authentication
    keycloak_url: str = Field(..., env="KEYCLOAK_URL")
    keycloak_realm: str = Field(..., env="KEYCLOAK_REALM")
    keycloak_client_id: str = Field(..., env="KEYCLOAK_CLIENT_ID")
    keycloak_client_secret: str = Field(..., env="KEYCLOAK_CLIENT_SECRET")
    
    # Redis
    redis_url: str = Field(..., env="REDIS_URL")
    
    # API
    environment: str = Field("development", env="ENVIRONMENT")
    cors_allowed_origins: List[str] = Field(
        ["http://localhost:3000"],
        env="CORS_ALLOWED_ORIGINS"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

## 🧪 Implementação de Testes

### Test Configuration (`tests/conftest.py`)
```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.api.main import app
from src.api.database import get_db

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db_session():
    """Fixture para sessão de banco de teste."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(db_session):
    """Fixture para cliente de teste."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)
```

### API Tests (`tests/test_api.py`)
```python
import pytest
from fastapi.testclient import TestClient

def test_health_check(client: TestClient):
    """Testa endpoint de health check."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_chat_endpoint(client: TestClient, mock_pipeline):
    """Testa endpoint de chat."""
    response = client.post(
        "/chat",
        json={
            "message": "Test message",
            "pipeline": "default"
        }
    )
    assert response.status_code == 200
    assert "response" in response.json()

@pytest.mark.asyncio
async def test_pipeline_processing(mock_pipeline):
    """Testa processamento do pipeline."""
    response = await mock_pipeline.process("Test message")
    assert response.response is not None
    assert len(response.sources) > 0
```

## 🔒 Implementação de Segurança

### Authentication (`src/api/security.py`)
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from keycloak import KeycloakOpenID

security = HTTPBearer()

class SecurityManager:
    """Gerenciador de segurança."""
    
    def __init__(self):
        self.keycloak = KeycloakOpenID(
            server_url=settings.KEYCLOAK_URL,
            client_id=settings.KEYCLOAK_CLIENT_ID,
            client_secret_key=settings.KEYCLOAK_CLIENT_SECRET,
            realm_name=settings.KEYCLOAK_REALM,
            verify=True
        )
    
    async def get_current_user(
        self, 
        credentials: HTTPAuthorizationCredentials = Depends(security)
    ) -> dict:
        """Valida token e retorna informações do usuário."""
        
        try:
            token = credentials.credentials
            user_info = self.keycloak.decode_token(
                token,
                key=self.keycloak.public_key(),
                options={
                    "verify_signature": True,
                    "verify_aud": True,
                    "verify_exp": True
                }
            )
            return user_info
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido"
            )
    
    def require_role(self, required_role: str):
        """Decorator para verificar roles."""
        def role_checker(current_user: dict = Depends(self.get_current_user)):
            if required_role not in current_user.get("realm_access", {}).get("roles", []):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Acesso negado"
                )
            return current_user
        return role_checker
```

## 📈 Implementação de Monitoramento

### Logging (`src/core/logging.py`)
```python
import logging
import json
from datetime import datetime

class StructuredLogger:
    """Logger estruturado para monitoramento."""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Handler para console
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def log_request(self, user_id: str, endpoint: str, processing_time: float):
        """Log de requisição."""
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "endpoint": endpoint,
            "processing_time": processing_time,
            "type": "request"
        }
        self.logger.info(json.dumps(log_data))
    
    def log_error(self, error: Exception, context: dict = None):
        """Log de erro."""
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "error": str(error),
            "error_type": type(error).__name__,
            "context": context or {},
            "type": "error"
        }
        self.logger.error(json.dumps(log_data))
```

## 🚀 Implementação de Performance

### Caching (`src/core/cache.py`)
```python
import redis
import json
from typing import Optional, Any

class CacheManager:
    """Gerenciador de cache Redis."""
    
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL)
    
    async def get(self, key: str) -> Optional[Any]:
        """Obtém valor do cache."""
        value = self.redis_client.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600):
        """Define valor no cache."""
        self.redis_client.setex(
            key,
            ttl,
            json.dumps(value)
        )
    
    async def delete(self, key: str):
        """Remove valor do cache."""
        self.redis_client.delete(key)
    
    async def increment(self, key: str, ttl: int = 60) -> int:
        """Incrementa contador."""
        pipe = self.redis_client.pipeline()
        pipe.incr(key)
        pipe.expire(key, ttl)
        result = pipe.execute()
        return result[0]
```

## 🔧 Implementação de Migrações

### Alembic Configuration (`alembic/env.py`)
```python
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
from src.api.models import Base
from src.core.config import settings

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def get_url():
    return settings.database_url

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = get_url()
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

---

Esta implementação técnica fornece uma base sólida e escalável para o IA-MARKDOWN, seguindo boas práticas de desenvolvimento e arquitetura. 