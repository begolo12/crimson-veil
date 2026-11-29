(function () {
  "use strict";

  const STORAGE_KEY = "crimson_veil_save_v1";
  const TOKEN_KEY = "crimson_veil_token_v1";
  const USER_KEY = "crimson_veil_user_v1";

  let cachedSaveBytes = new Uint8Array(0);
  let syncTimer = null;

  function setStatus(text, ok) {
    const el = document.getElementById("cv-sync-status");
    if (!el) return;
    el.textContent = text;
    el.style.color = ok ? "#6ee7b7" : "#fbbf24";
  }

  function refreshCachedBytes() {
    const raw = localStorage.getItem(STORAGE_KEY) || "";
    cachedSaveBytes = new TextEncoder().encode(raw);
  }
  refreshCachedBytes();

  async function pushProfileToCloud(jsonStr) {
    const token = localStorage.getItem(TOKEN_KEY);
    if (!token) {
      setStatus("Local Save (Sign in for Cloud Sync)", false);
      return;
    }
    setStatus("Syncing to Neon SG...", false);
    try {
      const profile = JSON.parse(jsonStr);
      const res = await fetch("/api/profile", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: "Bearer " + token,
        },
        body: JSON.stringify({ profile }),
      });
      if (res.ok) {
        setStatus("Cloud Synced · Neon SG", true);
      } else {
        setStatus("Cloud Sync Warning", false);
      }
    } catch {
      setStatus("Offline · Saved Locally", false);
    }
  }

  async function submitRunToCloud(mode, realm, heroId, awakeTier, kills, level, survivedSec, victory) {
    const token = localStorage.getItem(TOKEN_KEY);
    const username = localStorage.getItem(USER_KEY) || "Guest";
    try {
      const headers = { "Content-Type": "application/json" };
      if (token) headers.Authorization = "Bearer " + token;
      await fetch("/api/leaderboard", {
        method: "POST",
        headers,
        body: JSON.stringify({
          mode,
          realm,
          hero_id: heroId,
          awakening_tier: awakeTier,
          kills,
          level,
          survived_sec: survivedSec,
          victory: Boolean(victory),
          player_name: username,
        }),
      });
      if (typeof window.cvRefreshLeaderboard === "function") {
        window.cvRefreshLeaderboard();
      }
    } catch (e) {
      console.warn("Leaderboard submit failed:", e);
    }
  }

  miniquad_add_plugin({
    name: "crimson_veil_cloud",
    version: 1,
    register_plugin: function (importObject) {
      importObject.env.cv_load_profile_len = function () {
        refreshCachedBytes();
        return cachedSaveBytes.length;
      };
      importObject.env.cv_load_profile_copy = function (ptr, maxLen) {
        const n = Math.min(cachedSaveBytes.length, maxLen);
        const dest = new Uint8Array(wasm_memory.buffer, ptr, n);
        dest.set(cachedSaveBytes.subarray(0, n));
        return n;
      };
      importObject.env.cv_save_profile_json = function (ptr, len) {
        const jsonStr = UTF8ToString(ptr, len);
        localStorage.setItem(STORAGE_KEY, jsonStr);
        cachedSaveBytes = new TextEncoder().encode(jsonStr);
        clearTimeout(syncTimer);
        syncTimer = setTimeout(() => pushProfileToCloud(jsonStr), 350);
      };
      importObject.env.cv_submit_run = function (
        modePtr, modeLen, realm, heroId, awakeTier, kills, level, survivedSec, victory
      ) {
        const mode = UTF8ToString(modePtr, modeLen);
        submitRunToCloud(mode, realm, heroId, awakeTier, kills, level, survivedSec, victory);
      };
    },
  });

  window.cvCloudBridge = {
    STORAGE_KEY,
    TOKEN_KEY,
    USER_KEY,
    setStatus,
    refreshCachedBytes,
  };
})();
