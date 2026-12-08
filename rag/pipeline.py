import os,json,re
from dotenv import load_dotenv
from database.db import conn
load_dotenv()
def chunks(s,n=900,overlap=100):
    s=re.sub(r"\\s+"," ",s).strip(); out=[]; i=0
    while i<len(s):
        out.append(s[i:i+n])
        if i+n>=len(s): break
        i+=n-overlap
    return out
def embed(texts):
    if not os.getenv("OPENAI_API_KEY"): return None
    from openai import OpenAI
    r=OpenAI().embeddings.create(model=os.getenv("OPENAI_EMBEDDING_MODEL","text-embedding-3-small"),input=texts)
    return [x.embedding for x in r.data]
def add_document(title,text,source="manual"):
    parts=chunks(text); vectors=embed(parts)
    with conn() as c:
        for i,p in enumerate(parts):
            c.execute("INSERT INTO documents(title,source,content,embedding) VALUES(%s,%s,%s,%s)",
              (title,source,p,vectors[i] if vectors else None))
        c.commit()
    return len(parts)
def retrieve(q,k=5):
    v=embed([q])
    with conn() as c:
        if v:
            rows=c.execute("SELECT title,source,content,1-(embedding <=> %s::vector) score FROM documents WHERE embedding IS NOT NULL ORDER BY embedding <=> %s::vector LIMIT %s",(v[0],v[0],k)).fetchall()
        else:
            rows=c.execute("SELECT title,source,content,ts_rank(to_tsvector('english',content),plainto_tsquery('english',%s)) score FROM documents WHERE to_tsvector('english',content) @@ plainto_tsquery('english',%s) ORDER BY score DESC LIMIT %s",(q,q,k)).fetchall()
    return [dict(x) for x in rows]
def answer(q,docs):
    if os.getenv("OPENAI_API_KEY") and docs:
        from openai import OpenAI
        context="\\n".join(f"[{i+1}] {d['title']}: {d['content']}" for i,d in enumerate(docs))
        r=OpenAI().chat.completions.create(model=os.getenv("OPENAI_CHAT_MODEL","gpt-4o-mini"),temperature=.2,
          messages=[{"role":"system","content":"Answer as a cricket analyst using only provided context. Do not invent facts. Cite sources [1], [2]. Say when evidence is insufficient."},
          {"role":"user","content":q+"\\n\\n"+context}])
        return r.choices[0].message.content
    return "\\n\\n".join(f"[{i+1}] {d['title']}: {d['content']}" for i,d in enumerate(docs)) or "No matching knowledge documents. Add a match report or player profile in the Knowledge tab."
