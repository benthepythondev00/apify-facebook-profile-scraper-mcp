# Facebook Profile & Page Scraper MCP Wrapper Kit for Apify (MIT)

Facebook Profile & Page Scraper MCP is an open-source, MIT-licensed Model Context Protocol (MCP) stdio wrapper and hosted MCP configuration kit for the [Facebook Profile & Page Scraper: Email, Phone, Followers](https://apify.com/benthepythondev/facebook-profile-scraper) Actor on Apify. It connects Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, Codex CLI, and OpenAI Agents SDK to 31 structured fields from public Facebook Pages and professional-mode profiles (name, id, username, verified badge, category, bio, exact followers, work, education, city, published email, phone, address, external links, Intro card lines, images, and latest post date) without a Facebook login, cookies, or a browser.

> **Data use notice:** Public Facebook profiles and Pages can contain personal data (such as names, handles, or published contact details). You are responsible for ensuring a lawful basis under GDPR and applicable privacy laws, collecting only what you need, and complying with applicable terms. This repository is an independent open-source wrapper and is not affiliated with, endorsed by, or sponsored by Meta or Facebook.

- **Runtimes:** Zero-dependency Node.js (`>= 18`, `src/server.mjs`) and Python (`>= 3.10`, `python/facebook_profile_apify_mcp.py`)
- **Apify Actor:** [benthepythondev/facebook-profile-scraper](https://apify.com/benthepythondev/facebook-profile-scraper) (Actor ID `19ZzY3r1jOD4w2Wa0`, 49 total users, 21 users in the last 30 days, 2,121 total runs, 99.7% 30-day success rate)
- **Hosted Apify MCP:** `https://mcp.apify.com/?actors=benthepythondev/facebook-profile-scraper` (tool `benthepythondev--facebook-profile-scraper`)
- **REST Endpoint:** `POST https://api.apify.com/v2/acts/benthepythondev~facebook-profile-scraper/run-sync-get-dataset-items?clean=true&format=json`
- **Companion templates:** [n8n and Make.com workflow templates](https://github.com/benthepythondev00/apify-facebook-profile-scraper-n8n-make-templates)
- **License:** MIT (`LICENSE`)
- **Author:** [benthepythondev00](https://github.com/benthepythondev00)
- **Last verified:** 2026-12-25 (live Apify run `CFTFAhkrUNFbidmn4`, dataset `hjxjfkGQHWptpuUJq`, `zuck`, `NASA`, and `Millyscommunitycafe`)

## How does this compare to headless browser scrapers and other Apify Actors?

Checked against live Apify Store documentation as of 2026-12-25:

| Requirement | Self-hosted browser scraper | Facebook Profile & Page Scraper on Apify | Higher-priced store Actors ($5 to $12/1K) |
|---|---|---|---|
| Facebook login or session cookies | Often required, risking account checkpoints | No login, no cookies, no browser; reads logged-out public HTTP payloads | Varies; some require cookies or residential proxy setup |
| Exact follower counts & Intro card contacts | Fragile DOM selectors that miss Intro lines | Exact integer `followers` (for example `122242311`, not `122M`) plus structured `email`, `phone`, `address`, `work`, `education`, and `intro` | Frequent null `intro` or `email` reports on public Pages |
| Private, missing, or duplicate inputs | Still burns browser compute | Not saved to dataset and charged $0; skipped inputs are logged in `SUMMARY` | Often billed or fail silently |
| Pay-per-event pricing | Self-hosted infra + residential proxies | $4.50/1,000 profiles on Free ($3.60/1,000 Gold+) + $0.005 Actor Start | $5.00 to $12.00 per 1,000 profiles/Pages |

Honest trade-off: this Actor reads only what Facebook serves to a logged-out visitor. Personal profiles without professional mode enabled show limited public metadata (name and pictures at most), and private or age/country-gated Pages are skipped at $0 cost.

## What tools does this MCP server provide?

All four tools are read-only (`readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`, `openWorldHint: true`).

| Tool | Purpose | Key arguments |
|---|---|---|
| `get_facebook_profiles` | Fetch all 31 structured fields for up to 50 public Facebook profiles or Pages (URLs, usernames, or numeric IDs) | `profiles`, `maxItems`, `maxTotalChargeUsd` |
| `extract_facebook_page_contacts` | Extract CRM-ready published `email`, `phone`, `address`, `primaryWebsite`, `externalLinks`, `category`, `followers`, `verified`, and `latestPostAt` with optional contact filters | `profiles`, `requireEmail`, `requirePhone`, `requireAnyContact`, `maxItems`, `maxTotalChargeUsd` |
| `analyze_facebook_audience` | Return flattened audience and activity metrics (`followers`, `following`, `talkingAbout`, `talkingAboutRatioPct`, `wereHere`, `postsVisible`, `latestPostAt`) sorted by engagement or reach | `profiles`, `sortBy`, `maxItems`, `maxTotalChargeUsd` |
| `screen_facebook_leads` | Filter and rank Pages and professional profiles by `profileType`, `minFollowers`, `verifiedOnly`, `hasEmail`, `hasPhone`, and `categoryContains` | `profiles`, `profileType`, `minFollowers`, `verifiedOnly`, `hasEmail`, `hasPhone`, `categoryContains`, `sortBy`, `maxItems`, `maxTotalChargeUsd` |

## Quick start (2 minutes)

1. Get your Apify API token from [Apify Console Integrations](https://console.apify.com/settings/integrations) and review the Actor on [Apify Store](https://apify.com/benthepythondev/facebook-profile-scraper).
2. Clone this repository (no `npm install` or `pip install` needed):

```bash
git clone https://github.com/benthepythondev00/apify-facebook-profile-scraper-mcp.git
cd apify-facebook-profile-scraper-mcp
```

3. Run the offline test suite to verify both runtimes:

```bash
node --test tests/test_wrapper.mjs
python3 -m unittest discover -s tests -p "test_*.py" -v
```

4. Add the server to your MCP client using the copy-paste configs below, or connect directly to Hosted Apify MCP without cloning.

## Copy-paste MCP client configs

Ready-to-use config files live in `configs/`.

### Hosted Apify MCP (Streamable HTTP, no local clone)

```json
{
  "mcpServers": {
    "apify-facebook-profile-scraper": {
      "url": "https://mcp.apify.com/?actors=benthepythondev/facebook-profile-scraper",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

### Claude Desktop (`configs/claude-desktop.json`)

```json
{
  "mcpServers": {
    "apify-facebook-profile-scraper": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/TO/apify-facebook-profile-scraper-mcp/src/server.mjs"],
      "env": {
        "APIFY_TOKEN": "YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

### Claude Code (`configs/claude-code.md`)

```bash
claude mcp add apify-facebook-profile-scraper \
  -e APIFY_TOKEN=YOUR_APIFY_TOKEN \
  -- node "/ABSOLUTE/PATH/TO/apify-facebook-profile-scraper-mcp/src/server.mjs"
```

### Cursor (`configs/cursor.mcp.json`) and Windsurf (`configs/windsurf.mcp.json`)

```json
{
  "mcpServers": {
    "apify-facebook-profile-scraper": {
      "command": "node",
      "args": ["/ABSOLUTE/PATH/TO/apify-facebook-profile-scraper-mcp/src/server.mjs"],
      "env": {
        "APIFY_TOKEN": "YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

### VS Code (`configs/vscode.mcp.json`)

Copy `configs/vscode.mcp.json` into `.vscode/mcp.json`. VS Code prompts for `APIFY_TOKEN` securely instead of storing it in plaintext.

### Codex CLI (`configs/codex-cli.toml`)

```toml
[mcp_servers.apify-facebook-profile-scraper]
command = "node"
args = ["/ABSOLUTE/PATH/TO/apify-facebook-profile-scraper-mcp/src/server.mjs"]

[mcp_servers.apify-facebook-profile-scraper.env]
APIFY_TOKEN = "YOUR_APIFY_TOKEN"
```

### OpenAI Responses API (`configs/chatgpt-responses-api.json`) and Agents SDK (`configs/openai-agents-sdk.py`)

Both files are included in `configs/` for direct Hosted Apify MCP or local stdio integration.

## Live sample output (verified 2026-12-25)

The full 3-profile live dataset from Apify run `CFTFAhkrUNFbidmn4` (dataset `hjxjfkGQHWptpuUJq`) is committed in `examples/live-sample-profiles.json`. Excerpt for `Millyscommunitycafe`:

```json
{
  "profileId": "100055273847808",
  "pageId": "1768888423385232",
  "url": "https://www.facebook.com/Millyscommunitycafe",
  "username": "Millyscommunitycafe",
  "name": "Milly's",
  "profileType": "page",
  "accountType": "Page · Coffee shop",
  "category": "Coffee shop",
  "verified": false,
  "followers": 1885,
  "following": 28,
  "talkingAbout": 28,
  "wereHere": 878,
  "email": "smiller@millyscommunitycafe.com",
  "phone": "(720) 830-5166",
  "address": "15600 E. Alameda Parkway, Aurora, CO, United States, Colorado",
  "externalLinks": ["http://www.millyscommunitycafe.com/"],
  "postsVisible": true,
  "latestPostAt": "2026-12-24T00:13:02+00:00",
  "scrapedAt": "2026-12-25T09:53:36.650076+00:00"
}
```

## Apify pay-per-event pricing

Verified from [Facebook Profile & Page Scraper on Apify](https://apify.com/benthepythondev/facebook-profile-scraper) on 2026-12-25. Private, missing, or duplicate profiles are not saved to the dataset and cost $0.

| Apify Plan | Per Saved Profile (`apify-default-dataset-item`) | Per 1,000 Profiles | Actor Start (`apify-actor-start`, per GB) |
|---|---|---|---|
| Free | $0.0045 | $4.50 | $0.005 |
| Bronze | $0.0042 | $4.20 | $0.00475 |
| Silver | $0.0039 | $3.90 | $0.0045 |
| Gold and up | $0.0036 | $3.60 | $0.00425 |

## Frequently asked questions

### Does this MCP server need a Facebook account or cookies?
No. All requests authenticate only with your Apify API token (`APIFY_TOKEN`), and the Actor reads public logged-out Facebook Pages and professional profiles without a browser.

### Can I cap spend per MCP tool call?
Yes. Every tool accepts `maxTotalChargeUsd` (passed directly as Apify's query parameter) and `maxItems` (1 to 50) so agents stay within budget.

### Are there ready-to-import n8n and Make.com workflows?
Yes. See the companion MIT repository: [benthepythondev00/apify-facebook-profile-scraper-n8n-make-templates](https://github.com/benthepythondev00/apify-facebook-profile-scraper-n8n-make-templates).
