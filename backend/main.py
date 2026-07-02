from fastapi import FastAPI
from backend.routers import auth, users, chat, projects, assignments, features

app = FastAPI(title="Team Management System API (Clean Arch)")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(chat.router)
app.include_router(projects.router)
app.include_router(assignments.router)
app.include_router(features.router)

@app.get("/")
def read_root():
    return {"msg": "TMS API is running"}
