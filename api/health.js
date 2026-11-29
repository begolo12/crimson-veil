import { ensureSchema, getSql } from "./_db.js";

export default async function handler(req, res) {
  try {
    await ensureSchema();
    const sql = getSql();
    const rows = await sql`SELECT NOW() AS db_time, version() AS pg_version`;
    return res.status(200).json({
      ok: true,
      service: "crimson-veil-api",
      region: "aws-ap-southeast-1 (Singapore)",
      db_time: rows[0]?.db_time,
      pg_version: rows[0]?.pg_version,
    });
  } catch (err) {
    return res.status(500).json({ ok: false, error: err?.message || "DB error" });
  }
}
