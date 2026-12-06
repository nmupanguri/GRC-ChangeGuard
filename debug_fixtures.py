#!/usr/bin/env python3
"""Debug script to inspect fixture data enrichment."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from changeguard.fixtures import fetch_fixture_prs, enrich_pr_with_documented_data
from changeguard.config import load_config

config = load_config()
prs = fetch_fixture_prs(token=config.github_token)

print("=" * 70)
print("FIXTURE PR DATA INSPECTION")
print("=" * 70)

for pr in prs:
    print(f"\nPR #{pr['number']}: {pr['title']}")
    print(f"{'='*70}")

    print(f"Author: {pr['user']['login']}")
    print(f"State: {pr.get('state')}")
    print(f"Merged at: {pr.get('merged_at')}")
    print(f"Merge commit SHA: {pr.get('merge_commit_sha')}")

    is_merged = pr.get('merged_at') is not None
    print(f"Merged (inferred): {is_merged}")

    if pr.get('reviews'):
        print(f"API Reviews: {len(pr['reviews'])}")
        for rev in pr['reviews']:
            print(f"  - {rev.get('user', {}).get('login')}: {rev.get('state')}")
    else:
        print(f"API Reviews: 0 (empty)")

    print(f"\nPR Body:")
    body = pr.get('body', '(no body)')
    print(f"  {body[:200]}...")

    # Try enrichment
    print(f"\nEnrichment:")
    enriched = enrich_pr_with_documented_data(pr, token=config.github_token)

    doc_reviews = enriched.get("documented_reviews", [])
    print(f"  Documented Reviews: {len(doc_reviews)}")
    for rev in doc_reviews:
        print(f"    - {rev.get('reviewer')}: {rev.get('state')}")

    doc_merger = enriched.get("documented_merger")
    print(f"  Documented Merger: {doc_merger.get('merger') if doc_merger else '(none)'}")

    merged_by_api = pr.get("merged_by", {}).get("login") if pr.get("merged_by") else None
    print(f"  API merged_by: {merged_by_api}")
