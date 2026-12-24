import json
from agent.meta_client import (
    list_campaigns_with_insights,
    list_ad_sets_with_insights,
    list_ads_with_insights,
    update_campaign_status,
    update_ad_set_status,
    update_campaign_budget,
    create_campaign_obj,
    get_account_insights_data,
)

TOOL_DEFINITIONS = [
    {
        "name": "list_campaigns",
        "description": (
            "List all campaigns for the ad account with performance metrics "
            "(spend, impressions, clicks, CTR, CPC) for a given date range."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "date_range_start": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format.",
                },
                "date_range_end": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format.",
                },
            },
            "required": ["date_range_start", "date_range_end"],
        },
    },
    {
        "name": "list_ad_sets",
        "description": (
            "List ad sets within a campaign with performance metrics for a given date range."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_id": {
                    "type": "string",
                    "description": "The campaign ID to fetch ad sets for.",
                },
                "date_range_start": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format.",
                },
                "date_range_end": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format.",
                },
            },
            "required": ["campaign_id", "date_range_start", "date_range_end"],
        },
    },
    {
        "name": "list_ads",
        "description": (
            "List ads within an ad set with performance metrics for a given date range."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "ad_set_id": {
                    "type": "string",
                    "description": "The ad set ID to fetch ads for.",
                },
                "date_range_start": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format.",
                },
                "date_range_end": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format.",
                },
            },
            "required": ["ad_set_id", "date_range_start", "date_range_end"],
        },
    },
    {
        "name": "update_campaign_status",
        "description": "Pause or enable (resume) a campaign.",
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_id": {
                    "type": "string",
                    "description": "The campaign ID to update.",
                },
                "status": {
                    "type": "string",
                    "enum": ["ACTIVE", "PAUSED"],
                    "description": "New status: ACTIVE to enable, PAUSED to pause.",
                },
            },
            "required": ["campaign_id", "status"],
        },
    },
    {
        "name": "update_ad_set_status",
        "description": "Pause or enable (resume) an ad set.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ad_set_id": {
                    "type": "string",
                    "description": "The ad set ID to update.",
                },
                "status": {
                    "type": "string",
                    "enum": ["ACTIVE", "PAUSED"],
                    "description": "New status: ACTIVE to enable, PAUSED to pause.",
                },
            },
            "required": ["ad_set_id", "status"],
        },
    },
    {
        "name": "update_campaign_budget",
        "description": (
            "Adjust the daily or lifetime budget on a campaign. "
            "Provide at least one of daily_budget or lifetime_budget in dollars."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_id": {
                    "type": "string",
                    "description": "The campaign ID to update.",
                },
                "daily_budget": {
                    "type": "number",
                    "description": "New daily budget in dollars (e.g. 50.00). Omit to leave unchanged.",
                },
                "lifetime_budget": {
                    "type": "number",
                    "description": "New lifetime budget in dollars. Omit to leave unchanged.",
                },
            },
            "required": ["campaign_id"],
        },
    },
    {
        "name": "create_campaign",
        "description": (
            "Create a new campaign from a plain-language brief. "
            "Returns the new campaign ID."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Campaign name.",
                },
                "objective": {
                    "type": "string",
                    "description": (
                        "Campaign objective. Valid values: OUTCOME_AWARENESS, "
                        "OUTCOME_TRAFFIC, OUTCOME_ENGAGEMENT, OUTCOME_LEADS, "
                        "OUTCOME_APP_PROMOTION, OUTCOME_SALES."
                    ),
                },
                "daily_budget": {
                    "type": "number",
                    "description": "Daily budget in dollars.",
                },
                "status": {
                    "type": "string",
                    "enum": ["ACTIVE", "PAUSED"],
                    "description": "Initial status. Defaults to PAUSED for safety.",
                },
            },
            "required": ["name", "objective", "daily_budget"],
        },
    },
    {
        "name": "get_account_insights",
        "description": (
            "Get account-level performance overview: total spend, impressions, "
            "clicks, CTR, CPC, and conversion actions for a date range."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "date_range_start": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format.",
                },
                "date_range_end": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format.",
                },
            },
            "required": ["date_range_start", "date_range_end"],
        },
    },
]


def execute_tool(tool_name: str, tool_input: dict, ad_account_id: str) -> str:
    """Dispatch a tool call and return a JSON string result."""
    try:
        result = _dispatch(tool_name, tool_input, ad_account_id)
        return json.dumps(result)
    except Exception as exc:
        return json.dumps({"error": str(exc)})


def _dispatch(tool_name: str, tool_input: dict, ad_account_id: str):
    if tool_name == "list_campaigns":
        return list_campaigns_with_insights(
            ad_account_id,
            tool_input["date_range_start"],
            tool_input["date_range_end"],
        )

    if tool_name == "list_ad_sets":
        return list_ad_sets_with_insights(
            tool_input["campaign_id"],
            tool_input["date_range_start"],
            tool_input["date_range_end"],
        )

    if tool_name == "list_ads":
        return list_ads_with_insights(
            tool_input["ad_set_id"],
            tool_input["date_range_start"],
            tool_input["date_range_end"],
        )

    if tool_name == "update_campaign_status":
        return update_campaign_status(
            tool_input["campaign_id"],
            tool_input["status"],
        )

    if tool_name == "update_ad_set_status":
        return update_ad_set_status(
            tool_input["ad_set_id"],
            tool_input["status"],
        )

    if tool_name == "update_campaign_budget":
        return update_campaign_budget(
            tool_input["campaign_id"],
            tool_input.get("daily_budget"),
            tool_input.get("lifetime_budget"),
        )

    if tool_name == "create_campaign":
        return create_campaign_obj(
            ad_account_id,
            tool_input["name"],
            tool_input["objective"],
            tool_input["daily_budget"],
            tool_input.get("status", "PAUSED"),
        )

    if tool_name == "get_account_insights":
        return get_account_insights_data(
            ad_account_id,
            tool_input["date_range_start"],
            tool_input["date_range_end"],
        )

    raise ValueError(f"Unknown tool: {tool_name}")
