CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS matches(
 match_id TEXT PRIMARY KEY, source_file TEXT, format TEXT, competition TEXT, season TEXT,
 match_date DATE, venue TEXT, city TEXT, team1 TEXT, team2 TEXT, winner TEXT,
 outcome JSONB DEFAULT '{}'::jsonb, raw_info JSONB DEFAULT '{}'::jsonb);
CREATE TABLE IF NOT EXISTS players(name TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS deliveries(
 id BIGSERIAL PRIMARY KEY, match_id TEXT REFERENCES matches ON DELETE CASCADE,
 innings_no INT, over_no INT, ball_no INT, batting_team TEXT, bowling_team TEXT,
 batter TEXT, bowler TEXT, non_striker TEXT, batter_runs INT DEFAULT 0,
 extras_runs INT DEFAULT 0, total_runs INT DEFAULT 0, extra_type TEXT,
 is_wicket BOOLEAN DEFAULT FALSE, wicket_kind TEXT, player_out TEXT);
CREATE INDEX IF NOT EXISTS delivery_batter_idx ON deliveries(batter);
CREATE INDEX IF NOT EXISTS delivery_bowler_idx ON deliveries(bowler);
CREATE TABLE IF NOT EXISTS documents(
 id BIGSERIAL PRIMARY KEY, title TEXT, source TEXT, content TEXT,
 metadata JSONB DEFAULT '{}'::jsonb, embedding vector(1536));
