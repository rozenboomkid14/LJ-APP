// The one thing Vanderbeek can see from L&J: van number, when it goes out and when it comes back.
// Vanderbeek's app calls this with its own employee's sign-in. We check that sign-in with
// Vanderbeek's project, and answer only for an active Vanderbeek employee. Nothing else
// (customers, drivers, destinations, notes, money) is ever sent.
import { createClient } from "npm:@supabase/supabase-js@2.120.0";

// Vanderbeek's project address and publishable key. Both are already public (they're in the
// Vanderbeek app); they only let us ask Vanderbeek who a sign-in belongs to.
const VB_URL = "https://spafeayjscsmfyqcctrh.supabase.co";
const VB_KEY = "sb_publishable_pIBj6y3wzzD2lJ_8KnbXvA_pZh0xfUJ";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

const lj = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false, autoRefreshToken: false },
});

async function vanderbeekEmployee(token: string): Promise<boolean> {
  const h = { apikey: VB_KEY, Authorization: `Bearer ${token}` };
  const u = await fetch(`${VB_URL}/auth/v1/user`, { headers: h });
  if (!u.ok) return false;
  const user = await u.json();
  if (!user?.id) return false;
  const p = await fetch(`${VB_URL}/rest/v1/profiles?select=active&id=eq.${encodeURIComponent(user.id)}`, { headers: h });
  if (!p.ok) return false;
  const rows = await p.json();
  return Array.isArray(rows) && rows[0]?.active === true;
}

const isDate = (s: unknown) => typeof s === "string" && /^\d{4}-\d{2}-\d{2}$/.test(s);

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  try {
    const token = (req.headers.get("Authorization") ?? "").replace(/^Bearer\s+/i, "");
    if (!token || !(await vanderbeekEmployee(token))) return json({ error: "Not signed in to Vanderbeek" }, 401);

    const body = await req.json().catch(() => ({}));
    const from = isDate(body.from) ? body.from : null;
    const to = isDate(body.to) ? body.to : null;
    if (!from || !to || to < from) return json({ error: "Give from and to dates (YYYY-MM-DD)" }, 400);
    const days = (Date.parse(to) - Date.parse(from)) / 864e5;
    if (days > 62) return json({ error: "Ask for two months at most" }, 400);

    // A day boundary in Iowa time either side, so trips that touch the range are included.
    const start = new Date(Date.parse(`${from}T00:00:00Z`) - 864e5).toISOString();
    const end = new Date(Date.parse(`${to}T00:00:00Z`) + 2 * 864e5).toISOString();
    const { data, error } = await lj.from("van_trips")
      .select("out_at, back_at, vans!inner(van_number, kind)")
      .eq("vans.kind", "van") // vans only; trailers and trucks aren't shared
      .lt("out_at", end).gt("back_at", start)
      .order("out_at");
    if (error) throw error;
    const trips = (data ?? []).map((t: any) => ({ van: t.vans.van_number, out: t.out_at, back: t.back_at }));
    return json({ trips });
  } catch (e) {
    console.error(e);
    return json({ error: "L&J schedule isn't available right now" }, 500);
  }
});
