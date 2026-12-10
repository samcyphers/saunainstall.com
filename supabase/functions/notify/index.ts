import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

// Sends marketplace emails via Resend. Called by database triggers / other functions (shared secret header), never by browsers.
const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const SITE = "https://saunainstall.com";
const FROM = "saunainstall <notifications@saunainstall.com>";
const SUPPORT = "info@saunainstall.com";

const cache: Record<string, string> = {};
async function secret(name: string) {
  if (cache[name]) return cache[name];
  const { data, error } = await admin.rpc("get_app_secret", { secret_name: name });
  if (error || !data) throw new Error("missing secret " + name);
  return (cache[name] = data as string);
}

const esc = (s: unknown) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]!));
const money = (n: number) => "$" + Number(n).toLocaleString("en-US", { minimumFractionDigits: Number(n) % 1 ? 2 : 0, maximumFractionDigits: 2 });
const cents = (c: number) => money(c / 100);
const day = (d?: string | null) => d ? new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }) : "To be scheduled";
const place = (p: any) => [p?.city, p?.zip].filter(Boolean).join(", ");
const projName = (p: any) => (p?.model && p.model !== "Other / not listed" ? p.model : (p?.sauna_type || "Sauna")) + " install";
// Stripe's standard US rates; the exact fee is taken from Stripe when the homeowner pays
const bankFee = (amt: number) => Math.min(Math.round(amt * 0.8) / 100, 5);
const cardFee = (amt: number) => Math.round(amt * 2.9 + 30) / 100;
const releaseOn = (pay: any) => pay?.auto_release_on ? day(pay.auto_release_on) : "7 days after the install date";
const methodName = (m?: string | null) => m === "card" ? "card" : "bank account (ACH)";

function layout(title: string, intro: string, rows: [string, string][], cta: [string, string] | null, foot: string, after = "") {
  const table = rows.map(([k, v]) => `<tr><td style="padding:6px 0;color:#7B8595;font-size:14px;width:44%;vertical-align:top">${esc(k)}</td><td style="padding:6px 0;font-size:14px;font-weight:600;color:#121A26">${v}</td></tr>`).join("");
  const button = cta ? `<a href="${cta[1]}" style="display:inline-block;margin-top:22px;background:#1D4F7C;color:#ffffff;text-decoration:none;font-weight:600;font-size:15px;padding:13px 22px;border-radius:10px">${esc(cta[0])}</a>` : "";
  return `<!doctype html><html><body style="margin:0;background:#F5F7FA;font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#121A26">
<div style="max-width:560px;margin:0 auto;padding:28px 20px">
<div style="font-weight:800;font-size:18px;letter-spacing:-.01em;margin-bottom:18px">sauna<span style="color:#1D4F7C">install</span></div>
<div style="background:#FFFFFF;border:1px solid #DBE2EA;border-top:6px solid #F08A3C;border-radius:16px;padding:26px">
<h1 style="font-size:22px;line-height:1.25;margin:0 0 10px">${esc(title)}</h1>
<p style="font-size:15px;line-height:1.55;color:#2B3646;margin:0 0 14px">${intro}</p>
<table style="width:100%;border-collapse:collapse;border-top:1px solid #DBE2EA;margin-top:6px">${table}</table>
${after}
${button}
</div>
<p style="font-size:12.5px;color:#7B8595;line-height:1.5;margin:18px 4px 0">${foot} Questions? Reply to this email or write to ${SUPPORT}.<br>Sauna Install LLC · <a href="${SITE}/privacy" style="color:#7B8595">Privacy</a> · <a href="${SITE}/terms" style="color:#7B8595">Terms</a></p>
</div></body></html>`;
}
const note = (html: string) => `<p style="font-size:13.5px;line-height:1.55;color:#2B3646;background:#E6EDF5;border-radius:10px;padding:12px 14px;margin:16px 0 0">${html}</p>`;

async function send(to: string, subject: string, html: string, idem: string, replyTo?: string) {
  if (!to) return { skipped: "no recipient" };
  if (/\.(invalid|test)$/i.test(to)) { console.log("DRY RUN", to, subject); return { dryRun: true }; }
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: "Bearer " + await secret("resend_api_key"), "Content-Type": "application/json", "Idempotency-Key": idem },
    body: JSON.stringify({ from: FROM, to: [to], subject, html, reply_to: replyTo || SUPPORT }),
  });
  const out = await res.json().catch(() => ({}));
  if (!res.ok) { console.error("Resend error", res.status, JSON.stringify(out)); throw new Error("send failed " + res.status); }
  console.log("sent", subject, "->", to, out.id);
  return out;
}

async function load(bidId: string) {
  const { data: bid } = await admin.from("bids").select("*").eq("id", bidId).single();
  if (!bid) throw new Error("bid not found");
  const [{ data: project }, { data: contractor }, { data: cProfile }] = await Promise.all([
    admin.from("projects").select("*").eq("id", bid.project_id).single(),
    admin.from("contractors").select("*").eq("id", bid.contractor_id).single(),
    admin.from("profiles").select("*").eq("id", bid.contractor_id).single(),
  ]);
  return { bid, project, contractor, cProfile, owner: await ownerOf(project) };
}
// Homeowner contact: their profile, or for a project listed without an account, the guest listing (with its secret link)
async function ownerOf(project: any) {
  if (project.owner_id) {
    const { data } = await admin.from("profiles").select("*").eq("id", project.owner_id).single();
    return { ...data, link: `${SITE}/list-project?login=1` };
  }
  const { data: g } = await admin.from("guest_listings").select("*").eq("project_id", project.id).single();
  if (!g) throw new Error("no owner for project " + project.id);
  return { email: g.email, first_name: g.first_name, last_name: g.last_name, phone: g.phone, guest: true, link: `${SITE}/list-project?p=${g.token}` };
}

async function guestConfirm(projectId: string) {
  const { data: project } = await admin.from("projects").select("*").eq("id", projectId).single();
  if (!project) throw new Error("project not found");
  const o = await ownerOf(project);
  if (!o.guest) return { skipped: "has account" };
  return send(o.email, "Confirm your email to post your sauna project",
    layout("One click to post your project.", `Hi ${esc(o.first_name || "there")}, confirm your email and your ${esc(projName(project).toLowerCase())} goes live to installers near ${esc(place(project))}.`,
      [["Project", esc(projName(project))], ["Location", esc(place(project))], ["Install date", day(project.install_date)]],
      ["Confirm & post my project", o.link],
      "Didn't list a project on saunainstall? Ignore this email and nothing will be posted.",
      note("Keep this email. The same button opens your proposals any time. No account or password needed until you hire an installer.")),
    `guest-confirm-${project.id}`);
}

async function guestLinks(email: string) {
  const { data: rows } = await admin.from("guest_listings").select("project_id,token,first_name").eq("email", String(email).trim().toLowerCase()).order("created_at", { ascending: false }).limit(10);
  if (!rows || !rows.length) return { skipped: "none" };
  const { data: projects } = await admin.from("projects").select("*").in("id", rows.map((r: any) => r.project_id)).is("owner_id", null).neq("status", "cancelled");
  if (!projects || !projects.length) return { skipped: "none open" };
  const tok: Record<string, string> = {};
  rows.forEach((r: any) => tok[r.project_id] = r.token);
  const list = projects.map((p: any) => [projName(p) + " · " + place(p), `<a href="${SITE}/list-project?p=${tok[p.id]}" style="color:#1D4F7C">Open my proposals</a>`] as [string, string]);
  return send(email, "Your saunainstall project link",
    layout("Here's the link to your project.", `Hi ${esc(rows[0].first_name || "there")}, open your project below to see proposals from installers.`,
      list, null, "You asked for this link on saunainstall. If you didn't, you can ignore this email."),
    `guest-links-${email}-${Math.floor(Date.now() / 600000)}`);
}

const PURCHASED: Record<string, string> = { here: "Yes, it's delivered", on_the_way: "Yes, it's on the way", not_yet: "Not yet" };
const SCOPE: Record<string, string> = { areas: "your service areas", region: "your region", state: "your state", all: "the US" };

// New project is live: email every installer whose alert area covers it (Resend batch, 100 per call)
async function projectAlert(projectId: string) {
  const { data: project } = await admin.from("projects").select("*").eq("id", projectId).single();
  if (!project || project.status !== "open") return { skipped: "not open" };
  const { data: rows, error } = await admin.rpc("alert_recipients", { p_project: projectId });
  if (error) throw new Error("recipients: " + error.message);
  const list = (rows || []).filter((r: any) => r.email && !/\.(invalid|test)$/i.test(r.email));
  if (!list.length) return { sent: 0, matched: (rows || []).length };
  const job = projName(project);
  const where = [project.city, project.zip].filter(Boolean).join(", ");
  const facts: [string, string][] = [["Sauna", esc(project.sauna_type || "Not listed")], ["Model", esc([project.brand, project.model].filter(Boolean).join(" ") || "Not chosen yet")],
    ["Sauna purchased", esc(PURCHASED[project.sauna_purchased] || "Not given")], ["Size", esc([project.capacity, project.power].filter(Boolean).join(" · ") || "Not listed")],
    ["Electrician", project.needs_electrician ? "Needed" : "Not needed"], ["Install date", day(project.install_date)], ["Location", esc(where)]];
  const mails = list.map((r: any) => {
    const off = `${SITE}/alerts-off?t=${r.token}`;
    const intro = `Hi ${esc(r.first_name || r.business_name || "there")}, a homeowner near ${esc(where)} just posted a sauna install.` +
      (r.active ? " Send a fixed-price proposal while it's fresh." : " Start your free month to send a proposal. Unlimited bids, $24.99 a month after that.");
    return {
      from: FROM, to: [r.email], reply_to: SUPPORT,
      subject: `New sauna project in ${project.city || project.zip}: ${job}`,
      html: layout("New project near you.", intro, facts,
        r.active ? ["View & bid", `${SITE}/contractors?login=1`] : ["Start my free month", `${SITE}/contractors`],
        `You get these emails because you're a saunainstall installer and this project is in ${SCOPE[r.scope] || "your area"}. Change your alert area on your dashboard, or <a href="${off}" style="color:#7B8595">turn off project alerts</a>.`),
      headers: { "List-Unsubscribe": `<${off}>` },
    };
  });
  let sent = 0;
  for (let i = 0; i < mails.length; i += 100) {
    const chunk = mails.slice(i, i + 100);
    const res = await fetch("https://api.resend.com/emails/batch", {
      method: "POST",
      headers: { Authorization: "Bearer " + await secret("resend_api_key"), "Content-Type": "application/json", "Idempotency-Key": `project-alert-${projectId}-${i}` },
      body: JSON.stringify(chunk),
    });
    if (!res.ok) { console.error("Resend batch error", res.status, await res.text()); continue; }
    sent += chunk.length;
  }
  console.log("project alert", projectId, "sent", sent, "of", list.length);
  return { sent, matched: list.length };
}

async function loadPayment(paymentId: string) {
  const { data: pay } = await admin.from("payments").select("*").eq("id", paymentId).single();
  if (!pay) throw new Error("payment not found");
  return { pay, ...(await load(pay.bid_id)) };
}

async function bidCreated(bidId: string) {
  const { bid, project, contractor, owner } = await load(bidId);
  const company = contractor?.business_name || "An installer";
  return send(owner.email, `New proposal: ${company} bid ${money(bid.amount)} on your sauna install`,
    layout("You have a new proposal.", `Hi ${esc(owner.first_name || "there")}, <b>${esc(company)}</b> sent a fixed-price proposal for your ${esc(projName(project).toLowerCase())}.`,
      [["Installer", esc(company)], ["Price", money(bid.amount)], ["Proposed start", day(bid.start_date)], ["Notes", esc(bid.note || "—")]],
      ["Review proposals", owner.link],
      "You're receiving this because you listed a sauna project on saunainstall." + (owner.guest ? " You'll create a free account only when you hire." : "")),
    `bid-created-${bid.id}`);
}

async function bidStatus(bidId: string, status: string) {
  const { bid, project, contractor, cProfile, owner } = await load(bidId);
  const name = cProfile?.first_name || contractor?.business_name || "there";
  const job = projName(project);
  if (status === "accepted") {
    const ownerName = [owner.first_name, owner.last_name].filter(Boolean).join(" ") || "The homeowner";
    const amt = Number(bid.amount);
    const payoutSetup = contractor?.payouts_enabled ? "" :
      note(`<b>Set up payouts now</b> so your payment can be sent as soon as it's released: open your dashboard and choose <b>Set up payouts</b> (about 5 minutes, bank account required).`);
    return send(cProfile.email, `You're hired: ${job} in ${project.city || project.zip}`,
      layout("You won the job.", `Hi ${esc(name)}, ${esc(ownerName)} accepted your ${money(amt)} proposal. Reach out to schedule the install. Start work once the homeowner's payment is secured.`,
        [["Project", esc(job)], ["Location", esc(place(project))], ["Install date", day(project.install_date)], ["Proposed start", day(bid.start_date)],
         ["Homeowner", esc(ownerName)], ["Email", `<a href="mailto:${esc(owner.email)}" style="color:#1D4F7C">${esc(owner.email)}</a>`], ["Phone", esc(owner.phone || "—")],
         ["Job price", money(amt)],
         ["Processing fee", `${money(bankFee(amt))} if paid by bank · ${money(cardFee(amt))} if paid by card`],
         ["Your payout", `${money(amt - bankFee(amt))} by bank · ${money(amt - cardFee(amt))} by card`]],
        ["Open my bids", `${SITE}/contractors?login=1`],
        "You can reply to this email to reach the homeowner directly.",
        note(`The homeowner pays the full price through saunainstall to confirm your hire. <b>Wait for our &ldquo;Payment secured&rdquo; email before you start work.</b> We hold the payment until the job is done and release it when the homeowner rates your work, or automatically 7 days after the install date. Stripe's processing fee is deducted from your payout; the exact amount depends on how the homeowner pays.`) + payoutSetup),
      `bid-accepted-${bid.id}`, owner.email);
  }
  let why = "The homeowner decided not to move forward with this proposal.";
  if (project.status === "cancelled") why = "The homeowner closed this project.";
  else if (project.awarded_bid_id && project.awarded_bid_id !== bid.id) why = "The homeowner chose another installer for this project.";
  return send(cProfile.email, `Update on your proposal: ${job}`,
    layout("Your proposal wasn't selected.", `Hi ${esc(name)}, ${why} Thanks for bidding. New projects are posted every week.`,
      [["Project", esc(job)], ["Location", esc(place(project))], ["Your price", money(bid.amount)]],
      ["Find more projects", `${SITE}/contractors`],
      "You're receiving this because you bid on a project on saunainstall."),
    `bid-declined-${bid.id}`);
}

async function paymentReminder(projectId: string) {
  const { data: project } = await admin.from("projects").select("*").eq("id", projectId).single();
  if (!project?.awarded_bid_id || project.status !== "awarded") return { skipped: "no hire" };
  const { bid, contractor, owner } = await load(project.awarded_bid_id);
  const company = contractor?.business_name || "your installer";
  return send(owner.email, `Reminder: pay to confirm ${company}`,
    layout("Confirm your installer.", `Hi ${esc(owner.first_name || "there")}, you hired <b>${esc(company)}</b> for your sauna install. Pay through saunainstall to confirm the job. Your installer starts once your payment is secured.`,
      [["Installer", esc(company)], ["Amount", money(bid.amount)], ["Pay by", "Bank account (recommended) or card"]],
      ["Pay now", `${SITE}/list-project?login=1`],
      "saunainstall holds your payment until the job is done. It's released to your installer when you rate the job, or automatically 7 days after the install date.",
      note(`Changed your mind or need a different date? Reply to this email and we'll help.`)),
    `pay-reminder-${projectId}`);
}

// reminder 2: the day after the install date, paid but not rated
async function releaseReminder(projectId: string) {
  const { data: project } = await admin.from("projects").select("*").eq("id", projectId).single();
  if (!project?.awarded_bid_id || project.status !== "awarded") return { skipped: "not awaiting rating" };
  const { contractor, owner } = await load(project.awarded_bid_id);
  const { data: pay } = await admin.from("payments").select("*").eq("project_id", projectId).maybeSingle();
  if (!pay || pay.status !== "succeeded" || pay.transfer_id || pay.release_requested_at) return { skipped: "nothing held" };
  const company = contractor?.business_name || "your installer";
  return send(owner.email, `Is your sauna install done? Rate ${company}`,
    layout("How did the install go?", `Hi ${esc(owner.first_name || "there")}, once you're happy with the finished sauna, rate <b>${esc(company)}</b>. Your rating releases your payment to them.`,
      [["Installer", esc(company)], ["Held payment", cents(pay.amount_cents)], ["Releases automatically", releaseOn(pay)]],
      ["Rate & release payment", `${SITE}/list-project?login=1`],
      "If you don't rate the job, your payment is released automatically on the date above.",
      note(`Something wrong with the install, or not finished yet? Reply to this email before ${releaseOn(pay)} and we'll hold the payment while we sort it out.`)),
    `release-reminder-${projectId}`);
}

async function paymentProcessing(paymentId: string) {
  const { pay, project, contractor, owner } = await loadPayment(paymentId);
  return send(owner.email, `Payment started: ${cents(pay.amount_cents)} for your sauna install`,
    layout("Your bank payment is on its way.", `Hi ${esc(owner.first_name || "there")}, thanks for paying by bank account. Bank payments take about 4 business days to clear. We'll email you and your installer when it's secured, and they can start work then.`,
      [["Installer", esc(contractor?.business_name || "")], ["Amount", cents(pay.amount_cents)], ["Project", esc(projName(project))]],
      null, "This is your payment confirmation from saunainstall."),
    `pay-processing-${pay.id}`);
}

async function paymentReceived(paymentId: string) {
  const { pay, project, contractor, cProfile, owner } = await loadPayment(paymentId);
  const fee = pay.stripe_fee_cents;
  const company = contractor?.business_name || "your installer";
  await send(owner.email, `Payment secured: ${cents(pay.amount_cents)} for your sauna install`,
    layout("Payment secured. Thank you!", `Hi ${esc(owner.first_name || "there")}, saunainstall is holding your payment for <b>${esc(company)}</b>. We've told them they can start.`,
      [["Amount", cents(pay.amount_cents)], ["Paid by", methodName(pay.method)], ["Project", esc(projName(project))], ["Released", `When you rate the job, or automatically on ${releaseOn(pay)}`]],
      ["View my project", `${SITE}/list-project?login=1`],
      "Keep this email as your receipt.",
      note(`Something wrong with the job? Contact us before the payment is released and we'll hold it while we sort it out.`)),
    `pay-received-owner-${pay.id}`);
  return send(cProfile.email, `Payment secured: you're good to start ${projName(project)}`,
    layout("Payment secured. You're good to start.", `Hi ${esc(cProfile.first_name || contractor?.business_name || "there")}, the homeowner paid ${cents(pay.amount_cents)} for your job in ${esc(place(project))}. saunainstall holds it until the job is done.` +
      (contractor?.payouts_enabled ? "" : " <b>Set up payouts</b> in your dashboard so we can send your money when it's released."),
      [["Job price", cents(pay.amount_cents)], ["Paid by", methodName(pay.method)], ["Processing fee", fee != null ? cents(fee) : "Calculated by Stripe"],
       ["Your payout", fee != null ? cents(pay.amount_cents - fee) : "Job price minus processing fee"], ["Released", `When the homeowner rates your work, or automatically on ${releaseOn(pay)}`]],
      [contractor?.payouts_enabled ? "View my bids" : "Set up payouts", `${SITE}/contractors?login=1`],
      "Payouts arrive in your bank account by ACH, usually within 2 business days of release."),
    `pay-received-pro-${pay.id}`);
}

async function refundIssued(paymentId: string) {
  const { pay, project, contractor, cProfile, owner } = await loadPayment(paymentId);
  const company = contractor?.business_name || "your installer";
  await send(owner.email, `Refund issued: ${cents(pay.refund_cents || 0)}`,
    layout("Your project was cancelled and refunded.", `Hi ${esc(owner.first_name || "there")}, we cancelled your job with <b>${esc(company)}</b> and refunded your payment.`,
      [["Paid", cents(pay.amount_cents)], ["Stripe processing fee (not refundable)", pay.amount_cents - (pay.refund_cents || 0) > 0 ? "−" + cents(pay.amount_cents - (pay.refund_cents || 0)) : "$0"], ["Refunded", cents(pay.refund_cents || 0)]],
      null, "Refunds reach your bank or card in about 5–10 business days."),
    `refund-owner-${pay.id}`);
  return send(cProfile.email, `Job cancelled: ${projName(project)}`,
    layout("This job was cancelled.", `Hi ${esc(cProfile.first_name || contractor?.business_name || "there")}, the ${esc(projName(project).toLowerCase())} in ${esc(place(project))} was cancelled and the homeowner's payment was refunded.`,
      [["Project", esc(projName(project))], ["Location", esc(place(project))]],
      ["Find more projects", `${SITE}/contractors`], "You're receiving this because you were hired for this job on saunainstall."),
    `refund-pro-${pay.id}`);
}

async function payoutSent(paymentId: string) {
  const { pay, project, contractor, cProfile } = await loadPayment(paymentId);
  return send(cProfile.email, `Payout sent: ${cents(pay.transfer_cents)}`,
    layout("Your payout is on its way.", `Hi ${esc(cProfile.first_name || contractor?.business_name || "there")}, we released your payment for the ${esc(projName(project).toLowerCase())} in ${esc(place(project))}.`,
      [["Job price", cents(pay.amount_cents)], ["Processing fee (Stripe)", "−" + cents(pay.stripe_fee_cents)], ["Your payout", cents(pay.transfer_cents)]],
      ["View payouts", `${SITE}/contractors?login=1`],
      "Funds reach your bank by ACH, usually within 2 business days (bank-account payments can take a few extra days to clear first)."),
    `payout-sent-${pay.id}`);
}

async function paymentFailed(paymentId: string) {
  const { pay, owner } = await loadPayment(paymentId);
  return send(owner.email, `Your sauna install payment didn't go through`,
    layout("Your payment didn't go through.", `Hi ${esc(owner.first_name || "there")}, your bank declined or returned the payment of ${cents(pay.amount_cents)}. Please try again with another bank account or a card.`,
      [["Amount due", cents(pay.amount_cents)]], ["Try again", `${SITE}/list-project?login=1`], ""),
    `pay-failed-${pay.id}-${pay.updated_at}`);
}

async function disputeAlert(paymentId: string, status: string, reason: string) {
  const { pay, project, contractor, owner } = await loadPayment(paymentId);
  return send(SUPPORT, `[Action needed] Payment dispute ${status}: ${cents(pay.amount_cents)}`,
    layout("A homeowner disputed a payment.", `Status: <b>${esc(status)}</b>. Reason: ${esc(reason)}. Respond in the Stripe Dashboard → Payments → Disputes before the deadline.`,
      [["Project", esc(projName(project)) + " · " + esc(place(project))], ["Homeowner", esc(owner.email)], ["Installer", esc(contractor?.business_name || "")],
       ["Amount", cents(pay.amount_cents)], ["Payout sent", pay.transfer_id ? `${cents(pay.transfer_cents)} (${esc(pay.transfer_id)})` : "Not yet"]],
      ["Open Stripe disputes", "https://dashboard.stripe.com/disputes"], "Internal alert."),
    `dispute-${pay.id}-${status}`);
}

async function sample(to: string) {
  const t = Date.now();
  const amt = 2650;
  return send(to, "[Test] You're hired: Arosa 4-Person Barrel Sauna install in Ketchum",
    layout("You won the job.", "Hi Sam, Jordan Avery accepted your $2,650 proposal. Reach out to schedule the install. Start work once the homeowner's payment is secured.",
      [["Project", "Arosa 4-Person Barrel Sauna install"], ["Location", "Ketchum, 83340"], ["Install date", day("2026-12-05")], ["Proposed start", day("2026-12-01")],
       ["Homeowner", "Jordan Avery"], ["Email", "jordan@example.com"], ["Phone", "(208) 555-0142"], ["Job price", money(amt)],
       ["Processing fee", `${money(bankFee(amt))} if paid by bank · ${money(cardFee(amt))} if paid by card`],
       ["Your payout", `${money(amt - bankFee(amt))} by bank · ${money(amt - cardFee(amt))} by card`]],
      ["Open my bids", `${SITE}/contractors?login=1`], "This is a test email from saunainstall.",
      note("The homeowner pays the full price through saunainstall to confirm your hire. <b>Wait for our &ldquo;Payment secured&rdquo; email before you start work.</b> We hold the payment until the job is done and release it when the homeowner rates your work, or automatically 7 days after the install date. Stripe's processing fee is deducted from your payout; the exact amount depends on how the homeowner pays.")),
    `test-hired-${t}`);
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });
  if (req.headers.get("x-notify-secret") !== await secret("notify_secret")) return new Response("Forbidden", { status: 403 });
  try {
    const job = await req.json();
    let out;
    switch (job.type) {
      case "bid_created": out = await bidCreated(job.bid_id); break;
      case "bid_status": out = await bidStatus(job.bid_id, job.status); break;
      case "payment_reminder": out = await paymentReminder(job.project_id); break;
      case "release_reminder": out = await releaseReminder(job.project_id); break;
      case "refund_issued": out = await refundIssued(job.payment_id); break;
      case "payment_processing": out = await paymentProcessing(job.payment_id); break;
      case "payment_received": out = await paymentReceived(job.payment_id); break;
      case "payment_failed": out = await paymentFailed(job.payment_id); break;
      case "payout_sent": out = await payoutSent(job.payment_id); break;
      case "dispute_alert": out = await disputeAlert(job.payment_id, job.dispute_status, job.reason); break;
      case "guest_confirm": out = await guestConfirm(job.project_id); break;
      case "guest_links": out = await guestLinks(job.email); break;
      case "project_alert": out = await projectAlert(job.project_id); break;
      case "test": out = await sample(job.to); break;
      default: return new Response("Unknown job", { status: 400 });
    }
    return new Response(JSON.stringify({ ok: true, out }), { headers: { "Content-Type": "application/json" } });
  } catch (e) {
    console.error("notify failed", e);
    return new Response(JSON.stringify({ ok: false, error: String(e) }), { status: 500, headers: { "Content-Type": "application/json" } });
  }
});
