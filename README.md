# Facebook Ads Manager Agent

A Python CLI agent that uses **Claude claude-sonnet-4-6** as its brain and the **Meta Ads API** as its hands. Give it a plain-language goal and it autonomously reads your campaign data, reasons about what to do, and takes action.

## Features

| Capability | What the agent can do |
|---|---|
| View performance | List campaigns, ad sets, and ads with spend, impressions, clicks, CTR, CPC |
| Adjust budgets | Increase or decrease daily/lifetime budgets |
| Pause / resume | Pause underperforming campaigns/ad sets or resume paused ones |
| Create campaigns | Create a new campaign from a natural-language brief |
| Performance report | Summarize performance over a date range and flag anomalies |

## Setup

### 1. Clone and install

```bash
git clone https://github.com/obarton/facebook-ads-agent.git
cd facebook-ads-agent
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in:

| Variable | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) → API Keys |
| `META_APP_ID` | [developers.facebook.com](https://developers.facebook.com) → Your App → Settings → Basic |
| `META_APP_SECRET` | Same page as above |
| `META_ACCESS_TOKEN` | Graph API Explorer or a long-lived token from your app |
| `META_AD_ACCOUNT_ID` | Business Manager → Ad Accounts — format: `act_XXXXXXXXX` |

> **Permissions needed on the access token:** `ads_management`, `ads_read`, `business_management`

### 3. Run

```bash
# Single goal
python cli.py run "Give me a performance report for the last 7 days"

# Interactive mode
python cli.py interactive
```

## Example commands

```bash
# Pause campaigns that are over-spending with high CPC
python cli.py run "Pause any campaigns that have spent over $50 today with a CPC above $5"

# Performance summary
python cli.py run "Give me a performance report for the last 7 days"

# Budget optimization
python cli.py run "Increase the budget on our top-performing campaign by 20%"

# Create a new campaign
python cli.py run "Create a new awareness campaign called 'Summer Sale 2025' with a $30/day budget"

# Account overview
python cli.py run "Show me account-level metrics for this month"

# Suppress intermediate output
python cli.py run --quiet "Pause all campaigns with CTR below 1% this week"
```

## Architecture

```
facebook-ads-agent/
  agent/
    __init__.py       # Package exports
    agent.py          # Claude agent loop (agentic tool-use pattern)
    tools.py          # Claude tool definitions + Python dispatch
    meta_client.py    # Facebook Business SDK wrapper
  cli.py              # Typer CLI entry point
  .env.example        # Required env vars template
  requirements.txt
  README.md
```

### Agent loop

1. User provides a natural-language goal via CLI.
2. The goal is sent to Claude claude-sonnet-4-6 with the tool definitions.
3. Claude decides which Meta Ads tools to call and in what order.
4. The agent executes each tool call against the live Meta Ads API.
5. Results are fed back to Claude for the next reasoning step.
6. The loop continues until Claude returns `stop_reason == "end_turn"`.
7. Rich-formatted output is printed to the terminal throughout.

### Tool reference

| Tool | Description |
|---|---|
| `list_campaigns` | Campaigns + metrics for a date range |
| `list_ad_sets` | Ad sets under a campaign + metrics |
| `list_ads` | Ads under an ad set + metrics |
| `update_campaign_status` | ACTIVE / PAUSED |
| `update_ad_set_status` | ACTIVE / PAUSED |
| `update_campaign_budget` | Daily or lifetime budget (dollars) |
| `create_campaign` | New campaign from brief |
| `get_account_insights` | Account-level metrics for a date range |

## Security notes

- Never commit your `.env` file — it is in `.gitignore`.
- The agent defaults new campaigns to `PAUSED` status so you can review before spending.
- Write operations (`update_*`, `create_*`) call the live Meta Ads API — always review the agent's plan before confirming budget or status changes in production.
