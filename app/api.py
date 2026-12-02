from fastapi import APIRouter, BackgroundTasks, Body, status;
from app.routers import users, items;
from app.utils.auth import authenticator;
from collections.abc import AsyncIterable, Iterable;
from pydantic import BaseModel;
from fastapi.sse import EventSourceResponse, ServerSentEvent;
from typing import Annotated;
from app.data.random import story;
from fastapi.responses import StreamingResponse, Response;
from pathlib import Path;

router = APIRouter(prefix="/api", tags=["api"]);

router.include_router(users.router);
router.include_router(items.router);

router.add_api_route("/token", authenticator, methods=["POST"]);
    
@router.get("/health")
def heath():
    return {
        "status": "API is healthy!"
    }
    

class Item(BaseModel):
    name: str
    description: str | None


items = [
    Item(name="Plumbus", description="A multi-purpose household device."),
    Item(name="Portal Gun", description="A portal opening device."),
    Item(name="Meeseeks Box", description="A box that summons a Meeseeks."),
]

# Server Sent Events is how AI chat streaming happens
@router.get("/items/stream", response_class=EventSourceResponse)
async def stream_items() -> AsyncIterable[ServerSentEvent]:
    yield ServerSentEvent(raw_data="the connection starts in 3,2,1...");
    for index,item in enumerate(items):
        yield ServerSentEvent(data=item, id=str(index+1), retry=5000, event="item_update")
        
def write_email(email: str):
    with open("emails.txt", mode="w") as file:
        file.write(f"email sent for: {email}");
        
# background task can be used for smaller tasks that can be run after the response has been sent
@router.post("/send-email")
def send_email(email: Annotated[str, Body()], background_tasks: BackgroundTasks):
    background_tasks.add_task(write_email, email);
    return {
        "status": status.HTTP_202_ACCEPTED,
        "message": "Email received, notification will be sent shortly",
    }
    
@router.get("/story", response_class=StreamingResponse)
async def get_story() -> AsyncIterable[str]:
    for line in story.splitlines():
        yield line;
        

BASE_DIR = Path(__file__).resolve().parent;
image_path = f"{BASE_DIR}/data/images/Web_KTW_Startseite.jpg";
CHUNK_SIZE = 64 * 1024;        

class JPGStreamingResponse(StreamingResponse):
    media_type="image/jpg";
    
# @router.get("/rkish-image", response_class=JPGStreamingResponse)
# def get_rkish_image() -> Iterable[bytes]:
#     with open(image_path, "rb") as file:
#         while chunk := file.read(CHUNK_SIZE):
#             yield chunk;

# the above commented function is another way of doing this
def render_image():
    with open(image_path, "rb") as file:
        while chunk := file.read(CHUNK_SIZE):
            yield chunk;
            
@router.get("/rkish-image")
def get_rkish_image() -> Iterable[bytes]:
    response = JPGStreamingResponse(render_image());
    response.set_cookie(key="name", value="Talha"); # server side cookies
    response.headers["X-Cat-Dog"] = "alone in the world"
    return response;

@router.get("/regular-ass-html")
def get_regular_html():
    html_string = """
        <!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
</head>
<body>
    
</body>
</html>
    """
    return Response(content=html_string, media_type="text/html"); # or we could return the html string directly and set HTTPResponsne as the response_class in the path operation decorator or simple by returning HTTPResponse