import { ensureSchema, getSql, setNoStore } from "./_db.js";

export default async function handler(req, res) {
  setNoStore(res);
  if (req.method !== "GET" && req.method !== "HEAD") {
    return res.status(405).json({ ok: false, error: "Method not allowed" });
  }
  try {
    await ensureSchema();
    const sql = getSql();
    const rows = await sql`SELECT NOW() AS db_time`;
    return res.status(200).json({
      ok: true,
      service: "crimson-veil-api",
      region: "aws-ap-southeast-1 (Singapore)",
      db_time: rows[0]?.db_time,
    });
  } catch (err) {
    console.error("Health check error:", err);
    return res.status(503).json({ ok: false, error: "Service unavailable" });
  }
}
