from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Мое первое FastAPI приложение")

@app.get("/")
def read_root():
    return {"message": "Hello World"}

class Item(BaseModel):
    name: str
    price: float
    is_offer: bool = None


@app.post("/items/")
def create_item(item: Item):
    return {"item_name": item.name, "price": item.price}
