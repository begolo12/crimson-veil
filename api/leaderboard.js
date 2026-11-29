import { checkRateLimit, ensureSchema, getBearerUser, getClientIp, getSql, setNoStore } from "./_db.js";

const SAFE_NAME_RE = /^[a-zA-Z0-9 _-]{1,24}$/;

export default async function handler(req, res) {
  try {
    await ensureSchema();
    const sql = getSql();

    if (req.method === "GET") {
      res.setHeader("Cache-Control", "public, max-age=15, stale-while-revalidate=30");
      const mode = req.query?.mode === "campaign" ? "campaign" : "endless";
      const limit = Math.min(50, Math.max(1, Math.floor(Number(req.query?.limit || 25))));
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
      setNoStore(res);
      const ip = getClientIp(req);
      const allowed = await checkRateLimit(`lb:${ip}`, 20, 900);
      if (!allowed) {
        return res.status(429).json({ error: "Too many submissions. Please try again later." });
      }

      const user = getBearerUser(req);
      const body = req.body || {};
      const mode = body.mode === "campaign" ? "campaign" : "endless";
      const realm = Math.floor(Number(body.realm ?? 0));
      const heroId = Math.floor(Number(body.hero_id ?? 0));
      const awakeTier = Math.floor(Number(body.awakening_tier ?? 0));
      const kills = Math.floor(Number(body.kills ?? 0));
      const level = Math.floor(Number(body.level ?? 1));
      const survivedSec = Number(body.survived_sec ?? 0);
      const victory = Boolean(body.victory);

      if (
        !Number.isFinite(survivedSec) || survivedSec < 0 || survivedSec > 86400 ||
        !Number.isFinite(kills) || kills < 0 || kills > 500000 ||
        !Number.isFinite(level) || level < 1 || level > 999 ||
        realm < 0 || realm > 4 || heroId < 0 || heroId > 9 || awakeTier < 0 || awakeTier > 3
      ) {
        return res.status(400).json({ error: "Invalid run statistics" });
      }

      const rawName = user?.username || String(body.player_name || "Guest").trim();
      if (!SAFE_NAME_RE.test(rawName)) {
        return res.status(400).json({ error: "Invalid player name" });
      }

      const inserted = await sql`
        INSERT INTO leaderboard_runs (player_id, player_name, mode, realm, hero_id, awakening_tier, kills, level, survived_sec, victory)
        VALUES (${user?.id || null}, ${rawName}, ${mode}, ${realm}, ${heroId}, ${awakeTier}, ${kills}, ${level}, ${survivedSec}, ${victory})
        RETURNING id
      `;
      return res.status(201).json({ ok: true, id: inserted[0]?.id });
    }

    return res.status(405).json({ error: "Method not allowed" });
  } catch (err) {
    console.error("Leaderboard error:", err);
    return res.status(500).json({ error: "Internal server error" });
  }
}
