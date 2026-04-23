from fastapi import FastAPI
from pydantic import BaseModel
import json

app = FastAPI(title="Hasil Scraping Wired.com",version="1.0")

with open('hasil_scrape.json', 'r') as f:
    data = json.load(f)
    
@app.get("/")
def cek_server():
    return{
        "message" : "Server Sudah Berjalan"
    }

@app.get("/ambil-data")
def ambil_data():
    return data