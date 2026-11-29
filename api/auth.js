import { ensureSchema, getSql, hashPasscode, signToken, verifyPasscode } from "./_db.js";

export default async function handler(req, res) {
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed" });
  }
  try {
    await ensureSchema();
    const sql = getSql();
    const { action = "login", username = "", passcode = "" } = req.body || {};
    const uname = String(username).trim();
    const pass = String(passcode);

    if (!/^[a-zA-Z0-9_-]{3,24}$/.test(uname)) {
      return res.status(400).json({ error: "Username must be 3-24 letters, numbers, _ or -" });
    }
    if (pass.length < 4 || pass.length > 32) {
      return res.status(400).json({ error: "Passcode must be 4-32 characters" });
    }

    if (action === "register") {
      const existing = await sql`SELECT id FROM players WHERE LOWER(username) = LOWER(${uname})`;
      if (existing.length > 0) {
        return res.status(409).json({ error: "Username already taken" });
      }
      const { salt, hash } = hashPasscode(pass);
      const inserted = await sql`
        INSERT INTO players (username, pass_hash, salt)
        VALUES (${uname}, ${hash}, ${salt})
        RETURNING id, username
      `;
      const p = inserted[0];
      const token = signToken({ id: p.id, username: p.username });
      return res.status(201).json({ ok: true, token, username: p.username, profile: null });
    }

    const rows = await sql`
      SELECT id, username, pass_hash, salt FROM players WHERE LOWER(username) = LOWER(${uname})
    `;
    if (rows.length === 0) {
      return res.status(401).json({ error: "Account not found" });
    }
    const p = rows[0];
    if (!verifyPasscode(pass, p.salt, p.pass_hash)) {
      return res.status(401).json({ error: "Invalid passcode" });
    }
    const profRows = await sql`SELECT profile_json FROM profiles WHERE player_id = ${p.id}`;
    const token = signToken({ id: p.id, username: p.username });
    return res.status(200).json({
      ok: true,
      token,
      username: p.username,
      profile: profRows[0]?.profile_json || null,
    });
  } catch (err) {
    return res.status(500).json({ error: err?.message || "Auth error" });
  }
}
