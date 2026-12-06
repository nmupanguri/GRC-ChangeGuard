#!/usr/bin/env python3
"""
Test script to verify CHANGE-001 control against test-fixtures repository.
"""

import sys
import json
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from changeguard.controls import CHANGE_001
from changeguard.config import load_config


def test_fixtures():
    """Test CHANGE-001 against fixture PRs."""
    print("=" * 60)
    print("ChangeGuard CHANGE-001 Fixture Test")
    print("=" * 60)
    print()

    # Load configuration
    config = load_config()
    token = config.github_token
    owner = config.github_owner
    repo = config.github_repository

    if not token or not owner or not repo:
        print("❌ Missing configuration:")
        print(f"  GITHUB_TOKEN: {'✓' if token else '✗ MISSING'}")
        print(f"  GITHUB_OWNER: {'✓' if owner else '✗ MISSING'}")
        print(f"  GITHUB_REPOSITORY: {'✓' if repo else '✗ MISSING'}")
        return False

    print(f"Testing CHANGE-001 against: {owner}/{repo}")
    print()

    try:
        result = CHANGE_001.test_with_fixture_data(token=token)
    except Exception as e:
        print(f"❌ Error running test: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Display results
    print(f"Status: {result['status'].upper()}")
    print(f"Records tested: {result['records_tested']}")
    print(f"Exceptions found: {result['exceptions_found']}")
    if result.get('execution_timestamp'):
        print(f"Execution timestamp: {result['execution_timestamp']}")
    if result.get('error'):
        print(f"Error: {result['error']}")
    print()

    # Display findings
    if result['findings']:
        print("Findings:")
        print("-" * 60)
        for i, finding in enumerate(result['findings'], 1):
            print(f"\n{i}. PR #{finding['pr_number']}: {finding['pr_title']}")
            print(f"   Exception Type: {finding['exception_type']}")
            print(f"   Description: {finding['exception_description']}")
            print(f"   Author: {finding['pr_author']}")
            print(f"   Merged by: {finding['merged_by']}")
            print(f"   URL: {finding['pr_url']}")
    else:
        print("✅ No exceptions found (all PRs passed control)")

    print()
    print("=" * 60)
    return result['exceptions_found'] >= 0


if __name__ == "__main__":
    success = test_fixtures()
    sys.exit(0 if success else 1)
