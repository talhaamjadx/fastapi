from fastapi import FastAPI, Request;
from fastapi.middleware.cors import CORSMiddleware;
from dotenv import load_dotenv;
from app.api import router;
from app.middlewares import RequestTimeMiddleware;
from fastapi.templating import Jinja2Templates;
from fastapi.staticfiles import StaticFiles;
from fastapi.responses import HTMLResponse;
from contextlib import asynccontextmanager;
from app.database.db_connection import engine;
# import app.database.orm.models;
import app.database;
# from app.database.orm.base import Base;
from app.database.metadata import metadata_obj;


@asynccontextmanager
async def lifecycle(app: FastAPI):
    print("code executed before the application starts");
    # creates table on the connected DB from the engine
    metadata_obj.create_all(engine);
    yield;
    print("code exexuted after the app has shutdown");
    
app = FastAPI(lifespan=lifecycle);

load_dotenv();

app.include_router(router);

    

# enforces the HTTPS/WSS sceheme, any request made to the server will be forced to use the secure protocol
# app.add_middleware(HTTPSRedirectMiddleware) 

app.add_middleware(
    CORSMiddleware, 
    allow_methods=["*"],
    allow_origins=["*"],
    allow_headers=["*"],
    allow_credentials=True
)

app.frontend("/frontend", directory="app/frontend");

app.add_middleware(RequestTimeMiddleware);

def health(request: Request):
    return {
        "status": "Server is healthy!",
        "host": request.client.host #request can be used directly
    }

app.add_api_route("/health", health, methods=["GET"]);
    
sub_app = FastAPI();

sub_app.add_api_route("/health", health, methods=["GET"]);

app.mount("/sub-app", sub_app)

app.mount("/static", StaticFiles(directory="app/static"), name="static");

templates = Jinja2Templates(directory="app/templates");

@app.get("/main")
def get_html(request: Request, q: str | None = None) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="index.html", context={"query": q});