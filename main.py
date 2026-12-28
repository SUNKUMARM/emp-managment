from fastapi import FastAPI
from router import router
from database import Base, engine
import uvicorn

app = FastAPI()

app.include_router(router)

Base.metadata.create_all(bind=engine)
@app.get("/")
def read_root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)