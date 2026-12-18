// Dispara el workflow update-status de GitHub Actions desde un Cron Trigger de Cloudflare.
async function dispatch(env) {
  const url = `https://api.github.com/repos/${env.GH_OWNER}/${env.GH_REPO}/actions/workflows/${env.GH_WORKFLOW}/dispatches`;
  const res = await fetch(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GH_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "ez365-status-trigger",
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ ref: env.GH_REF }),
  });
  if (res.status !== 204) {
    throw new Error(`GitHub dispatch failed: ${res.status} ${await res.text()}`);
  }
  return res.status;
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(dispatch(env));
  },
  // Prueba manual opcional: GET /?key=<MANUAL_KEY> (secreto propio, opcional).
  async fetch(request, env) {
    const key = new URL(request.url).searchParams.get("key");
    if (!env.MANUAL_KEY || key !== env.MANUAL_KEY) {
      return new Response("ez365-status-trigger OK", { status: 200 });
    }
    try {
      await dispatch(env);
      return new Response("dispatched", { status: 200 });
    } catch (e) {
      return new Response(String(e), { status: 500 });
    }
  },
};
