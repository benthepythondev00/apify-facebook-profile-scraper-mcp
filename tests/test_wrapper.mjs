import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import {
  ACTOR_URL,
  PROTOCOL_VERSION,
  SERVER_NAME,
  TOOLS,
  buildActorPayload,
  buildApifyUrl,
  handleRpcMessage,
  normalizeProfiles,
} from "../src/server.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SAMPLE_PATH = path.resolve(__dirname, "../examples/live-sample-profiles.json");
const SAMPLE_ROWS = JSON.parse(fs.readFileSync(SAMPLE_PATH, "utf8"));

function mockFetch(rows = SAMPLE_ROWS) {
  const calls = [];
  const fetchImpl = async (url, init) => {
    calls.push({ url, init, body: JSON.parse(init.body) });
    return {
      ok: true,
      status: 200,
      text: async () => JSON.stringify(rows),
    };
  };
  return { fetchImpl, calls };
}

test("live sample profiles file contains verified zuck, NASA, and Millyscommunitycafe rows", () => {
  assert.equal(SAMPLE_ROWS.length, 3);
  assert.deepEqual(
    SAMPLE_ROWS.map((r) => r.username),
    ["zuck", "NASA", "Millyscommunitycafe"]
  );
  assert.equal(SAMPLE_ROWS[1].email, "public-inquiries@hq.nasa.gov");
  assert.equal(SAMPLE_ROWS[2].email, "smiller@millyscommunitycafe.com");
  assert.equal(SAMPLE_ROWS[2].phone, "(720) 830-5166");
});

test("normalizeProfiles accepts strings and arrays and rejects >50 profiles", () => {
  assert.deepEqual(normalizeProfiles("zuck, NASA\nzuck"), ["zuck", "NASA"]);
  assert.deepEqual(normalizeProfiles(["https://www.facebook.com/zuck", "NASA"]), [
    "https://www.facebook.com/zuck",
    "NASA",
  ]);
  assert.throws(() => normalizeProfiles(""), /at least one/);
  const tooMany = Array.from({ length: 51 }, (_, i) => `user_${i}`);
  assert.throws(() => normalizeProfiles(tooMany), /at most 50/);
});

test("buildActorPayload and buildApifyUrl validate maxItems and spend caps", () => {
  const payload = buildActorPayload({ profiles: ["zuck", "NASA"], maxItems: 2 });
  assert.deepEqual(payload, { profiles: ["zuck", "NASA"], maxItems: 2 });
  assert.throws(() => buildActorPayload({ profiles: ["zuck"], maxItems: 51 }), /between 1 and 50/);
  assert.match(buildApifyUrl(0.25), /maxTotalChargeUsd=0\.25/);
  assert.throws(() => buildApifyUrl(0.001), /between 0\.01 and 100/);
});

test("MCP initialize, ping, and tools/list return expected 4 read-only tools", async () => {
  const init = await handleRpcMessage({ jsonrpc: "2.0", id: 1, method: "initialize" });
  assert.equal(init.result.protocolVersion, PROTOCOL_VERSION);
  assert.equal(init.result.serverInfo.name, SERVER_NAME);

  const ping = await handleRpcMessage({ jsonrpc: "2.0", id: 2, method: "ping" });
  assert.deepEqual(ping.result, {});

  const list = await handleRpcMessage({ jsonrpc: "2.0", id: 3, method: "tools/list" });
  assert.equal(list.result.tools.length, 4);
  assert.deepEqual(
    list.result.tools.map((t) => t.name),
    TOOLS.map((t) => t.name)
  );
  for (const tool of list.result.tools) {
    assert.equal(tool.annotations.readOnlyHint, true);
    assert.equal(tool.annotations.destructiveHint, false);
  }
});

test("get_facebook_profiles and extract_facebook_page_contacts work with mocked Apify", async () => {
  const { fetchImpl, calls } = mockFetch();
  const res1 = await handleRpcMessage(
    {
      jsonrpc: "2.0",
      id: 10,
      method: "tools/call",
      params: {
        name: "get_facebook_profiles",
        arguments: { profiles: ["zuck", "NASA", "Millyscommunitycafe"], maxTotalChargeUsd: 0.5 },
      },
    },
    { token: "test-token", fetchImpl }
  );
  assert.equal(res1.result.isError, false);
  assert.equal(res1.result.structuredContent.actor, ACTOR_URL);
  assert.equal(res1.result.structuredContent.count, 3);
  assert.match(calls[0].url, /maxTotalChargeUsd=0\.5/);

  const res2 = await handleRpcMessage(
    {
      jsonrpc: "2.0",
      id: 11,
      method: "tools/call",
      params: {
        name: "extract_facebook_page_contacts",
        arguments: { profiles: ["zuck", "NASA", "Millyscommunitycafe"], requireEmail: true },
      },
    },
    { token: "test-token", fetchImpl }
  );
  assert.equal(res2.result.isError, false);
  const contacts = res2.result.structuredContent.contacts;
  assert.equal(contacts.length, 2);
  assert.deepEqual(
    contacts.map((c) => c.username),
    ["NASA", "Millyscommunitycafe"]
  );
});

test("analyze_facebook_audience and screen_facebook_leads filter and sort correctly", async () => {
  const { fetchImpl } = mockFetch();
  const res1 = await handleRpcMessage(
    {
      jsonrpc: "2.0",
      id: 12,
      method: "tools/call",
      params: {
        name: "analyze_facebook_audience",
        arguments: { profiles: ["zuck", "NASA", "Millyscommunitycafe"], sortBy: "followers" },
      },
    },
    { token: "test-token", fetchImpl }
  );
  assert.equal(res1.result.isError, false);
  const audience = res1.result.structuredContent.audience;
  assert.equal(audience[0].username, "zuck");
  assert.equal(typeof audience[0].talkingAboutRatioPct, "number");

  const res2 = await handleRpcMessage(
    {
      jsonrpc: "2.0",
      id: 13,
      method: "tools/call",
      params: {
        name: "screen_facebook_leads",
        arguments: {
          profiles: ["zuck", "NASA", "Millyscommunitycafe"],
          profileType: "page",
          hasPhone: true,
        },
      },
    },
    { token: "test-token", fetchImpl }
  );
  assert.equal(res2.result.isError, false);
  const sc = res2.result.structuredContent;
  assert.equal(sc.totalFetched, 3);
  assert.equal(sc.matchedCount, 1);
  assert.equal(sc.leads[0].username, "Millyscommunitycafe");
  assert.equal(sc.leads[0].phone, "(720) 830-5166");
});

test("missing APIFY_TOKEN returns MCP tool error without crashing", async () => {
  const res = await handleRpcMessage(
    {
      jsonrpc: "2.0",
      id: 14,
      method: "tools/call",
      params: { name: "get_facebook_profiles", arguments: { profiles: ["zuck"] } },
    },
    { token: "" }
  );
  assert.equal(res.result.isError, true);
  assert.match(res.result.content[0].text, /APIFY_TOKEN/);
});
