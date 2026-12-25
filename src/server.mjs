#!/usr/bin/env node
/**
 * Zero-dependency MIT-licensed MCP stdio server for:
 * Facebook Profile & Page Scraper: Email, Phone, Followers on Apify.
 *
 * Actor URL: https://apify.com/benthepythondev/facebook-profile-scraper
 * Hosted MCP: https://mcp.apify.com/?actors=benthepythondev/facebook-profile-scraper
 * Endpoint: POST https://api.apify.com/v2/acts/benthepythondev~facebook-profile-scraper/run-sync-get-dataset-items
 */

import readline from "node:readline";
import { fileURLToPath } from "node:url";

export const SERVER_NAME = "apify-facebook-profile-scraper-mcp";
export const SERVER_VERSION = "1.0.0";
export const PROTOCOL_VERSION = "2025-06-18";
export const ACTOR_SLUG = "benthepythondev~facebook-profile-scraper";
export const ACTOR_URL = "https://apify.com/benthepythondev/facebook-profile-scraper";
export const HOSTED_MCP_URL = "https://mcp.apify.com/?actors=benthepythondev/facebook-profile-scraper";
export const APIFY_SYNC_URL = `https://api.apify.com/v2/acts/${ACTOR_SLUG}/run-sync-get-dataset-items`;

export const MAX_PROFILES = 50;
export const PROFILE_TYPES = ["all", "page", "profile"];
export const SORT_FIELDS = ["followers", "talkingAbout", "latestPostAt"];

const TOOL_ANNOTATIONS = {
  readOnlyHint: true,
  destructiveHint: false,
  idempotentHint: true,
  openWorldHint: true,
};

const PROFILES_PROPERTY = {
  oneOf: [
    { type: "string", minLength: 1, maxLength: 4000 },
    { type: "array", items: { type: "string" }, minItems: 1, maxItems: MAX_PROFILES },
  ],
  default: ["https://www.facebook.com/zuck", "https://www.facebook.com/NASA"],
  description:
    "Public Facebook profile or Page URLs, usernames (for example zuck, NASA), or numeric IDs (up to 50 per run), as a string array or comma/newline-separated string.",
};

const MAX_ITEMS_PROPERTY = {
  type: "integer",
  minimum: 1,
  maximum: MAX_PROFILES,
  description: "Optional cap on saved profiles (1 to 50). Leave empty to read every valid entry.",
};

const MAX_CHARGE_PROPERTY = {
  type: "number",
  minimum: 0.01,
  maximum: 100,
  description: "Optional Apify run spend cap in USD passed as query parameter maxTotalChargeUsd.",
};

export const TOOLS = [
  {
    name: "get_facebook_profiles",
    title: "Get Public Facebook Profiles & Pages (All 31 Fields)",
    description:
      "Fetch full 31-field public Facebook profile and Page records via benthepythondev/facebook-profile-scraper on Apify without login or cookies: name, id, username, verified badge, category, bio, exact followers, work, education, city, published email, phone, address, links, Intro card lines, images, and latest post date.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      properties: {
        profiles: PROFILES_PROPERTY,
        maxItems: MAX_ITEMS_PROPERTY,
        maxTotalChargeUsd: MAX_CHARGE_PROPERTY,
      },
      additionalProperties: false,
    },
  },
  {
    name: "extract_facebook_page_contacts",
    title: "Extract Published Facebook Page Contacts (Email, Phone, Address)",
    description:
      "Extract CRM-ready contact records (published email, phone, address, external websites, category, exact followers, verified status, and latest post date) from public Facebook Pages and professional profiles, with optional contact-completeness filters.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      properties: {
        profiles: PROFILES_PROPERTY,
        requireEmail: {
          type: "boolean",
          default: false,
          description: "Return only records that publish a non-empty email address.",
        },
        requirePhone: {
          type: "boolean",
          default: false,
          description: "Return only records that publish a non-empty phone number.",
        },
        requireAnyContact: {
          type: "boolean",
          default: false,
          description: "Return only records with at least one published email, phone, or external website.",
        },
        maxItems: MAX_ITEMS_PROPERTY,
        maxTotalChargeUsd: MAX_CHARGE_PROPERTY,
      },
      additionalProperties: false,
    },
  },
  {
    name: "analyze_facebook_audience",
    title: "Analyze Facebook Audience & Posting Activity",
    description:
      "Return flattened audience and activity metrics (exact followers, following, talkingAbout, wereHere, talkingAboutRatioPct, postsVisible, latestPostAt, verified, profileType, category) sorted for competitor benchmarking or creator vetting.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      properties: {
        profiles: PROFILES_PROPERTY,
        sortBy: {
          type: "string",
          enum: SORT_FIELDS,
          default: "followers",
          description: "Sort key for audience rows: followers, talkingAbout, or latestPostAt.",
        },
        maxItems: MAX_ITEMS_PROPERTY,
        maxTotalChargeUsd: MAX_CHARGE_PROPERTY,
      },
      additionalProperties: false,
    },
  },
  {
    name: "screen_facebook_leads",
    title: "Screen & Rank Facebook Pages and Profiles",
    description:
      "Filter public Facebook Pages and professional profiles by account type (page or profile), minimum followers, verification badge, published email/phone, or category keyword, and return a ranked lead table.",
    annotations: TOOL_ANNOTATIONS,
    inputSchema: {
      type: "object",
      properties: {
        profiles: PROFILES_PROPERTY,
        profileType: {
          type: "string",
          enum: PROFILE_TYPES,
          default: "all",
          description: "Filter by account type: all, page, or profile.",
        },
        minFollowers: {
          type: "integer",
          minimum: 0,
          description: "Optional lower bound on exact follower count.",
        },
        verifiedOnly: {
          type: "boolean",
          default: false,
          description: "Return only verified Pages or profiles.",
        },
        hasEmail: {
          type: "boolean",
          default: false,
          description: "Return only records with a published email address.",
        },
        hasPhone: {
          type: "boolean",
          default: false,
          description: "Return only records with a published phone number.",
        },
        categoryContains: {
          type: "string",
          default: "",
          description: "Optional case-insensitive substring match against category or accountType.",
        },
        sortBy: {
          type: "string",
          enum: SORT_FIELDS,
          default: "followers",
          description: "Sort key for matching leads: followers, talkingAbout, or latestPostAt.",
        },
        maxItems: MAX_ITEMS_PROPERTY,
        maxTotalChargeUsd: MAX_CHARGE_PROPERTY,
      },
      additionalProperties: false,
    },
  },
];

export function normalizeProfiles(raw) {
  const input =
    raw === undefined || raw === null
      ? ["https://www.facebook.com/zuck", "https://www.facebook.com/NASA"]
      : raw;
  let list;
  if (typeof input === "string") {
    list = input
      .split(/[\r\n,;]+/)
      .map((item) => item.trim())
      .filter(Boolean);
  } else if (Array.isArray(input)) {
    list = input.map((item) => String(item ?? "").trim()).filter(Boolean);
  } else {
    throw new Error("profiles must be a string or an array of Facebook URLs, usernames, or numeric IDs");
  }
  const unique = Array.from(new Set(list));
  if (unique.length === 0) {
    throw new Error("profiles must contain at least one Facebook URL, username, or numeric ID");
  }
  if (unique.length > MAX_PROFILES) {
    throw new Error(`profiles supports at most ${MAX_PROFILES} entries per run`);
  }
  return unique;
}

export function buildActorPayload(args = {}) {
  const profiles = normalizeProfiles(args.profiles);
  const payload = { profiles };
  if (args.maxItems !== undefined && args.maxItems !== null && args.maxItems !== "") {
    const maxItems = Number(args.maxItems);
    if (!Number.isInteger(maxItems) || maxItems < 1 || maxItems > MAX_PROFILES) {
      throw new Error(`maxItems must be an integer between 1 and ${MAX_PROFILES}`);
    }
    payload.maxItems = maxItems;
  }
  return payload;
}

export function buildApifyUrl(maxTotalChargeUsd) {
  const params = new URLSearchParams({ clean: "true", format: "json" });
  if (maxTotalChargeUsd !== undefined && maxTotalChargeUsd !== null && maxTotalChargeUsd !== "") {
    const cap = Number(maxTotalChargeUsd);
    if (!Number.isFinite(cap) || cap < 0.01 || cap > 100) {
      throw new Error("maxTotalChargeUsd must be between 0.01 and 100");
    }
    params.set("maxTotalChargeUsd", String(cap));
  }
  return `${APIFY_SYNC_URL}?${params.toString()}`;
}

export async function callApifyActor(payload, options = {}) {
  const token = (options.token ?? process.env.APIFY_TOKEN ?? "").trim();
  if (!token) {
    throw new Error(
      "APIFY_TOKEN environment variable is required. Get a token at https://console.apify.com/settings/integrations"
    );
  }
  const fetchImpl = options.fetchImpl ?? globalThis.fetch;
  const url = buildApifyUrl(options.maxTotalChargeUsd);
  const response = await fetchImpl(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
  });
  const text = await response.text();
  if (!response.ok) throw new Error(`Apify API error HTTP ${response.status}: ${text.slice(0, 300)}`);
  const parsed = JSON.parse(text);
  if (!Array.isArray(parsed)) throw new Error("Unexpected Apify dataset response: expected JSON array");
  return parsed.filter((row) => row && typeof row === "object" && (row.profileId || row.url || row.username));
}

function roundNum(value, decimals = 2) {
  if (typeof value !== "number" || !Number.isFinite(value)) return null;
  const factor = 10 ** decimals;
  return Math.round(value * factor) / factor;
}

export function extractContactRow(row) {
  const links = Array.isArray(row.externalLinks) ? row.externalLinks.filter(Boolean) : [];
  const email = row.email || null;
  const phone = row.phone || null;
  const address = row.address || null;
  return {
    profileId: row.profileId ?? null,
    pageId: row.pageId ?? null,
    username: row.username ?? null,
    name: row.name ?? null,
    url: row.url ?? null,
    profileType: row.profileType ?? null,
    category: row.category ?? null,
    verified: Boolean(row.verified),
    followers: typeof row.followers === "number" ? row.followers : null,
    email,
    phone,
    address,
    primaryWebsite: links[0] ?? null,
    externalLinks: links,
    hasContact: Boolean(email || phone || links.length > 0),
    latestPostAt: row.latestPostAt ?? null,
    scrapedAt: row.scrapedAt ?? null,
  };
}

export function flattenAudienceRow(row) {
  const followers = typeof row.followers === "number" ? row.followers : null;
  const talkingAbout = typeof row.talkingAbout === "number" ? row.talkingAbout : null;
  const talkingAboutRatioPct =
    followers && talkingAbout !== null ? roundNum((talkingAbout / followers) * 100, 2) : null;
  return {
    profileId: row.profileId ?? null,
    username: row.username ?? null,
    name: row.name ?? null,
    url: row.url ?? null,
    profileType: row.profileType ?? null,
    category: row.category ?? null,
    verified: Boolean(row.verified),
    followers,
    following: typeof row.following === "number" ? row.following : null,
    talkingAbout,
    talkingAboutRatioPct,
    wereHere: typeof row.wereHere === "number" ? row.wereHere : null,
    postsVisible: Boolean(row.postsVisible),
    latestPostAt: row.latestPostAt ?? null,
    latestPostUrl: row.latestPostUrl ?? null,
    scrapedAt: row.scrapedAt ?? null,
  };
}

function sortRows(rows, sortBy) {
  if (!SORT_FIELDS.includes(sortBy)) {
    throw new Error(`sortBy must be one of: ${SORT_FIELDS.join(", ")}`);
  }
  return [...rows].sort((a, b) => {
    const av = a[sortBy];
    const bv = b[sortBy];
    if (av === null || av === undefined) return bv === null || bv === undefined ? 0 : 1;
    if (bv === null || bv === undefined) return -1;
    if (sortBy === "latestPostAt") {
      return String(bv).localeCompare(String(av));
    }
    return Number(bv) - Number(av);
  });
}

export function screenLeads(rows, args = {}) {
  const profileType = String(args.profileType ?? "all").trim().toLowerCase();
  if (!PROFILE_TYPES.includes(profileType)) {
    throw new Error(`profileType must be one of: ${PROFILE_TYPES.join(", ")}`);
  }
  const minFollowers =
    args.minFollowers !== undefined && args.minFollowers !== null ? Number(args.minFollowers) : null;
  const verifiedOnly = Boolean(args.verifiedOnly);
  const hasEmail = Boolean(args.hasEmail);
  const hasPhone = Boolean(args.hasPhone);
  const catQuery = String(args.categoryContains ?? "").trim().toLowerCase();
  const sortBy = String(args.sortBy ?? "followers").trim();

  const enriched = rows.map((row) => ({
    ...extractContactRow(row),
    talkingAbout: typeof row.talkingAbout === "number" ? row.talkingAbout : null,
    bio: row.bio ?? null,
    currentCity: row.currentCity ?? null,
    accountType: row.accountType ?? null,
  }));

  const matched = enriched.filter((item) => {
    if (profileType !== "all" && String(item.profileType ?? "").toLowerCase() !== profileType) return false;
    if (minFollowers !== null && Number.isFinite(minFollowers)) {
      if (item.followers === null || item.followers < minFollowers) return false;
    }
    if (verifiedOnly && !item.verified) return false;
    if (hasEmail && !item.email) return false;
    if (hasPhone && !item.phone) return false;
    if (catQuery) {
      const hay = `${item.category ?? ""} ${item.accountType ?? ""}`.toLowerCase();
      if (!hay.includes(catQuery)) return false;
    }
    return true;
  });

  const sorted = sortRows(matched, sortBy);
  return {
    actor: ACTOR_URL,
    totalFetched: rows.length,
    matchedCount: sorted.length,
    sortBy,
    leads: sorted,
  };
}

export async function handleToolCall(name, args = {}, options = {}) {
  if (name === "get_facebook_profiles") {
    const payload = buildActorPayload(args);
    const profiles = await callApifyActor(payload, { ...options, maxTotalChargeUsd: args.maxTotalChargeUsd });
    return { actor: ACTOR_URL, query: payload, count: profiles.length, profiles };
  }
  if (name === "extract_facebook_page_contacts") {
    const payload = buildActorPayload(args);
    const raw = await callApifyActor(payload, { ...options, maxTotalChargeUsd: args.maxTotalChargeUsd });
    const requireEmail = Boolean(args.requireEmail);
    const requirePhone = Boolean(args.requirePhone);
    const requireAny = Boolean(args.requireAnyContact);
    const contacts = raw
      .map(extractContactRow)
      .filter((row) => {
        if (requireEmail && !row.email) return false;
        if (requirePhone && !row.phone) return false;
        if (requireAny && !row.hasContact) return false;
        return true;
      });
    return {
      actor: ACTOR_URL,
      query: payload,
      totalFetched: raw.length,
      count: contacts.length,
      contacts,
    };
  }
  if (name === "analyze_facebook_audience") {
    const payload = buildActorPayload(args);
    const sortBy = String(args.sortBy ?? "followers").trim();
    const raw = await callApifyActor(payload, { ...options, maxTotalChargeUsd: args.maxTotalChargeUsd });
    const audience = sortRows(raw.map(flattenAudienceRow), sortBy);
    return { actor: ACTOR_URL, query: payload, sortBy, count: audience.length, audience };
  }
  if (name === "screen_facebook_leads") {
    const payload = buildActorPayload(args);
    const raw = await callApifyActor(payload, { ...options, maxTotalChargeUsd: args.maxTotalChargeUsd });
    return { query: payload, ...screenLeads(raw, args) };
  }
  throw new Error(`Unknown tool: ${name}`);
}

export async function handleRpcMessage(msg, options = {}) {
  if (!msg || msg.jsonrpc !== "2.0" || typeof msg.method !== "string") {
    return { jsonrpc: "2.0", id: msg?.id ?? null, error: { code: -32600, message: "Invalid JSON-RPC 2.0 request" } };
  }
  if (msg.id === undefined) return null;
  try {
    if (msg.method === "initialize") {
      return {
        jsonrpc: "2.0",
        id: msg.id,
        result: {
          protocolVersion: PROTOCOL_VERSION,
          capabilities: { tools: {} },
          serverInfo: { name: SERVER_NAME, version: SERVER_VERSION },
        },
      };
    }
    if (msg.method === "ping") return { jsonrpc: "2.0", id: msg.id, result: {} };
    if (msg.method === "tools/list") return { jsonrpc: "2.0", id: msg.id, result: { tools: TOOLS } };
    if (msg.method === "tools/call") {
      const data = await handleToolCall(msg.params?.name, msg.params?.arguments ?? {}, options);
      return {
        jsonrpc: "2.0",
        id: msg.id,
        result: {
          content: [{ type: "text", text: JSON.stringify(data, null, 2) }],
          structuredContent: data,
          isError: false,
        },
      };
    }
    return { jsonrpc: "2.0", id: msg.id, error: { code: -32601, message: `Method not found: ${msg.method}` } };
  } catch (err) {
    if (msg.method === "tools/call") {
      return {
        jsonrpc: "2.0",
        id: msg.id,
        result: { content: [{ type: "text", text: `Error: ${err.message}` }], isError: true },
      };
    }
    return { jsonrpc: "2.0", id: msg.id, error: { code: -32603, message: err.message } };
  }
}

function startStdioServer() {
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  rl.on("line", async (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    let parsed;
    try {
      parsed = JSON.parse(trimmed);
    } catch {
      process.stdout.write(
        JSON.stringify({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }) + "\n"
      );
      return;
    }
    const response = await handleRpcMessage(parsed);
    if (response !== null) process.stdout.write(JSON.stringify(response) + "\n");
  });
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  startStdioServer();
}
