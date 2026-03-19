from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

origins = ["http://localhost:11434"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Fixed RateLimiter as proper middleware
request_count = 0

@app.middleware("http")
async def rate_limiter(request: Request, call_next):
    global request_count
    if request.method == "POST":
        if request_count < 10:
            request_count += 1
            response = await call_next(request)
            return response
        else:
            return JSONResponse({"error": "Rate limit exceeded"}, status_code=429)
    return await call_next(request)


# Sample route
@app.get("/")
async def root():
    return {"message": "Hello from FastAPI"}


class DemoPostData(BaseModel):
    data: str


@app.post("/demo_post")
async def demo_post(post_data: DemoPostData):
    return {"message": f"Received data: {post_data.data}"}