"""
Firebase Admin SDK Initialization

This module handles Firebase initialization for the backend.
It supports three credential methods:
1. Service Account JSON file (firebase-credentials.json)
2. Environment variables (FIREBASE_CREDENTIALS_JSON)
3. Google Application Default Credentials (deployed to GCP, Firebase Hosting, Cloud Run, etc.)
"""

import firebase_admin
from firebase_admin import credentials, firestore
import os
import json
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

def initialize_firebase_admin():
    """
    Initialize Firebase Admin SDK with proper credential handling.
    
    Returns:
        firestore.Client: Firestore database client
    """
    # Don't reinitialize if already done
    if firebase_admin._apps:
        return firestore.client()

    cred = None
    init_method = None

    # Method 1: Try environment variable (FIREBASE_CREDENTIALS_JSON)
    credentials_json_str = os.getenv('FIREBASE_CREDENTIALS_JSON')
    if credentials_json_str:
        try:
            cred_dict = json.loads(credentials_json_str)
            cred = credentials.Certificate(cred_dict)
            init_method = "Environment Variable (FIREBASE_CREDENTIALS_JSON)"
            print(f"✓ Firebase initialized via {init_method}")
        except Exception as e:
            print(f"✗ Failed to parse FIREBASE_CREDENTIALS_JSON: {e}")
            cred = None

    # Method 2: Try credentials file (firebase-credentials.json)
    if not cred:
        cred_path = Path("firebase-credentials.json")
        if cred_path.exists():
            try:
                with open(cred_path, 'r') as f:
                    cred_dict = json.load(f)
                
                # Check for placeholder values
                if _is_placeholder_credentials(cred_dict):
                    print("⚠ firebase-credentials.json contains placeholder values")
                    cred = None
                else:
                    cred = credentials.Certificate(cred_dict)
                    init_method = "Service Account File (firebase-credentials.json)"
                    print(f"✓ Firebase initialized via {init_method}")
            except Exception as e:
                print(f"✗ Error reading firebase-credentials.json: {e}")
                cred = None

    # Method 3: Use Google Application Default Credentials (GCP, Firebase Hosting, Cloud Run, etc.)
    if not cred:
        try:
            # This will use credentials from:
            # - GOOGLE_APPLICATION_CREDENTIALS environment variable
            # - Service account on GCP instances (Compute Engine, Cloud Run, etc.)
            # - Application Default Credentials on local gcloud config
            cred = credentials.ApplicationDefault()
            init_method = "Google Application Default Credentials"
            print(f"✓ Firebase initialized via {init_method}")
        except Exception as e:
            print(f"⚠ Could not use Application Default Credentials: {e}")
            # Fall back to unauthenticated initialization
            print("⚠ Initializing Firebase without credentials (emulator/development mode)")
            cred = None

    # Initialize the Firebase app
    try:
        if cred:
            firebase_admin.initialize_app(cred)
        else:
            # Unauthenticated initialization
            firebase_admin.initialize_app()
            print("⚠ Firebase initialized in development mode (no credentials)")
    except Exception as e:
        print(f"✗ Error initializing Firebase: {e}")
        raise

    # Return Firestore client
    db = firestore.client()
    print(f"✓ Firestore client ready")
    return db


def _is_placeholder_credentials(cred_dict: dict) -> bool:
    """
    Check if credentials contain placeholder values (not real credentials).
    
    Args:
        cred_dict: Parsed Firebase credentials dictionary
    
    Returns:
        bool: True if placeholder values are detected, False otherwise
    """
    placeholder_indicators = [
        'YOUR_PRIVATE_KEY_HERE',
        'YOUR_PRIVATE_KEY_ID_HERE',
        'YOUR_PROJECT_ID_HERE',
        'placeholder',
        'example',
        '***',
    ]
    
    cred_str = json.dumps(cred_dict).lower()
    return any(indicator.lower() in cred_str for indicator in placeholder_indicators)


# Initialize on module import (optional - can also be called explicitly)
# Uncomment the line below if you want automatic initialization on import
# db = initialize_firebase_admin()
