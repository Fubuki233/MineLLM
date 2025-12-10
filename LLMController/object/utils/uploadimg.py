from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
import uvicorn
import os

#
app = FastAPI()
data = {}

@app.post("/upload/")
async def upload_image(
    image: UploadFile = File(...),
    command: str = Form("")
):
    global data
    temp_path = f"/tmp/{image.filename}"
    with open(temp_path, "wb") as f:
        f.write(await image.read())
    object_name = analyze_image(temp_path)
    os.remove(temp_path)
    data = {
        "object_name": object_name,
        "command": command
    }
    return JSONResponse(content={"object_name": object_name, "command": command})
def get_data():
    return data
def init_api():
    uvicorn.run("object.utils.uploadimg:app", host="0.0.0.0", port=8000)

if __name__ == "__main__":
    from utils import analyze_image
    uvicorn.run("uploadimg:app", host="0.0.0.0", port=8000)
else:
    from  object.utils.utils import analyze_image