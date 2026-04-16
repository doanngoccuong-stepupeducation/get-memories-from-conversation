from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import psycopg2
import json
import os

from dotenv import load_dotenv

load_dotenv()  # load .env file

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_CONFIG: dict[str, str | int] = {
    "host": os.environ["POSTGRES_HOST"],
    "port": int(os.environ["POSTGRES_PORT"]),
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
    "database": os.environ["POSTGRES_DB"],
}


class QueryRequest(BaseModel):
    conversation_id: str


@app.get("/")
def root():
    return {"status": "ok", "message": "Memories Lookup API"}


@app.get("/memories")
def get_memories(conversation_id: str):
    try:
        conn = psycopg2.connect(**DB_CONFIG, connect_timeout=10)
        cur = conn.cursor()
        cur.execute(
            """
            SELECT memories_extracted
            FROM conversation_events
            WHERE conversation_id = %s
            """,
            (conversation_id,),
        )
        row = cur.fetchone()
        cur.close()
        conn.close()

        if row is None:
            return {"found": False, "conversation_id": conversation_id, "memories_extracted": None}

        raw = row[0]
        if raw is None:
            return {"found": True, "conversation_id": conversation_id, "memories_extracted": None}

        # Try to parse as JSON
        if isinstance(raw, str):
            try:
                memories = json.loads(raw)
            except Exception:
                memories = raw
        else:
            memories = raw

        return {"found": True, "conversation_id": conversation_id, "memories_extracted": memories}

    except Exception as e:
        return {"found": False, "error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
