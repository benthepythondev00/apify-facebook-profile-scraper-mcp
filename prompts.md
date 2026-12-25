# Example Prompts for Facebook Profile & Page Scraper MCP

Copy-paste these prompts into Claude Desktop, Claude Code, Cursor, Windsurf, VS Code, Codex CLI, or ChatGPT once the server is connected.

## 1. Extract published business Page contacts for CRM enrichment
> Use `extract_facebook_page_contacts` for `["https://www.facebook.com/NASA", "https://www.facebook.com/Millyscommunitycafe"]` with `requireAnyContact: true`. Return a clean table with Page name, category, exact follower count, published email, phone, address, website, and latest post date.

## 2. Benchmark competitor Facebook Pages
> Use `analyze_facebook_audience` for `["zuck", "NASA", "Millyscommunitycafe"]` sorted by `followers`. Compare exact follower counts, talking-about counts, engagement ratio %, verification status, and most recent post date.

## 3. Screen leads by follower threshold and contact availability
> Use `screen_facebook_leads` on `["https://www.facebook.com/zuck", "https://www.facebook.com/NASA", "https://www.facebook.com/Millyscommunitycafe"]` with `profileType: "page"` and `hasEmail: true`. Rank matching Pages by follower count and summarize their Intro card details.

## 4. Pull full 31-field public profile records
> Call `get_facebook_profiles` for `["https://www.facebook.com/zuck", "https://www.facebook.com/Millyscommunitycafe"]` with `maxTotalChargeUsd: 0.10`. Show work history, education, location, bio, external links, and full Intro card entries.
