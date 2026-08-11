from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from service.config import settings
from service.database import Base, engine, get_db
from service.schemas import AnalyticsSummary, URLShortenRequest, URLShortenResponse
from service.service import URLService, AliasConflictError, ReservedAliasError


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)


@app.get("/healthz")
async def health_check():
    return {
        "status": "HEALTHY",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/v1/shorten", response_model=URLShortenResponse, status_code=status.HTTP_201_CREATED)
async def shorten_url(payload: URLShortenRequest, db: AsyncSession = Depends(get_db)):
    try:
        record = await URLService.create_short_url(db, payload, settings.BASE_URL)
        return URLShortenResponse(
            short_code=record.short_code,
            short_url=f"{settings.BASE_URL}/{record.short_code}",
            original_url=record.original_url,
            created_at=record.created_at,
            expires_at=record.expires_at,
        )
    except AliasConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ReservedAliasError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@app.get("/api/v1/analytics/{short_code}", response_model=AnalyticsSummary)
async def get_url_analytics(short_code: str, db: AsyncSession = Depends(get_db)):
    analytics = await URLService.get_analytics(db, short_code)
    if not analytics:
        raise HTTPException(status_code=404, detail="Analytics for specified code not found.")
    return analytics


@app.get("/{short_code}")
async def redirect_to_original(short_code: str, request: Request, db: AsyncSession = Depends(get_db)):
    ip = request.client.host if request.client else "0.0.0.0"
    user_agent = request.headers.get("user-agent", "")
    referrer = request.headers.get("referer")

    target_url = await URLService.resolve_url(db, short_code, ip, user_agent, referrer)
    if not target_url:
        raise HTTPException(status_code=404, detail="Short URL not found or has expired.")

    return RedirectResponse(url=target_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)