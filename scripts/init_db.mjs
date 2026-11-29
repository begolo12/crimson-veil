import fs from "node:fs";
import path from "node:path";

const envPath = path.resolve(".env.local");
if (fs.existsSync(envPath)) {
  for (const line of fs.readFileSync(envPath, "utf8").split(/\r?\n/)) {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m) process.env[m[1]] = m[2].trim();
  }
}

const { ensureSchema, getSql } = await import("../api/_db.js");
await ensureSchema();
const sql = getSql();
const res = await sql`SELECT NOW() AS db_time, current_database() AS db_name`;
console.log("NEON_SG_SCHEMA_READY:", JSON.stringify(res[0]));
