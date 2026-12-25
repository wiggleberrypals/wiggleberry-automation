import argparse, json, os, pathlib, subprocess
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
parser = argparse.ArgumentParser()
parser.add_argument("video")
parser.add_argument("--metadata", required=True)
args = parser.parse_args()
path = pathlib.Path(args.video)
if not path.is_file() or path.stat().st_size == 0:
    raise ValueError("Missing or empty video")
probe = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(path)]))
if not any(s["codec_type"]=="video" for s in probe["streams"]):
    raise ValueError("No video stream")
m = json.loads(pathlib.Path(args.metadata).read_text())
if not m.get("title") or not m.get("description"):
    raise ValueError("Missing metadata")
creds = Credentials(token=None, refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token", client_id=os.environ["YOUTUBE_CLIENT_ID"], client_secret=os.environ["YOUTUBE_CLIENT_SECRET"], scopes=SCOPES)
youtube = build("youtube","v3",credentials=creds)
response = youtube.videos().insert(part="snippet,status",body={"snippet":{"title":m["title"],"description":m["description"],"categoryId":"27"},"status":{"privacyStatus":"private","selfDeclaredMadeForKids":True}},media_body=MediaFileUpload(str(path),resumable=True)).execute()
print("Private test upload:",response["id"])
