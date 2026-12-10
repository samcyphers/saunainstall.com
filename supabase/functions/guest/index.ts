import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

// Projects listed with only an email (no account). Called from /list-project in the browser.
// Actions:
//   list     – save a project + contact (status 'unconfirmed') and email a confirm link
//   view     – open the emailed link: confirms the email (project goes live) and returns the project and its proposals
//   decline  – decline a proposal from the link
//   register – create the homeowner's account (to hire) from the link; takes over every confirmed guest listing with that email
//   links    – email the project link(s) again
// The secret link token is never sent to the browser that lists the project; only the emailed link carries it.
const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const FN = Deno.env.get("SUPABASE_URL")! + "/functions/v1/notify";
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: { ...cors, "Content-Type": "application/json" } });
class UserError extends Error {}
const fail = (m: string): never => { throw new UserError(m); };

const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const PURCHASED = ["here", "on_the_way", "not_yet"];
const str = (v: unknown, max = 200) => (typeof v === "string" ? v.trim().slice(0, max) : "") || null;

let notifySecret = "";
async function notify(body: Record<string, unknown>) {
  if (!notifySecret) {
    const { data } = await admin.rpc("get_app_secret", { secret_name: "notify_secret" });
    notifySecret = String(data || "");
  }
  const r = await fetch(FN, { method: "POST", headers: { "Content-Type": "application/json", "x-notify-secret": notifySecret }, body: JSON.stringify(body) });
  if (!r.ok) console.error("notify", body.type, r.status, await r.text());
  return r.ok;
}

async function sha(s: string) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return Array.from(new Uint8Array(d)).map((b) => b.toString(16).padStart(2, "0")).join("");
}
function token() {
  const b = crypto.getRandomValues(new Uint8Array(24));
  return Array.from(b).map((x) => x.toString(16).padStart(2, "0")).join("");
}

async function byToken(t: unknown) {
  if (typeof t !== "string" || !/^[0-9a-f]{48}$/.test(t)) fail("This link isn't valid. Ask us to email you a new one.");
  const { data: g } = await admin.from("guest_listings").select("*").eq("token", t).maybeSingle();
  if (!g) fail("This link isn't valid. Ask us to email you a new one.");
  const { data: p } = await admin.from("projects").select("*").eq("id", g.project_id).single();
  if (!p) fail("This project was removed.");
  return { g, p };
}

async function list(b: any, req: Request) {
  const email = String(b.email || "").trim().toLowerCase();
  if (!EMAIL.test(email) || email.length > 200) fail("Enter a valid email address.");
  const first = str(b.first, 60);
  if (!first) fail("Enter your first name.");
  const phone = str(b.phone, 30);
  if (phone && phone.replace(/\D/g, "").length < 10) fail("Enter a 10-digit phone number, or leave it blank.");
  const f = b.project || {};
  const zip = String(f.pzip || "").trim();
  if (!/^\d{5}$/.test(zip)) fail("Enter a valid 5-digit ZIP.");
  const city = str(f.city, 80);
  if (!city) fail("Enter your city.");
  const purchased = PURCHASED.includes(f.purchased) ? f.purchased : null;
  const date = typeof f.date === "string" && /^\d{4}-\d{2}-\d{2}$/.test(f.date) ? f.date : null;

  // Limits: 5 listings per email and 10 per network address per day
  const since = new Date(Date.now() - 86400000).toISOString();
  const ip = (req.headers.get("x-forwarded-for") || "").split(",")[0].trim();
  const ipHash = ip ? (await sha("si-guest:" + ip)).slice(0, 32) : null;
  const { count: byEmail } = await admin.from("guest_listings").select("project_id", { count: "exact", head: true }).eq("email", email).gte("created_at", since);
  if ((byEmail || 0) >= 5) fail("You've listed several projects today. Check your email for the links, or call us.");
  if (ipHash) {
    const { count: byIp } = await admin.from("guest_listings").select("project_id", { count: "exact", head: true }).eq("ip_hash", ipHash).gte("created_at", since);
    if ((byIp || 0) >= 10) fail("Too many listings from this connection today. Please call us.");
  }

  const { data: p, error } = await admin.from("projects").insert({
    owner_id: null, status: "unconfirmed",
    sauna_type: str(f.type, 80), brand: str(f.make, 120), model: str(f.model, 200), capacity: str(f.seats, 40),
    power: str(f.power, 120), needs_electrician: !!f.elec, install_date: date, notes: str(f.notes, 2000),
    city, zip, sauna_purchased: purchased,
  }).select("id").single();
  if (error || !p) { console.error("insert project", error); fail("We couldn't save your project. Please try again."); }
  const { error: e2 } = await admin.from("guest_listings").insert({
    project_id: p!.id, email, first_name: first, last_name: str(b.last, 60), phone, token: token(), ip_hash: ipHash, last_link_sent_at: new Date().toISOString(),
  });
  if (e2) { console.error("insert guest", e2); await admin.from("projects").delete().eq("id", p!.id); fail("We couldn't save your project. Please try again."); }
  const sent = await notify({ type: "guest_confirm", project_id: p!.id });
  return { ok: true, sent, email };
}

async function view(b: any) {
  const { g, p } = await byToken(b.token);
  if (p.owner_id) return { claimed: true, email: g.email };
  if (p.status === "unconfirmed") {
    await admin.from("projects").update({ status: "open" }).eq("id", p.id).eq("status", "unconfirmed");
    p.status = "open";
  }
  if (!g.confirmed_at) await admin.from("guest_listings").update({ confirmed_at: new Date().toISOString() }).eq("project_id", p.id);
  const { data: bids } = await admin.from("bids")
    .select("id,amount,start_date,note,status,created_at,contractor_id,contractor:contractors(business_name,city,state)")
    .eq("project_id", p.id).neq("status", "withdrawn").order("created_at", { ascending: true });
  const ids = (bids || []).map((x: any) => x.contractor_id);
  let reviews: any[] = [], badges: any[] = [];
  if (ids.length) {
    reviews = (await admin.from("reviews").select("contractor_id,rating").in("contractor_id", ids)).data || [];
    badges = (await admin.rpc("contractor_badges", { p_ids: ids })).data || [];
  }
  return { project: p, bids: bids || [], reviews, badges, guest: { email: g.email, first: g.first_name || "", last: g.last_name || "", phone: g.phone || "" } };
}

async function decline(b: any) {
  const { p } = await byToken(b.token);
  if (p.owner_id) fail("This project is in your account now. Log in to manage it.");
  const { data, error } = await admin.from("bids").update({ status: "declined" })
    .eq("id", String(b.bid_id || "")).eq("project_id", p.id).eq("status", "pending").select("id");
  if (error || !data || !data.length) fail("That proposal was already decided.");
  return { ok: true };
}

async function register(b: any) {
  const { g, p } = await byToken(b.token);
  if (p.owner_id) return { exists: true, email: g.email };
  const pass = typeof b.password === "string" ? b.password : "";
  if (pass.length < 8 || pass.length > 72) fail("Use at least 8 characters for your password.");
  const first = str(b.first, 60), last = str(b.last, 60), phone = str(b.phone, 30);
  if (!first || !last) fail("Enter your first and last name.");
  if (!phone || phone.replace(/\D/g, "").length < 10) fail("Enter a 10-digit phone number so your installer can reach you.");
  // The emailed link proves the email, so the account starts confirmed
  const { data: u, error } = await admin.auth.admin.createUser({
    email: g.email, password: pass, email_confirm: true,
    user_metadata: { role: "owner", first_name: first, last_name: last, phone, zip: p.zip },
  });
  if (error || !u?.user) {
    if (/already|registered|exists/i.test(String(error?.message))) return { exists: true, email: g.email };
    console.error("createUser", error);
    fail("We couldn't create your account. Please try again.");
  }
  // Take over every confirmed guest listing made with this email
  const { data: mine } = await admin.from("guest_listings").select("project_id").eq("email", g.email).not("confirmed_at", "is", null);
  const ids = (mine || []).map((r: any) => r.project_id);
  if (ids.length) await admin.from("projects").update({ owner_id: u!.user.id }).in("id", ids).is("owner_id", null);
  return { ok: true, email: g.email };
}

async function links(b: any) {
  const email = String(b.email || "").trim().toLowerCase();
  if (!EMAIL.test(email)) fail("Enter a valid email address.");
  // At most one email per 10 minutes per address. Same answer whether or not we found anything.
  const cutoff = new Date(Date.now() - 600000).toISOString();
  const { data: rows } = await admin.from("guest_listings").select("project_id,last_link_sent_at").eq("email", email);
  if (rows && rows.length && !rows.some((r: any) => r.last_link_sent_at && r.last_link_sent_at > cutoff)) {
    await admin.from("guest_listings").update({ last_link_sent_at: new Date().toISOString() }).eq("email", email);
    await notify({ type: "guest_links", email });
  }
  return { ok: true };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);
  try {
    const b = await req.json().catch(() => ({}));
    switch (b.action) {
      case "list": return json(await list(b, req));
      case "view": return json(await view(b));
      case "decline": return json(await decline(b));
      case "register": return json(await register(b));
      case "links": return json(await links(b));
      default: return json({ error: "Unknown action" }, 400);
    }
  } catch (e) {
    if (e instanceof UserError) return json({ error: e.message }, 400);
    console.error("guest failed", e);
    return json({ error: "Something went wrong. Please try again." }, 500);
  }
});
