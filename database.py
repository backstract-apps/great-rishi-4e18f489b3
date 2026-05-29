

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-2ff334a488cc41b992803ef3cffa872b-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAwNTY0MjksInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3M2ExLThiMDEtN2M5ZS04NTUxLWNkZGE4NmU4NjBkYyJdfSwicnciOnsibnMiOlsiMDE5ZTczYTEtOGIwMS03YzllLTg1NTEtY2RkYTg2ZTg2MGRjIl19fSwicmlkIjoiN2JkMGRkODUtMmRjOC00MTZkLWI1ODQtZWQ5NjlkY2Y1NmIzIn0.pjztPXMIM1E59Wkvgx57VLjv_TRIP6uAOeQYAcKyJ5-h-gyO1PU02WHAfYg0Ib37BTBojaTRY_emDTgKLlCiDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

