"""主 FastAPI 应用"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router, set_graph_runner, set_services
from app.services import (
    EmbeddingService,
    SessionService,
    RawStoreService,
    MemoryStoreService,
    VectorStoreService,
    RetrievalService,
    RerankService,
)
from app.agents import (
    AnalyzerAgent,
    QAAgent,
    DebugAgent,
    HintAgent,
    PersonalizedAgent,
)
from app.graph.builder import create_graph_with_services


# Global services (exposed for health checks)
services = {}


async def init_services():
    """初始化所有服务"""
    embedding_model = EmbeddingService()

    # Create services
    session_service = SessionService()
    raw_store_service = RawStoreService()
    memory_store_service = MemoryStoreService()
    vector_store_service = VectorStoreService()
    rerank_service = RerankService()
    retrieval_service = RetrievalService(
        memory_store=memory_store_service,
        vector_store=vector_store_service,
    )

    # Create agents
    analyzer_agent = AnalyzerAgent()
    qa_agent = QAAgent()
    debug_agent = DebugAgent()
    hint_agent = HintAgent()
    personalized_agent = PersonalizedAgent()

    # Initialize databases
    await session_service.init_db()
    await raw_store_service.init_db()
    await memory_store_service.init_db()
    await vector_store_service.init_index()

    # Store in global dict
    services["embedding_model"] = embedding_model
    services["session_service"] = session_service
    services["raw_store_service"] = raw_store_service
    services["memory_store_service"] = memory_store_service
    services["vector_store_service"] = vector_store_service
    services["rerank_service"] = rerank_service
    services["retrieval_service"] = retrieval_service
    services["analyzer_agent"] = analyzer_agent
    services["qa_agent"] = qa_agent
    services["debug_agent"] = debug_agent
    services["hint_agent"] = hint_agent
    services["personalized_agent"] = personalized_agent

    # Create and set graph runner
    graph_runner = create_graph_with_services(services)
    set_graph_runner(graph_runner)
    set_services(services)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理器"""
    # Startup
    await init_services()
    yield
    # Shutdown
    pass


# Create FastAPI app
app = FastAPI(
    title="Multi-Agent Education Service",
    description="LangChain + LangGraph multi-agent microservice for education",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)


@app.get("/")
async def root():
    """根端点"""
    return {
        "service": "Multi-Agent Education Service",
        "version": "1.0.0",
        "endpoints": {
            "chat": "POST /agent/chat",
            "health": "GET /health",
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
