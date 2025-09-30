#!/usr/bin/env python3
# Test script for Fraud Detection API

import requests
import json
from datetime import datetime

API_BASE = "http://localhost:8000"

def test_fraud_prediction():
    '''Test the fraud prediction endpoint'''

    test_transactions = [
        {
            "transaction_id": "TEST_001",
            "amount": 500.00,
            "transaction_type": "PAYMENT",
            "merchant_category": "grocery", 
            "location": "domestic",
            "customer_id": "C123456",
            "customer_risk_profile": "low",
            "account_age_days": 365
        },
        {
            "transaction_id": "TEST_002", 
            "amount": 25000.00,
            "transaction_type": "CASH_OUT",
            "merchant_category": "atm",
            "location": "international", 
            "customer_id": "C789012",
            "customer_risk_profile": "high",
            "account_age_days": 30,
            "hour": 2
        }
    ]

    for transaction in test_transactions:
        try:
            response = requests.post(f"{API_BASE}/predict", json=transaction)
            result = response.json()

            print(f"Transaction: {transaction['transaction_id']}")
            print(f"Amount: ${transaction['amount']:,.2f}")
            print(f"Risk Score: {result['risk_score']}%")
            print(f"Fraud Prediction: {'YES' if result['is_fraud'] else 'NO'}")
            print(f"Confidence: {result['confidence_level']}")
            print(f"Risk Factors: {', '.join(result['risk_factors'])}")
            print(f"Processing Time: {result['processing_time_ms']}ms")
            print("-" * 50)

        except Exception as e:
            print(f"Error testing {transaction['transaction_id']}: {e}")

def test_system_health():
    '''Test system health and metrics'''
    try:
        # Health check
        health = requests.get(f"{API_BASE}/health").json()
        print(f"System Status: {health['status']}")
        print(f"System Accuracy: {health['accuracy']}")

        # Metrics
        metrics = requests.get(f"{API_BASE}/metrics").json()
        print(f"Total Transactions Today: {metrics['total_transactions_today']:,}")
        print(f"Fraud Detected: {metrics['fraud_detected_today']:,}")
        print(f"Money Saved: ${metrics['money_saved']:,.2f}")

    except Exception as e:
        print(f"Error testing system health: {e}")

if __name__ == "__main__":
    print("🛡️ Testing AI Fraud Detection System")
    print("=" * 50)

    print("\n🔍 Testing Fraud Predictions:")
    test_fraud_prediction()

    print("\n📊 Testing System Health:")
    test_system_health()

    print("\n✅ Testing Complete!")
