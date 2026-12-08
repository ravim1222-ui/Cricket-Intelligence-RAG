from database.db import conn
def players(q):
    with conn() as c: return [dict(r) for r in c.execute("SELECT name FROM players WHERE name ILIKE %s ORDER BY name LIMIT 50",(f"%{q}%",)).fetchall()]
def compare(a,b,fmt=None):
    sql='''SELECT p.name,COUNT(DISTINCT m.match_id) matches,COALESCE(SUM(d.batter_runs),0) runs,
    COUNT(*) FILTER(WHERE d.batter IS NOT NULL AND COALESCE(d.extra_type,'') NOT ILIKE '%wide%' AND COALESCE(d.extra_type,'') NOT ILIKE '%noballs%') balls_faced,
    COUNT(*) FILTER(WHERE d.batter_runs=4) fours,COUNT(*) FILTER(WHERE d.batter_runs=6) sixes,
    COUNT(*) FILTER(WHERE d.is_wicket AND d.bowler=p.name) wickets
    FROM players p LEFT JOIN deliveries d ON d.batter=p.name OR d.bowler=p.name
    LEFT JOIN matches m ON m.match_id=d.match_id
    WHERE p.name IN (%s,%s) AND (%s IS NULL OR m.format ILIKE %s) GROUP BY p.name ORDER BY p.name'''
    with conn() as c: rows=c.execute(sql,(a,b,fmt,fmt)).fetchall()
    result=[]
    for r in rows:
        x=dict(r); x["strike_rate"]=round(100*x["runs"]/x["balls_faced"],2) if x["balls_faced"] else None; result.append(x)
    return result
def matches(limit=50):
    with conn() as c: return [dict(r) for r in c.execute("SELECT match_id,match_date,format,team1,team2,winner,venue FROM matches ORDER BY match_date DESC NULLS LAST LIMIT %s",(limit,)).fetchall()]
def match_detail(mid):
    with conn() as c:
        m=c.execute("SELECT * FROM matches WHERE match_id=%s",(mid,)).fetchone()
        if not m:return None
        inn=c.execute("SELECT innings_no,batting_team,SUM(total_runs) runs,COUNT(*) FILTER(WHERE is_wicket) wickets FROM deliveries WHERE match_id=%s GROUP BY innings_no,batting_team ORDER BY innings_no",(mid,)).fetchall()
        bat=c.execute("SELECT batter player,SUM(batter_runs) runs,COUNT(*) FILTER(WHERE COALESCE(extra_type,'') NOT ILIKE '%wide%' AND COALESCE(extra_type,'') NOT ILIKE '%noballs%') balls FROM deliveries WHERE match_id=%s GROUP BY batter ORDER BY runs DESC",(mid,)).fetchall()
        bowl=c.execute("SELECT bowler player,COUNT(*) FILTER(WHERE is_wicket AND COALESCE(wicket_kind,'') NOT IN ('run out','retired hurt','obstructing the field','retired out')) wickets,SUM(total_runs) conceded FROM deliveries WHERE match_id=%s GROUP BY bowler ORDER BY wickets DESC",(mid,)).fetchall()
    return {"match":dict(m),"innings":[dict(x) for x in inn],"batting":[dict(x) for x in bat],"bowling":[dict(x) for x in bowl]}
def team_summary(team):
    with conn() as c:
        return dict(c.execute("SELECT COUNT(*) matches,COUNT(*) FILTER(WHERE winner=%s) wins,COUNT(*) FILTER(WHERE winner IS NOT NULL AND winner<>%s) losses FROM matches WHERE team1=%s OR team2=%s",(team,team,team,team)).fetchone())
