#!/usr/bin/env python3
"""
Firebase Credentials Helper Script

This script helps you convert your Firebase service account JSON file
to a single-line JSON string suitable for the FIREBASE_CREDENTIALS_JSON environment variable.

Usage:
    python firebase_helper.py path/to/firebase-adminsdk-*.json
"""

import json
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("Firebase Credentials Helper")
        print("-" * 50)
        print("\nUsage:")
        print("  python firebase_helper.py <path-to-credentials-json>")
        print("\nExample:")
        print("  python firebase_helper.py firebase-adminsdk-abc123.json")
        print("\nThe script will:")
        print("  1. Read your Firebase service account JSON")
        print("  2. Convert it to a single-line JSON string")
        print("  3. Display it for use as FIREBASE_CREDENTIALS_JSON")
        print("\nFor local development:")
        print("  Just place the JSON file as 'firebase-credentials.json'")
        print("  in the backend root directory.")
        print("\nFor production (Cloud Run, GitHub Actions, etc.):")
        print("  Set the FIREBASE_CREDENTIALS_JSON environment variable")
        print("  with the output from this script.")
        return

    cred_path = Path(sys.argv[1])

    if not cred_path.exists():
        print(f"❌ Error: File not found: {cred_path}")
        sys.exit(1)

    try:
        with open(cred_path, 'r') as f:
            cred_dict = json.load(f)

        # Convert to single-line JSON (minified)
        cred_json_str = json.dumps(cred_dict, separators=(',', ':'))

        print("\n✅ Firebase Credentials Converted")
        print("=" * 50)
        print("\n📋 Single-line JSON for FIREBASE_CREDENTIALS_JSON:\n")
        print(cred_json_str)
        print("\n" + "=" * 50)

        print("\n📝 How to use:")
        print("\n1. For Local Development (.env file):")
        print("   Add to AlgoGuide-Backend/.env:")
        print(f"   FIREBASE_CREDENTIALS_JSON='{cred_json_str}'")

        print("\n2. For Cloud Deployment (GitHub Actions, Cloud Run, etc.):")
        print("   Set secret environment variable:")
        print(f"   FIREBASE_CREDENTIALS_JSON={cred_json_str}")

        print("\n3. Alternative (Easier for Local Dev):")
        print(f"   cp {cred_path} AlgoGuide-Backend/firebase-credentials.json")
        print("   (The backend will auto-detect it)")

        print("\n" + "=" * 50)
        print("✓ Copy & paste the JSON string above into your .env or secrets")
        print("=" * 50 + "\n")

    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON file: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
