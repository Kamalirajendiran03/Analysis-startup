from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn

app = FastAPI()

# static files (css, js, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

# templates folder
templates = Jinja2Templates(directory="templates")

# Landing page
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# EDA page
@app.get("/eda", response_class=HTMLResponse)
async def read_eda(request: Request):
    return templates.TemplateResponse("eda.html", {"request": request})

# Model page
@app.get("/model", response_class=HTMLResponse)
async def read_model(request: Request):
    return templates.TemplateResponse("model.html", {"request": request})

# Prediction page
@app.get("/predict", response_class=HTMLResponse)
async def predict_page(request: Request):
    return templates.TemplateResponse("predict.html", {"request": request})

@app.post("/predict", response_class=HTMLResponse)
async def predict(request: Request, feature1: float = Form(...), feature2: float = Form(...)):
    # dummy model prediction (replace with your real model)
    result = feature1 + feature2
    return templates.TemplateResponse("predict.html", {"request": request, "result": result})

# Dashboard page
@app.get("/dashboard", response_class=HTMLResponse)
async def read_dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)

