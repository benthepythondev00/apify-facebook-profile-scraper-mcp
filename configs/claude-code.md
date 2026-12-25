# Claude Code MCP Setup

Add the local zero-dependency Node.js stdio server:

```bash
claude mcp add apify-facebook-profile-scraper \
  -e APIFY_TOKEN=YOUR_APIFY_TOKEN \
  -- node "/ABSOLUTE/PATH/TO/apify-facebook-profile-scraper-mcp/src/server.mjs"
```

Or add the Hosted Apify MCP endpoint (Streamable HTTP, no local clone required):

```bash
claude mcp add --transport http apify-facebook-profile-scraper \
  "https://mcp.apify.com/?actors=benthepythondev/facebook-profile-scraper" \
  --header "Authorization: Bearer YOUR_APIFY_TOKEN"
```
