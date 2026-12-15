from typing import List, Annotated
from pydantic import BaseModel
import uvicorn
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from src.services.redis_db import RedisService

app = FastAPI()

# Define Item model
class Item(BaseModel):
    name: str
    price: float

class User(BaseModel):
    name: str
    items: dict[str, Item]

# Temporary in-memory storage
items = {}

user = User(name="Base", items={})

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

redis_cli = None

@app.on_event('startup')
async def startup():
    global redis_cli
    redis_cli = RedisService()
    redis_cli.get_redis_client()
    return redis_cli


@app.post("/items/")
async def create_item(item: Item):
    global redis_cli
    redis_cli.set_redis_key('1',100)
    print(redis_cli.get_redis_key('1'))
    item_id = len(items) + 1
    user.items[item_id] = item
    return {"id": item_id, "item": item}

@app.post("/upload/")
async def upload_files(files: Annotated[List[UploadFile], File(description="Upload multiple files")]):
    results = []
    for file in files:
        content = await file.read()
        with open(file.filename, "wb") as f:
            f.write(content)
        results.append({"filename": file.filename, "size": len(content)})
    return {"message": "Files uploaded successfully", "files": results}





@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    message = f"hello {user.name}"
    return templates.TemplateResponse(request, "index.html", {"message": message, "user_items": user.items})

# READ
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return user.items.get(item_id, {"error": "Item not found"})

# UPDATE
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id in user.items:
        user.items[item_id] = item
        return {"message": "Item updated", "item": item}
    return {"error": "Item not found"}

# DELETE
@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    if item_id in user.items:
        deleted_item = user.items.pop(item_id)
        return {"message": "Item deleted", "item": deleted_item}
    return {"error": "Item not found"}


if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)
