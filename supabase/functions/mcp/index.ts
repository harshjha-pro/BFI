// Bfiluxe public MCP server (Model Context Protocol, Streamable HTTP, JSON responses).
// Read-only: lets AI agents look up designs, live prices and business details.
// It never writes anything and uses the public (row-level-security protected) key.
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

const SITE = "https://bfiluxe.com";
const PROTOCOL = "2025-06-18";
const SERVER = { name: "bfiluxe", title: "Bfiluxe — digital Marwari wedding invitations", version: "1.0.0" };
const BUSINESS = {
  name: "Bfiluxe",
  url: SITE,
  what: "Digital Marwari wedding invitations: mobile invitation websites (every ritual, family names, venues with maps, RSVP, music, QR code) and animated invitation videos for WhatsApp.",
  studio: "Jaipur, Rajasthan, India — works online with families anywhere in India and abroad.",
  whatsapp: "+91 89495 09745",
  phone: "+91 89495 09745",
  email: "myselfhkjha@gmail.com",
  hours: "10am – 8pm IST, all days",
  languages: ["English", "Hindi", "Marwari + Hindi", "bilingual"],
  payment: "50% advance to start, 50% after the customer approves the preview. UPI or bank transfer.",
  changes: "One free round of changes in every package; spelling and name corrections are always free.",
  link_validity: "Invitation links stay live through the wedding and at least 6 months after.",
  how_to_order: `Choose a design at ${SITE}/invitations, then start at ${SITE}/customize or message on WhatsApp https://wa.me/918949509745.`,
  social: { instagram: "https://www.instagram.com/bfiluxe.studio/", pinterest: "https://in.pinterest.com/hellobfiluxe/" },
  pages: { pricing: `${SITE}/pricing`, designs: `${SITE}/invitations`, videos: `${SITE}/videos`, how_it_works: `${SITE}/how-it-works`, faq: `${SITE}/faq`, contact: `${SITE}/contact`, privacy: `${SITE}/privacy`, refunds: `${SITE}/refunds`, terms: `${SITE}/terms`, llms_txt: `${SITE}/llms.txt` },
};

const TOOLS = [
  { name: "list_designs", title: "List invitation designs",
    description: "All Bfiluxe wedding invitation designs with collection, package tier, starting price in INR and the design page URL.",
    inputSchema: { type: "object", properties: { collection: { type: "string", enum: ["royal", "traditional", "elegant", "modern"], description: "Optional collection filter." } }, additionalProperties: false },
    annotations: { readOnlyHint: true, openWorldHint: false } },
  { name: "get_design", title: "Get one design",
    description: "Details of one design by its slug (e.g. 'rajwada-royale'): description, features, price, live demo and page URLs.",
    inputSchema: { type: "object", properties: { slug: { type: "string", pattern: "^[a-z0-9-]{2,60}$" } }, required: ["slug"], additionalProperties: false },
    annotations: { readOnlyHint: true, openWorldHint: false } },
  { name: "get_pricing", title: "Get packages and prices",
    description: "Current invitation-website packages and invitation-video packages: price in INR, regular price if on offer, and delivery time.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
    annotations: { readOnlyHint: true, openWorldHint: false } },
  { name: "get_business_info", title: "Get business details",
    description: "What Bfiluxe offers, where it is, how to contact or order, payment terms, languages and key policies.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
    annotations: { readOnlyHint: true, openWorldHint: false } },
];

const db = () => createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { auth: { persistSession: false } });
const inr = (n: number) => "₹" + Number(n).toLocaleString("en-IN");

async function settings() {
  const { data, error } = await db().from("site_settings").select("key,value").in("key", ["packages", "video_packages"]);
  if (error) throw new Error("Could not read prices right now.");
  return Object.fromEntries((data || []).map((r) => [r.key, r.value]));
}
function tierRows(obj: Record<string, { price: number; mrp?: number | null; days?: string }> = {}) {
  return ["Basic", "Premium", "Luxury"].filter((t) => obj[t]).map((t) => ({
    package: t, price_inr: obj[t].price, price: inr(obj[t].price),
    regular_price_inr: obj[t].mrp && obj[t].mrp! > obj[t].price ? obj[t].mrp : null, delivery: obj[t].days || null,
  }));
}
async function designs() {
  const { data, error } = await db().from("invitations").select("slug,name,collection,tier,price_from,tagline,description,features,sort").eq("active", true).order("sort");
  if (error) throw new Error("Could not read designs right now.");
  return (data || []).map((d) => ({ slug: d.slug, name: d.name, collection: d.collection, package: d.tier, from_price_inr: d.price_from, from_price: inr(d.price_from),
    tagline: d.tagline, description: d.description, features: d.features, url: `${SITE}/design-${d.slug}`, live_demo: `${SITE}/demo?design=${d.slug}` }));
}

async function callTool(name: string, args: Record<string, unknown>) {
  if (name === "list_designs") {
    let rows = await designs();
    if (typeof args.collection === "string") rows = rows.filter((d) => d.collection === args.collection);
    return rows.map(({ description: _d, features: _f, ...r }) => r);
  }
  if (name === "get_design") {
    const slug = String(args.slug || "");
    if (!/^[a-z0-9-]{2,60}$/.test(slug)) throw new Error("slug must look like 'rajwada-royale'.");
    const d = (await designs()).find((x) => x.slug === slug);
    if (!d) throw new Error(`No design called '${slug}'. Use list_designs to see them.`);
    return d;
  }
  if (name === "get_pricing") {
    const s = await settings();
    return { currency: "INR", invitation_websites: tierRows(s.packages), invitation_videos: tierRows(s.video_packages),
      payment: BUSINESS.payment, note: "Design prices start at their package price. Delivery counts from complete details and the 50% advance.", pricing_page: `${SITE}/pricing` };
  }
  if (name === "get_business_info") return BUSINESS;
  throw new Error(`Unknown tool: ${name}`);
}

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
  "Access-Control-Allow-Headers": "content-type, accept, mcp-session-id, mcp-protocol-version, authorization, apikey, x-client-info",
  "Access-Control-Expose-Headers": "mcp-session-id",
};
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { ...CORS, "content-type": "application/json" } });
const ok = (id: unknown, result: unknown) => ({ jsonrpc: "2.0", id, result });
const err = (id: unknown, code: number, message: string) => ({ jsonrpc: "2.0", id: id ?? null, error: { code, message } });

async function handle(msg: { jsonrpc?: string; id?: unknown; method?: string; params?: Record<string, unknown> }) {
  if (!msg || msg.jsonrpc !== "2.0" || typeof msg.method !== "string") return err(msg?.id, -32600, "Invalid request");
  const isNote = msg.id === undefined;
  switch (msg.method) {
    case "initialize":
      return ok(msg.id, { protocolVersion: PROTOCOL, capabilities: { tools: { listChanged: false } }, serverInfo: SERVER,
        instructions: "Read-only Bfiluxe catalogue. Use list_designs / get_design for designs, get_pricing for current INR prices, get_business_info for contact and ordering. Orders are placed by the customer on bfiluxe.com or WhatsApp." });
    case "ping": return ok(msg.id, {});
    case "tools/list": return ok(msg.id, { tools: TOOLS });
    case "tools/call": {
      const p = msg.params || {};
      try {
        const out = await callTool(String(p.name || ""), (p.arguments as Record<string, unknown>) || {});
        return ok(msg.id, { content: [{ type: "text", text: JSON.stringify(out, null, 2) }], structuredContent: Array.isArray(out) ? { items: out } : out, isError: false });
      } catch (e) {
        return ok(msg.id, { content: [{ type: "text", text: (e as Error).message }], isError: true });
      }
    }
    default:
      if (isNote) return null; // notifications/initialized and other notifications need no answer
      return err(msg.id, -32601, `Method not found: ${msg.method}`);
  }
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (req.method === "GET") return new Response("This MCP endpoint uses POST (Streamable HTTP, JSON responses). Server card: https://bfiluxe.com/.well-known/mcp/server-card.json", { status: 405, headers: { ...CORS, allow: "POST, OPTIONS" } });
  if (req.method !== "POST") return json(err(null, -32600, "Use POST"), 405);
  const len = Number(req.headers.get("content-length") || "0");
  if (len > 64_000) return json(err(null, -32600, "Request too large"), 413);
  let body: unknown;
  try { body = await req.json(); } catch { return json(err(null, -32700, "Parse error"), 400); }
  if (Array.isArray(body)) {
    if (body.length > 20) return json(err(null, -32600, "Too many messages in one batch"), 400);
    const out = (await Promise.all(body.map(handle))).filter(Boolean);
    return out.length ? json(out) : new Response(null, { status: 202, headers: CORS });
  }
  const out = await handle(body as never);
  return out ? json(out) : new Response(null, { status: 202, headers: CORS });
});
