import { ensureSchema, getBearerUser, getSql } from "./_db.js";

export default async function handler(req, res) {
  try {
    const user = getBearerUser(req);
    if (!user) {
      return res.status(401).json({ error: "Unauthorized" });
    }
    await ensureSchema();
    const sql = getSql();

    if (req.method === "GET") {
      const rows = await sql`SELECT profile_json, updated_at FROM profiles WHERE player_id = ${user.id}`;
      return res.status(200).json({
        ok: true,
        username: user.username,
        profile: rows[0]?.profile_json || null,
        updated_at: rows[0]?.updated_at || null,
      });
    }

    if (req.method === "PUT") {
      const prof = req.body?.profile;
      if (!prof || typeof prof !== "object") {
        return res.status(400).json({ error: "Missing profile JSON" });
      }
      const totalKills = Number(prof.total_kills || 0);
      const chaptersCleared = Array.isArray(prof.chapters_cleared)
        ? prof.chapters_cleared.filter(Boolean).length
        : 0;
      await sql`
        INSERT INTO profiles (player_id, profile_json, total_kills, chapters_cleared, updated_at)
        VALUES (${user.id}, ${JSON.stringify(prof)}::jsonb, ${totalKills}, ${chaptersCleared}, NOW())
        ON CONFLICT (player_id) DO UPDATE SET
          profile_json = EXCLUDED.profile_json,
          total_kills = EXCLUDED.total_kills,
          chapters_cleared = EXCLUDED.chapters_cleared,
          updated_at = NOW()
      `;
      return res.status(200).json({ ok: true, synced: true });
    }

    return res.status(405).json({ error: "Method not allowed" });
  } catch (err) {
    return res.status(500).json({ error: err?.message || "Profile error" });
  }
}
