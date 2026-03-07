from fastapi import FastAPI, HTTPException
from starlette.middleware.cors import CORSMiddleware
from pathlib import Path
from pydantic import BaseModel
from typing import List, Optional
import json
import os

app = FastAPI(title="Learn Thai API")

# Enable CORS for frontend access (development-friendly defaults)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Add obligatory cors header to allow frontend access from any origin for now
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_stories():
    p = Path(os.getcwd()) / 'stories.json'
    if not p.exists():
        return {"stories": []}
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return {"stories": []}


class StoryListItem(BaseModel):
    uid: str
    title: str
    english_title: Optional[str]


@app.get('/api/stories/', response_model=List[StoryListItem])
def stories_list():
    data = load_stories()
    out = []
    for s in data.get('stories', []):
        title_obj = s.get('title', {}) if isinstance(s, dict) else {}
        out.append(
            {
                'uid': s.get('uid') or str(s.get('id')),
                'title': title_obj.get('thai') or title_obj.get('transliteration') or '',
                'english_title': title_obj.get('english') or ''
            }
        )
    return out


@app.get('/api/stories/{uid}')
def story_detail(uid: str):
    data = load_stories()
    for s in data.get('stories', []):
        if str(s.get('uid')) == uid:
            return s
    raise HTTPException(status_code=404, detail='Not found')
