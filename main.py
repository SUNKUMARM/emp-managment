import time
from fastapi import FastAPI, Request
import uvicorn

from database import Base, engine
from router import auth, employee

app = FastAPI()


@app.middleware("http")
async def log_requests(request: Request, call_next):

    # Before endpoint execution
    start_time = time.perf_counter()

    print(f"Request: {request.method} {request.url}")

    # Execute endpoint
    response = await call_next(request)

    # Calculate execution time
    process_time = time.perf_counter() - start_time

    # Convert seconds to milliseconds
    process_time_ms = process_time * 1000

    print(f"Response: {response.status_code}")
    print(f"Execution Time: {process_time_ms:.2f} ms")

    # Add response header
    response.headers["X-Process-Time"] = str(
        round(process_time_ms, 2)
    )

    return response


app.include_router(employee.router)
app.include_router(auth.router)

Base.metadata.create_all(bind=engine)
@app.get("/")
def read_root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)