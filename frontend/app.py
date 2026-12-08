import streamlit as st,requests,pandas as pd,plotly.express as px
API="http://127.0.0.1:8000"
st.set_page_config(page_title="Cricket Intelligence",page_icon="🏏",layout="wide")
st.title("🏏 Cricket Intelligence")
st.caption("RAG-powered cricket knowledge and structured match analytics")
def get(path,params=None):
 r=requests.get(API+path,params=params,timeout=30);r.raise_for_status();return r.json()
def post(path,data):
 r=requests.post(API+path,json=data,timeout=90);r.raise_for_status();return r.json()
a,b,c,d=st.tabs(["Cricket AI","Player comparison","Match analysis","Team analytics"])
with a:
 q=st.text_area("Ask a cricket question")
 k=st.slider("Retrieved chunks",1,10,5)
 if st.button("Ask AI"):
  try:
   x=post("/ask",{"question":q,"top_k":k});st.markdown(x["answer"]);st.json(x["sources"])
  except Exception as e:st.error(str(e))
with b:
 x,y=st.columns(2);p1=x.text_input("Player 1");p2=y.text_input("Player 2")
 fmt=st.selectbox("Format",["All","Test","ODI","T20","T20I"])
 if st.button("Compare"):
  try:
   z=post("/players/compare",{"player1":p1,"player2":p2,"format":None if fmt=="All" else fmt})
   df=pd.DataFrame(z["players"]);st.dataframe(df,use_container_width=True)
   if not df.empty:st.plotly_chart(px.bar(df,x="name",y="runs",title="Runs comparison"),use_container_width=True)
   st.caption(z["note"])
  except Exception as e:st.error(str(e))
with c:
 try:
  ms=get("/matches")
  if ms:
   labels={f"{m['match_date']} | {m['team1']} vs {m['team2']} ({m['format']})":m["match_id"] for m in ms}
   label=st.selectbox("Match",list(labels))
   if st.button("Analyze match"):
    z=get("/matches/"+labels[label]);st.write(z["match"]["venue"],"Winner:",z["match"]["winner"])
    st.subheader("Innings");st.dataframe(pd.DataFrame(z["innings"]),use_container_width=True)
    l,r=st.columns(2);l.write("Batting");l.dataframe(pd.DataFrame(z["batting"]));r.write("Bowling");r.dataframe(pd.DataFrame(z["bowling"]))
  else:st.info("No match data. Run the ingestion command.")
 except Exception as e:st.warning(str(e))
with d:
 team=st.text_input("Exact team name")
 if st.button("Team summary"):
  try:
   z=get("/teams/"+requests.utils.quote(team,safe="")+"/summary")
   x,y,w=st.columns(3);x.metric("Matches",z["matches"]);y.metric("Wins",z["wins"]);w.metric("Losses",z["losses"])
  except Exception as e:st.error(str(e))
st.divider();st.subheader("Add RAG knowledge")
title=st.text_input("Document title");source=st.text_input("Source label",value="manual");body=st.text_area("Paste match report, player profile or analysis")
if st.button("Index knowledge"):
 try:st.success(post("/documents",{"title":title,"text":body,"source":source}))
 except Exception as e:st.error(str(e))
