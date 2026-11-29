import { ensureSchema, getBearerUser, getSql } from "./_db.js";

export default async function handler(req, res) {
  try {
    await ensureSchema();
    const sql = getSql();

    if (req.method === "GET") {
      const mode = req.query?.mode === "campaign" ? "campaign" : "endless";
      const limit = Math.min(50, Math.max(1, Number(req.query?.limit || 25)));
      const rows = await sql`
        SELECT id, player_name, mode, realm, hero_id, awakening_tier, kills, level, survived_sec, victory, created_at
        FROM leaderboard_runs
        WHERE mode = ${mode}
        ORDER BY survived_sec DESC, kills DESC
        LIMIT ${limit}
      `;
      return res.status(200).json({ ok: true, mode, entries: rows });
    }

    if (req.method === "POST") {
      const user = getBearerUser(req);
      const body = req.body || {};
      const mode = body.mode === "campaign" ? "campaign" : "endless";
      const realm = Math.min(4, Math.max(0, Number(body.realm || 0)));
      const heroId = Math.min(9, Math.max(0, Number(body.hero_id || 0)));
      const awakeTier = Math.min(3, Math.max(0, Number(body.awakening_tier || 0)));
      const kills = Math.max(0, Math.floor(Number(body.kills || 0)));
      const level = Math.max(1, Math.floor(Number(body.level || 1)));
      const survivedSec = Math.max(0, Number(body.survived_sec || 0));
      const victory = Boolean(body.victory);
      const playerName = user?.username || String(body.player_name || "Guest").slice(0, 24);

      const inserted = await sql`
        INSERT INTO leaderboard_runs (player_id, player_name, mode, realm, hero_id, awakening_tier, kills, level, survived_sec, victory)
        VALUES (${user?.id || null}, ${playerName}, ${mode}, ${realm}, ${heroId}, ${awakeTier}, ${kills}, ${level}, ${survivedSec}, ${victory})
        RETURNING id
      `;
      return res.status(201).json({ ok: true, id: inserted[0]?.id });
    }

    return res.status(405).json({ error: "Method not allowed" });
  } catch (err) {
    return res.status(500).json({ error: err?.message || "Leaderboard error" });
  }
}
