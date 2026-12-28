from fastapi import FastAPI
import uvicorn

from database import Base, engine
from router import auth, employee

app = FastAPI()

app.include_router(employee.router)
app.include_router(auth.router)

Base.metadata.create_all(bind=engine)
@app.get("/")
def read_root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)