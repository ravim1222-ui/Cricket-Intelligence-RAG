from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from database.db import init
from analytics.queries import players,compare,matches,match_detail,team_summary
from rag.pipeline import retrieve,answer,add_document
app=FastAPI(title="Cricket Intelligence API",version="1.0")
@app.on_event("startup")
def startup(): init()
class Ask(BaseModel): question:str; top_k:int=5
class Compare(BaseModel): player1:str; player2:str; format:str|None=None
class Doc(BaseModel): title:str; text:str; source:str="manual"
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/players/search")
def search(q:str): return players(q)
@app.post("/players/compare")
def player_compare(x:Compare):
    r=compare(x.player1,x.player2,x.format)
    if not r: raise HTTPException(404,"Players not found; ingest data first")
    return {"players":r,"note":"Aggregates over loaded data. Validate dismissal-based batting averages separately; this MVP reports runs and strike rate."}
@app.get("/matches")
def match_list(limit:int=50): return matches(min(max(limit,1),100))
@app.get("/matches/{mid}")
def match(mid:str):
    r=match_detail(mid)
    if not r: raise HTTPException(404,"Match not found")
    return r
@app.get("/teams/{team}/summary")
def team(team:str): return team_summary(team)
@app.post("/ask")
def ask(x:Ask):
    docs=retrieve(x.question,min(max(x.top_k,1),15))
    return {"answer":answer(x.question,docs),"sources":[{"title":d["title"],"source":d["source"],"score":float(d["score"] or 0)} for d in docs]}
@app.post("/documents")
def document(x:Doc): return {"chunks_created":add_document(x.title,x.text,x.source)}
