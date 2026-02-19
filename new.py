from openai import OpenAI
from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi import Request, WebSocketDisconnect
from typing import Annotated
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi import Request
from starlette.websockets import WebSocket
import base64, uuid, os
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="Templates")
client=OpenAI()
#--------------HTTP PAGE-------------------#
@app.get("/", response_class=HTMLResponse)
async def chat_page(request: Request):
    return templates.TemplateResponse("home.html", {"request": request})
#-------------WEBSOCKET CHAT---------------#
@app.websocket("/ws")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket connected")

    chat_log = [
        {"role": "system", "content": "You are a helpful finance assistant."}
    ]

    try:
        while True:
            user_input = await websocket.receive_text()
            print("USER SAID:", user_input)

            chat_log.append({"role": "user", "content": user_input})

            print("CALLING OPENAI...")

            try:
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=chat_log,
                    temperature=0.6,
                    timeout=20
                )
            except Exception as e:
                error_msg = f"OpenAI error: {str(e)}"
                print(error_msg)
                await websocket.send_text(error_msg)
                continue

            print("OPENAI RESPONDED")

            bot_reply = response.choices[0].message.content
            print("BOT:", bot_reply)

            chat_log.append({"role": "assistant", "content": bot_reply})

            await websocket.send_text(bot_reply)

    except WebSocketDisconnect:
        print("WebSocket disconnected")

#----------Image generation-------------#
@app.get("/image", response_class=HTMLResponse)
async def image_page(request: Request):
    return templates.TemplateResponse("image.html", {"request": request})


@app.post("/image", response_class=HTMLResponse)
async def generate_image(request: Request, prompt: str = Form(...)):
    result = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size="1024x1024"
    )

    image_base64 = result.data[0].b64_json
    image_bytes = base64.b64decode(image_base64)

    filename = f"{uuid.uuid4()}.png"
    image_path = f"static/images/{filename}"

    os.makedirs("static/images", exist_ok=True)
    with open(image_path, "wb") as f:
        f.write(image_bytes)

    return templates.TemplateResponse(
        "image.html",
        {
            "request": request,
            "image_url": f"/static/images/{filename}",
            "prompt": prompt
        }
    )
#@app.websocket("/ws")
#async def websocket_chat(websocket: WebSocket):

   #
      #  user_input = await websocket.receive_text()
     #   print("User:" , user_input)
      #  chat_log.append({"role" : "user", "content" : user_input})
      #  response = client.chat.completions.create( model="gpt-3.5-turbo",
       # messages=chat_log,
       # temperature=0.6
       # )
       # bot_reply = response.choices[0].message.content
        #chat_log.append({"role" : "assistant", "content" : bot_reply})
       # await websocket.send_text(bot_reply)
    #except WebSocketDisconnect:
    #  print("WebSocket disconnected")
#@app.get("/image", response_class=HTMLResponse)
#async def image_page(request: Request):
 #   return templates.TemplateResponse("image.html", {"request": request})
#@app.post("/image", response_class=HTMLResponse)
#async def image_page(request: Request, prompt: str = Form(...)):
#    result=client.images.generate(model="gpt-image-1",prompt=prompt, size="1024x1024")
 #   image_url = result.data[0].url
 #   return templates.TemplateResponse("image.html", {"request": request, "result": prompt})