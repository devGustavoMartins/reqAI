from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import update
from app.database.session import Base, engine, Session
from app.models.analysis import Analysis
from app.api.routes import router

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with Session.begin() as db:
        db.execute(update(Analysis).where(Analysis.status == 'PROCESSANDO').values(
            status='FALHA', stage='FALHA', error='Execução interrompida pela reinicialização. Solicite uma nova execução.'))
    yield

app = FastAPI(title='ReqAI', version='1.0.0', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173', 'http://127.0.0.1:5173'],
                   allow_methods=['GET', 'POST'], allow_headers=['Content-Type'])
app.include_router(router)
