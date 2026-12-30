# 02 - FastAPI: Cheatsheet

## App and router
```python
app = FastAPI(title="API", version="1.0")
router = APIRouter(prefix="/v1/items", tags=["items"])
app.include_router(router)
@router.get("/{item_id}", response_model=ItemOut)
def get_item(item_id: str, repo: RepoDep): ...
```

## Parameter sources
| Python annotation | HTTP source |
|---|---|
| scalar `item_id: int` in path | path |
| scalar `limit: int = Query(20, ge=1, le=100)` | query |
| Pydantic `payload: ItemIn` | JSON body |
| `authorization: str = Header()` | header |
| `file: UploadFile = File()` | multipart file |
| `form: str = Form()` | multipart field |

## Pydantic v2
```python
class In(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=100)
    tags: list[str] = Field(default_factory=list)
    n: int = Field(ge=1, le=100)
    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str: return v.strip()

class Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; created_at: datetime

payload.model_dump(exclude_unset=True)
```

## Status / errors
```python
@router.post("", status_code=201)
raise HTTPException(404, detail={"code":"not_found"})
return JSONResponse(status_code=202, content={"job_id": jid}, headers={"Location": f"/v1/jobs/{jid}"})
@app.exception_handler(MyDomainError)
```
Validation default: 422. Never return stack trace/internal error. Use consistent Problem Details.

## Dependency injection
```python
def get_repo(): yield repo
RepoDep = Annotated[Repo, Depends(get_repo)]
app.dependency_overrides[get_repo] = lambda: fake_repo   # test
```

## Lifespan / middleware
```python
@asynccontextmanager
async def lifespan(app):
    app.state.client = httpx.AsyncClient(timeout=10)
    yield
    await app.state.client.aclose()
app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def request_id(req, call_next):
    resp = await call_next(req); resp.headers["X-Request-ID"] = req.state.request_id; return resp
```

## Test
```python
with TestClient(app) as c:
    r = c.post("/v1/items", json={"name":"x"})
    assert r.status_code == 201
```
Async: `async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:`. Enter lifespan when required.

## Run
`uvicorn app.main:app --reload --port 8000` dev; `uvicorn app.main:app --host 0.0.0.0 --port 8000` container.
Docs: `/docs`, `/redoc`, `/openapi.json`.

## Health
`/healthz`: alive (liveness); `/readyz`: ready to serve (readiness; dependencies loaded).

## Rules
Use sync endpoint for blocking sync I/O; async only with async libraries. No `time.sleep`/`requests` inside async. File upload: `UploadFile`, size/type validation. Long work: 202 + job queue, not BackgroundTasks. Auth/tenant from server-side identity, never request body.
