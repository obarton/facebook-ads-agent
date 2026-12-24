#!/usr/bin/env python3
"""MCP server exposing Meta Ads tools to Claude.ai (or any MCP client)."""

import json
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

from mcp.server.mcpserver import MCPServer
from agent.meta_client import (
    init_meta_client,
    list_campaigns_with_insights,
    list_ad_sets_with_insights,
    list_ads_with_insights,
    update_campaign_status,
    update_ad_set_status,
    update_campaign_budget,
    create_campaign_obj,
    get_account_insights_data,
)

server = MCPServer("facebook-ads")
_ad_account_id: str = init_meta_client()


def _j(obj) -> str:
    return json.dumps(obj, indent=2)


@server.tool(
    description="List all campaigns with performance metrics (spend, impressions, clicks, CTR, CPC) for a date range."
)
def list_campaigns(date_range_start: str, date_range_end: str) -> str:
    """date_range_start / date_range_end: YYYY-MM-DD"""
    return _j(list_campaigns_with_insights(_ad_account_id, date_range_start, date_range_end))


@server.tool(
    description="List ad sets within a campaign with performance metrics for a date range."
)
def list_ad_sets(campaign_id: str, date_range_start: str, date_range_end: str) -> str:
    """campaign_id: the campaign to fetch ad sets for. Dates: YYYY-MM-DD"""
    return _j(list_ad_sets_with_insights(campaign_id, date_range_start, date_range_end))


@server.tool(
    description="List ads within an ad set with performance metrics for a date range."
)
def list_ads(ad_set_id: str, date_range_start: str, date_range_end: str) -> str:
    """ad_set_id: the ad set to fetch ads for. Dates: YYYY-MM-DD"""
    return _j(list_ads_with_insights(ad_set_id, date_range_start, date_range_end))


@server.tool(description="Pause or enable a campaign. status: ACTIVE or PAUSED.")
def update_campaign_status_tool(campaign_id: str, status: str) -> str:
    return _j(update_campaign_status(campaign_id, status))


@server.tool(description="Pause or enable an ad set. status: ACTIVE or PAUSED.")
def update_ad_set_status_tool(ad_set_id: str, status: str) -> str:
    return _j(update_ad_set_status(ad_set_id, status))


@server.tool(
    description="Adjust the daily or lifetime budget on a campaign. Amounts in dollars."
)
def update_campaign_budget_tool(
    campaign_id: str,
    daily_budget: Optional[float] = None,
    lifetime_budget: Optional[float] = None,
) -> str:
    return _j(update_campaign_budget(campaign_id, daily_budget, lifetime_budget))


@server.tool(
    description=(
        "Create a new campaign. objective values: OUTCOME_AWARENESS, OUTCOME_TRAFFIC, "
        "OUTCOME_ENGAGEMENT, OUTCOME_LEADS, OUTCOME_APP_PROMOTION, OUTCOME_SALES. "
        "New campaigns default to PAUSED."
    )
)
def create_campaign(
    name: str,
    objective: str,
    daily_budget: float,
    status: str = "PAUSED",
) -> str:
    return _j(create_campaign_obj(_ad_account_id, name, objective, daily_budget, status))


@server.tool(
    description="Get account-level performance overview: spend, impressions, clicks, CTR, CPC, conversions."
)
def get_account_insights(date_range_start: str, date_range_end: str) -> str:
    """date_range_start / date_range_end: YYYY-MM-DD"""
    return _j(get_account_insights_data(_ad_account_id, date_range_start, date_range_end))


if __name__ == "__main__":
    server.run(transport="stdio")
