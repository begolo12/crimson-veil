import crypto from "node:crypto";
import { neon } from "@neondatabase/serverless";

let _sql = null;
let _schemaReady = false;

export function getSql() {
  if (!_sql) {
    const url = (process.env.DATABASE_URL || "").replace(/^\uFEFF/, "").trim();
    if (!url) throw new Error("DATABASE_URL is not configured");
    _sql = neon(url);
  }
  return _sql;
}

export async function ensureSchema() {
  if (_schemaReady) return;
  const sql = getSql();
  await sql`
    CREATE TABLE IF NOT EXISTS players (
      id SERIAL PRIMARY KEY,
      username TEXT UNIQUE NOT NULL,
      pass_hash TEXT NOT NULL,
      salt TEXT NOT NULL,
      created_at TIMESTAMPTZ DEFAULT NOW()
    )
  `;
  await sql`
    CREATE TABLE IF NOT EXISTS profiles (
      player_id INT PRIMARY KEY REFERENCES players(id) ON DELETE CASCADE,
      profile_json JSONB NOT NULL,
      total_kills BIGINT DEFAULT 0,
      chapters_cleared INT DEFAULT 0,
      updated_at TIMESTAMPTZ DEFAULT NOW()
    )
  `;
  await sql`
    CREATE TABLE IF NOT EXISTS leaderboard_runs (
      id SERIAL PRIMARY KEY,
      player_id INT REFERENCES players(id) ON DELETE SET NULL,
      player_name TEXT NOT NULL,
      mode TEXT NOT NULL,
      realm INT NOT NULL,
      hero_id INT NOT NULL,
      awakening_tier INT NOT NULL,
      kills INT NOT NULL,
      level INT NOT NULL,
      survived_sec REAL NOT NULL,
      victory BOOLEAN NOT NULL DEFAULT FALSE,
      created_at TIMESTAMPTZ DEFAULT NOW()
    )
  `;
  await sql`
    CREATE INDEX IF NOT EXISTS idx_lb_mode_score
    ON leaderboard_runs (mode, survived_sec DESC, kills DESC)
  `;
  _schemaReady = true;
}

function getSecret() {
  return process.env.SESSION_SECRET || "crimson-veil-default-dev-secret-change-in-prod";
}

export function hashPasscode(passcode, salt = crypto.randomBytes(16).toString("hex")) {
  const hash = crypto.scryptSync(passcode, salt, 32).toString("hex");
  return { salt, hash };
}

export function verifyPasscode(passcode, salt, expectedHash) {
  const hash = crypto.scryptSync(passcode, salt, 32).toString("hex");
  return crypto.timingSafeEqual(Buffer.from(hash, "hex"), Buffer.from(expectedHash, "hex"));
}

export function signToken(payload) {
  const data = Buffer.from(JSON.stringify(payload)).toString("base64url");
  const sig = crypto.createHmac("sha256", getSecret()).update(data).digest("base64url");
  return `${data}.${sig}`;
}

export function verifyToken(token) {
  if (!token || typeof token !== "string" || !token.includes(".")) return null;
  const [data, sig] = token.split(".");
  const expected = crypto.createHmac("sha256", getSecret()).update(data).digest("base64url");
  if (sig.length !== expected.length) return null;
  if (!crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return null;
  try {
    return JSON.parse(Buffer.from(data, "base64url").toString("utf8"));
  } catch {
    return null;
  }
}

export function getBearerUser(req) {
  const auth = req.headers?.authorization || "";
  if (!auth.startsWith("Bearer ")) return null;
  return verifyToken(auth.slice(7).trim());
}
