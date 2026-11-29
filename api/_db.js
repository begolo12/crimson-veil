import crypto from "node:crypto";
import { neon } from "@neondatabase/serverless";

let _sql = null;
let _schemaReady = false;

export const DUMMY_SALT = "00112233445566778899aabbccddeeff";
export const DUMMY_HASH = crypto.scryptSync("dummy-timing-pad", DUMMY_SALT, 32).toString("hex");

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
  await sql`
    CREATE TABLE IF NOT EXISTS rate_limits (
      k TEXT PRIMARY KEY,
      count INT NOT NULL,
      reset_at TIMESTAMPTZ NOT NULL
    )
  `;
  _schemaReady = true;
}

function getSecret() {
  const s = (process.env.SESSION_SECRET || "").replace(/^\uFEFF/, "").trim();
  if (s.length < 32) {
    throw new Error("SESSION_SECRET must be configured (>= 32 chars)");
  }
  return s;
}

export function setNoStore(res) {
  res.setHeader("Cache-Control", "no-store, max-age=0");
}

export function getClientIp(req) {
  const xff = req.headers?.["x-forwarded-for"];
  if (typeof xff === "string" && xff.length > 0) {
    return xff.split(",")[0].trim().slice(0, 64);
  }
  return (req.socket?.remoteAddress || "unknown").slice(0, 64);
}

export async function checkRateLimit(key, maxHits, windowSec) {
  const sql = getSql();
  const rows = await sql`
    INSERT INTO rate_limits (k, count, reset_at)
    VALUES (${key}, 1, NOW() + (${windowSec} * INTERVAL '1 second'))
    ON CONFLICT (k) DO UPDATE SET
      count = CASE WHEN rate_limits.reset_at < NOW() THEN 1 ELSE rate_limits.count + 1 END,
      reset_at = CASE WHEN rate_limits.reset_at < NOW() THEN NOW() + (${windowSec} * INTERVAL '1 second') ELSE rate_limits.reset_at END
    RETURNING count
  `;
  return (rows[0]?.count || 1) <= maxHits;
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
  const now = Math.floor(Date.now() / 1000);
  const full = { ...payload, iat: now, exp: now + 30 * 24 * 3600 };
  const data = Buffer.from(JSON.stringify(full)).toString("base64url");
  const sig = crypto.createHmac("sha256", getSecret()).update(data).digest("base64url");
  return `${data}.${sig}`;
}

export function verifyToken(token) {
  if (!token || typeof token !== "string" || !token.includes(".")) return null;
  const parts = token.split(".");
  if (parts.length !== 2) return null;
  const [data, sig] = parts;
  let secret;
  try {
    secret = getSecret();
  } catch {
    return null;
  }
  const expected = crypto.createHmac("sha256", secret).update(data).digest("base64url");
  if (sig.length !== expected.length) return null;
  if (!crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return null;
  try {
    const parsed = JSON.parse(Buffer.from(data, "base64url").toString("utf8"));
    const now = Math.floor(Date.now() / 1000);
    if (!parsed.exp || now > parsed.exp) return null;
    return parsed;
  } catch {
    return null;
  }
}

export function getBearerUser(req) {
  const auth = req.headers?.authorization || "";
  if (!auth.startsWith("Bearer ")) return null;
  return verifyToken(auth.slice(7).trim());
}
