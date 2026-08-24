from __future__ import annotations

import argparse
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path


CHANNELS = ["organic", "paid_social", "creator_referral", "search", "retargeting"]
COUNTRIES = ["US", "CA", "GB", "BR", "DE", "JP", "IN", "MX"]
PLATFORMS = ["ios", "android", "web"]
VARIANTS = ["control", "variant_a", "variant_b"]
PLACEMENTS = ["feed", "search", "profile", "live"]
AD_FORMATS = ["video", "banner", "sponsored_card"]


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def daterange(start: date, days: int):
    for offset in range(days):
        yield start + timedelta(days=offset)


def generate(seed_dir: Path, days: int, users: int, random_seed: int) -> None:
    random.seed(random_seed)
    start_date = date.today() - timedelta(days=days)
    generated_at = datetime.utcnow().replace(microsecond=0).isoformat()

    user_rows = []
    assignment_rows = []
    event_rows = []
    impression_rows = []
    touchpoint_rows = []
    revenue_rows = []
    campaign_rows = []

    campaigns = [
        ("cmp_001", "US Performance", "paid_social", "US"),
        ("cmp_002", "Creator Growth", "creator_referral", "US"),
        ("cmp_003", "Search Capture", "search", "GB"),
        ("cmp_004", "LATAM Retargeting", "retargeting", "BR"),
        ("cmp_005", "APAC Android", "paid_social", "IN"),
    ]

    for campaign_id, name, channel, country in campaigns:
        campaign_rows.append(
            {
                "campaign_id": campaign_id,
                "campaign_name": name,
                "channel": channel,
                "primary_country": country,
                "daily_budget_usd": random.choice([25000, 40000, 65000, 90000]),
                "is_active": True,
            }
        )

    for user_idx in range(1, users + 1):
        user_id = f"user_{user_idx:06d}"
        signup_date = start_date - timedelta(days=random.randint(1, 120))
        country = random.choices(COUNTRIES, weights=[36, 8, 9, 8, 7, 7, 18, 7])[0]
        platform = random.choices(PLATFORMS, weights=[45, 48, 7])[0]
        acquisition_channel = random.choices(CHANNELS, weights=[42, 24, 12, 9, 13])[0]
        user_rows.append(
            {
                "user_id": user_id,
                "signup_date": signup_date.isoformat(),
                "country": country,
                "platform": platform,
                "acquisition_channel": acquisition_channel,
                "is_creator": random.random() < 0.18,
                "generated_at": generated_at,
            }
        )

        variant = VARIANTS[user_idx % len(VARIANTS)]
        assignment_rows.append(
            {
                "experiment_id": "exp_ad_load_2026_q3",
                "user_id": user_id,
                "variant": variant,
                "assigned_at": datetime.combine(start_date, datetime.min.time()).isoformat(),
                "assignment_date": start_date.isoformat(),
            }
        )

        active_probability = random.uniform(0.25, 0.75)
        for event_date in daterange(start_date, days):
            if random.random() > active_probability:
                continue

            session_count = random.randint(1, 6)
            watch_seconds = 0
            likes = 0
            shares = 0
            comments = 0

            for session in range(session_count):
                event_ts = datetime.combine(event_date, datetime.min.time()) + timedelta(
                    minutes=random.randint(0, 1439)
                )
                session_id = f"{user_id}_{event_date:%Y%m%d}_{session}"
                session_watch_seconds = random.randint(40, 1800)
                watch_seconds += session_watch_seconds
                likes += random.randint(0, 8)
                shares += random.randint(0, 3)
                comments += random.randint(0, 2)

                event_rows.append(
                    {
                        "event_id": f"evt_{user_id}_{event_date:%Y%m%d}_{session}",
                        "user_id": user_id,
                        "session_id": session_id,
                        "event_ts": event_ts.isoformat(),
                        "event_date": event_date.isoformat(),
                        "event_name": "video_view",
                        "watch_seconds": session_watch_seconds,
                        "likes": random.randint(0, 3),
                        "shares": random.randint(0, 1),
                        "comments": random.randint(0, 1),
                        "platform": platform,
                    }
                )

                ad_opportunities = max(1, session_watch_seconds // random.randint(110, 210))
                if variant == "variant_a":
                    ad_opportunities = int(ad_opportunities * 1.12)
                elif variant == "variant_b":
                    ad_opportunities = int(ad_opportunities * 1.2)

                for ad_idx in range(ad_opportunities):
                    won = random.random() < 0.82
                    clicked = won and random.random() < random.uniform(0.015, 0.045)
                    placement = random.choice(PLACEMENTS)
                    ad_format = random.choice(AD_FORMATS)
                    campaign_id = random.choice(campaigns)[0]
                    ecpm = random.uniform(1.8, 9.5)
                    if country == "US":
                        ecpm *= 1.7
                    if variant == "variant_b":
                        ecpm *= 0.98
                    revenue = round(ecpm / 1000 if won else 0, 6)
                    impression_id = f"imp_{user_id}_{event_date:%Y%m%d}_{session}_{ad_idx}"

                    impression_rows.append(
                        {
                            "impression_id": impression_id,
                            "user_id": user_id,
                            "event_date": event_date.isoformat(),
                            "impression_ts": (event_ts + timedelta(seconds=ad_idx * 37)).isoformat(),
                            "campaign_id": campaign_id,
                            "placement": placement,
                            "ad_format": ad_format,
                            "bid_requests": 1,
                            "filled_impressions": int(won),
                            "clicks": int(clicked),
                            "estimated_revenue_usd": revenue,
                        }
                    )

                    if won:
                        revenue_rows.append(
                            {
                                "transaction_id": f"rev_{impression_id}",
                                "impression_id": impression_id,
                                "user_id": user_id,
                                "event_date": event_date.isoformat(),
                                "transaction_ts": (event_ts + timedelta(seconds=ad_idx * 37 + 2)).isoformat(),
                                "gross_revenue_usd": revenue,
                                "platform_fee_usd": round(revenue * 0.12, 6),
                                "net_revenue_usd": round(revenue * 0.88, 6),
                            }
                        )

            touchpoint_rows.append(
                {
                    "touchpoint_id": f"tp_{user_id}_{event_date:%Y%m%d}",
                    "user_id": user_id,
                    "event_date": event_date.isoformat(),
                    "touchpoint_ts": datetime.combine(event_date, datetime.min.time()).isoformat(),
                    "campaign_id": random.choice(campaigns)[0],
                    "channel": acquisition_channel,
                    "attribution_weight": round(random.uniform(0.15, 1.0), 4),
                }
            )

    write_csv(seed_dir / "raw_users.csv", user_rows)
    write_csv(seed_dir / "raw_campaigns.csv", campaign_rows)
    write_csv(seed_dir / "raw_experiment_assignments.csv", assignment_rows)
    write_csv(seed_dir / "raw_events.csv", event_rows)
    write_csv(seed_dir / "raw_ad_impressions.csv", impression_rows)
    write_csv(seed_dir / "raw_revenue_transactions.csv", revenue_rows)
    write_csv(seed_dir / "raw_attribution_touchpoints.csv", touchpoint_rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-dir", default="seeds")
    parser.add_argument("--days", type=int, default=21)
    parser.add_argument("--users", type=int, default=1200)
    parser.add_argument("--random-seed", type=int, default=20260824)
    args = parser.parse_args()
    generate(Path(args.seed_dir), args.days, args.users, args.random_seed)


if __name__ == "__main__":
    main()
