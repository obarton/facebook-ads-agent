import os
from typing import Optional
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.ad import Ad


def init_meta_client() -> str:
    """Initialize the Facebook Ads API and return the ad account ID."""
    app_id = os.environ["META_APP_ID"]
    app_secret = os.environ["META_APP_SECRET"]
    access_token = os.environ["META_ACCESS_TOKEN"]
    ad_account_id = os.environ["META_AD_ACCOUNT_ID"]

    FacebookAdsApi.init(app_id, app_secret, access_token)
    return ad_account_id


INSIGHT_FIELDS = [
    "campaign_id",
    "campaign_name",
    "adset_id",
    "adset_name",
    "ad_id",
    "ad_name",
    "spend",
    "impressions",
    "clicks",
    "ctr",
    "cpc",
    "actions",
    "action_values",
    "reach",
    "frequency",
    "cost_per_action_type",
]


def _build_date_params(date_range_start: str, date_range_end: str) -> dict:
    return {
        "time_range": {
            "since": date_range_start,
            "until": date_range_end,
        },
        "level": "campaign",
    }


def list_campaigns_with_insights(
    ad_account_id: str, date_range_start: str, date_range_end: str
) -> list[dict]:
    account = AdAccount(ad_account_id)

    campaigns = account.get_campaigns(
        fields=[
            Campaign.Field.id,
            Campaign.Field.name,
            Campaign.Field.status,
            Campaign.Field.objective,
            Campaign.Field.daily_budget,
            Campaign.Field.lifetime_budget,
        ]
    )

    insights_by_campaign = {}
    try:
        insights = account.get_insights(
            fields=INSIGHT_FIELDS,
            params={
                "time_range": {
                    "since": date_range_start,
                    "until": date_range_end,
                },
                "level": "campaign",
            },
        )
        for row in insights:
            cid = row.get("campaign_id")
            if cid:
                insights_by_campaign[cid] = row
    except Exception:
        pass

    results = []
    for c in campaigns:
        cid = c["id"]
        row = insights_by_campaign.get(cid, {})
        results.append(
            {
                "id": cid,
                "name": c.get("name"),
                "status": c.get("status"),
                "objective": c.get("objective"),
                "daily_budget": c.get("daily_budget"),
                "lifetime_budget": c.get("lifetime_budget"),
                "spend": row.get("spend", "0"),
                "impressions": row.get("impressions", "0"),
                "clicks": row.get("clicks", "0"),
                "ctr": row.get("ctr", "0"),
                "cpc": row.get("cpc", "0"),
                "actions": row.get("actions", []),
                "action_values": row.get("action_values", []),
            }
        )
    return results


def list_ad_sets_with_insights(
    campaign_id: str, date_range_start: str, date_range_end: str
) -> list[dict]:
    campaign = Campaign(campaign_id)
    ad_sets = campaign.get_ad_sets(
        fields=[
            AdSet.Field.id,
            AdSet.Field.name,
            AdSet.Field.status,
            AdSet.Field.daily_budget,
            AdSet.Field.lifetime_budget,
            AdSet.Field.targeting,
        ]
    )

    insights_by_adset = {}
    try:
        insights = campaign.get_insights(
            fields=INSIGHT_FIELDS,
            params={
                "time_range": {
                    "since": date_range_start,
                    "until": date_range_end,
                },
                "level": "adset",
            },
        )
        for row in insights:
            aid = row.get("adset_id")
            if aid:
                insights_by_adset[aid] = row
    except Exception:
        pass

    results = []
    for a in ad_sets:
        aid = a["id"]
        row = insights_by_adset.get(aid, {})
        results.append(
            {
                "id": aid,
                "name": a.get("name"),
                "status": a.get("status"),
                "daily_budget": a.get("daily_budget"),
                "lifetime_budget": a.get("lifetime_budget"),
                "spend": row.get("spend", "0"),
                "impressions": row.get("impressions", "0"),
                "clicks": row.get("clicks", "0"),
                "ctr": row.get("ctr", "0"),
                "cpc": row.get("cpc", "0"),
            }
        )
    return results


def list_ads_with_insights(
    ad_set_id: str, date_range_start: str, date_range_end: str
) -> list[dict]:
    ad_set = AdSet(ad_set_id)
    ads = ad_set.get_ads(
        fields=[
            Ad.Field.id,
            Ad.Field.name,
            Ad.Field.status,
        ]
    )

    insights_by_ad = {}
    try:
        insights = ad_set.get_insights(
            fields=INSIGHT_FIELDS,
            params={
                "time_range": {
                    "since": date_range_start,
                    "until": date_range_end,
                },
                "level": "ad",
            },
        )
        for row in insights:
            ad_id = row.get("ad_id")
            if ad_id:
                insights_by_ad[ad_id] = row
    except Exception:
        pass

    results = []
    for a in ads:
        ad_id = a["id"]
        row = insights_by_ad.get(ad_id, {})
        results.append(
            {
                "id": ad_id,
                "name": a.get("name"),
                "status": a.get("status"),
                "spend": row.get("spend", "0"),
                "impressions": row.get("impressions", "0"),
                "clicks": row.get("clicks", "0"),
                "ctr": row.get("ctr", "0"),
                "cpc": row.get("cpc", "0"),
            }
        )
    return results


def update_campaign_status(campaign_id: str, status: str) -> dict:
    """status: ACTIVE or PAUSED"""
    campaign = Campaign(campaign_id)
    campaign.api_update(params={"status": status.upper()})
    return {"campaign_id": campaign_id, "new_status": status.upper()}


def update_ad_set_status(ad_set_id: str, status: str) -> dict:
    """status: ACTIVE or PAUSED"""
    ad_set = AdSet(ad_set_id)
    ad_set.api_update(params={"status": status.upper()})
    return {"ad_set_id": ad_set_id, "new_status": status.upper()}


def update_campaign_budget(
    campaign_id: str, daily_budget: Optional[float], lifetime_budget: Optional[float]
) -> dict:
    """Budgets in account currency (dollars). API expects cents as integers."""
    campaign = Campaign(campaign_id)
    params = {}
    if daily_budget is not None:
        params["daily_budget"] = int(daily_budget * 100)
    if lifetime_budget is not None:
        params["lifetime_budget"] = int(lifetime_budget * 100)
    campaign.api_update(params=params)
    return {"campaign_id": campaign_id, **params}


def create_campaign_obj(
    ad_account_id: str,
    name: str,
    objective: str,
    daily_budget: float,
    status: str = "PAUSED",
) -> dict:
    account = AdAccount(ad_account_id)
    campaign = account.create_campaign(
        params={
            "name": name,
            "objective": objective.upper(),
            "daily_budget": int(daily_budget * 100),
            "status": status.upper(),
            "special_ad_categories": [],
        }
    )
    return {"campaign_id": campaign["id"], "name": name, "status": status.upper()}


def get_account_insights_data(
    ad_account_id: str, date_range_start: str, date_range_end: str
) -> dict:
    account = AdAccount(ad_account_id)
    insights = account.get_insights(
        fields=[
            "spend",
            "impressions",
            "clicks",
            "ctr",
            "cpc",
            "actions",
            "action_values",
            "reach",
            "frequency",
        ],
        params={
            "time_range": {
                "since": date_range_start,
                "until": date_range_end,
            },
            "level": "account",
            "date_preset": "custom",
        },
    )
    if insights:
        return dict(insights[0])
    return {}
