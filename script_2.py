import pandas as pd
import numpy as np
import sqlite3
import json
import pickle
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier, AdaBoostClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, precision_recall_curve
from sklearn.tree import DecisionTreeClassifier
from sklearn.neural_network import MLPClassifier
import warnings
warnings.filterwarnings('ignore')

print("🚀 Building Advanced AI-Powered Fraud Detection System")
print("="*70)

# Set random seed for reproducibility
np.random.seed(42)

def generate_advanced_synthetic_data(n_samples=100000):
    """Generate high-quality synthetic transaction data with sophisticated fraud patterns"""
    
    print(f"🔄 Generating {n_samples:,} high-quality synthetic transactions...")
    
    # Define realistic transaction patterns
    transaction_types = ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN', 'ONLINE_PAYMENT']
    merchant_categories = ['grocery', 'gas', 'restaurant', 'online', 'atm', 'retail', 'entertainment', 
                          'healthcare', 'education', 'travel', 'insurance', 'utilities']
    
    # Fraud probabilities by type (realistic rates)
    fraud_rates = {
        'PAYMENT': 0.002, 'TRANSFER': 0.008, 'CASH_OUT': 0.015, 
        'DEBIT': 0.001, 'CASH_IN': 0.0005, 'ONLINE_PAYMENT': 0.006
    }
    
    data = []
    base_time = datetime(2024, 1, 1)
    
    # Generate diverse customer profiles
    n_customers = 15000
    customer_profiles = {}
    
    print("📊 Creating diverse customer profiles...")
    for i in range(n_customers):
        customer_profiles[f'C{i:07d}'] = {
            'avg_amount': np.random.lognormal(7, 1.8),  # More realistic amounts
            'frequency': np.random.choice(['low', 'medium', 'high'], p=[0.4, 0.45, 0.15]),
            'preferred_types': np.random.choice(transaction_types, size=2, replace=False),
            'risk_profile': np.random.choice(['low', 'medium', 'high'], p=[0.75, 0.20, 0.05]),
            'age_group': np.random.choice(['young', 'middle', 'senior'], p=[0.3, 0.5, 0.2]),
            'location_preference': np.random.choice(['domestic', 'international'], p=[0.85, 0.15]),
            'device_count': int(np.random.randint(1, 5)),
            'account_age_days': int(np.random.randint(30, 2000))
        }
    
    print("💳 Generating transactions with advanced fraud patterns...")
    fraud_count = 0
    
    for i in range(n_samples):
        # Select customer and profile
        customer = f'C{np.random.randint(0, n_customers):07d}'
        profile = customer_profiles[customer]
        
        # Generate realistic timestamp with patterns
        days_offset = int(np.random.randint(0, 365))
        
        # Time-based fraud patterns
        if np.random.random() < 0.3:  # 30% chance of peak hours
            hour_offset = int(np.random.choice([9, 10, 11, 14, 15, 16, 17, 18, 19, 20]))
        else:
            hour_offset = int(np.random.randint(0, 24))
            
        minute_offset = int(np.random.randint(0, 60))
        second_offset = int(np.random.randint(0, 60))
        
        timestamp = base_time + timedelta(
            days=days_offset, hours=hour_offset, 
            minutes=minute_offset, seconds=second_offset
        )
        
        # Transaction type selection with customer preference
        if np.random.random() < 0.7:  # 70% chance of preferred type
            transaction_type = np.random.choice(profile['preferred_types'])
        else:
            transaction_type = np.random.choice(transaction_types)
        
        # Advanced amount generation based on multiple factors
        base_amount = profile['avg_amount']
        
        # Apply various multipliers
        time_multiplier = 1.0
        if timestamp.weekday() >= 5:  # Weekend
            time_multiplier *= 1.2
        if hour_offset >= 22 or hour_offset <= 6:  # Night transactions
            time_multiplier *= 1.5
        
        # Frequency-based variation
        freq_multiplier = {'low': 0.8, 'medium': 1.0, 'high': 1.3}[profile['frequency']]
        
        # Age group spending patterns
        age_multiplier = {'young': 0.7, 'middle': 1.2, 'senior': 0.9}[profile['age_group']]
        
        final_amount = base_amount * time_multiplier * freq_multiplier * age_multiplier
        final_amount *= np.random.lognormal(0, 0.6)  # Add randomness
        final_amount = max(1, min(final_amount, 150000))  # Cap amount
        
        # Generate realistic account balances
        old_balance_orig = np.random.lognormal(9, 2.5)
        
        # Balance calculations based on transaction type
        if transaction_type in ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'ONLINE_PAYMENT']:
            new_balance_orig = max(0, old_balance_orig - final_amount)
        else:
            new_balance_orig = old_balance_orig + final_amount
            
        old_balance_dest = np.random.lognormal(8, 2)
        if transaction_type in ['PAYMENT', 'TRANSFER', 'CASH_IN', 'ONLINE_PAYMENT']:
            new_balance_dest = old_balance_dest + final_amount
        else:
            new_balance_dest = old_balance_dest
        
        # Advanced fraud probability calculation
        base_fraud_prob = fraud_rates[transaction_type]
        fraud_multiplier = 1.0
        
        # Multiple fraud indicators
        fraud_indicators = 0
        
        # High amount indicator
        if final_amount > 20000:
            fraud_multiplier *= 4
            fraud_indicators += 1
        elif final_amount > 10000:
            fraud_multiplier *= 2.5
            fraud_indicators += 1
        
        # Time-based indicators
        if timestamp.weekday() >= 5 and (hour_offset >= 22 or hour_offset <= 6):
            fraud_multiplier *= 2.5
            fraud_indicators += 1
        elif hour_offset >= 1 and hour_offset <= 5:
            fraud_multiplier *= 3
            fraud_indicators += 1
        
        # Customer risk profile
        if profile['risk_profile'] == 'high':
            fraud_multiplier *= 6
            fraud_indicators += 1
        elif profile['risk_profile'] == 'medium':
            fraud_multiplier *= 2
        
        # Balance-related suspicious patterns
        balance_ratio = final_amount / (old_balance_orig + 1)
        if balance_ratio > 0.9:  # Using most of balance
            fraud_multiplier *= 2
            fraud_indicators += 1
        
        # Round amount patterns (common in fraud)
        if final_amount % 1000 == 0 or final_amount % 500 == 0:
            fraud_multiplier *= 1.8
            fraud_indicators += 1
        
        # International transactions
        location = profile['location_preference']
        if location == 'international':
            fraud_multiplier *= 1.5
            fraud_indicators += 1
        
        # Account age factor
        if profile['account_age_days'] < 90:  # New accounts
            fraud_multiplier *= 2
            fraud_indicators += 1
        
        # Calculate final fraud probability
        final_fraud_prob = min(base_fraud_prob * fraud_multiplier, 0.4)
        is_fraud = np.random.random() < final_fraud_prob
        
        # Enhanced fraud patterns for actual fraudulent transactions
        if is_fraud:
            fraud_count += 1
            
            # Common fraud patterns
            if np.random.random() < 0.4:  # Zero destination balance
                old_balance_dest = 0
                new_balance_dest = 0
                
            if np.random.random() < 0.5:  # Round amounts
                final_amount = round(final_amount, -2)
                
            if np.random.random() < 0.3:  # Drain account
                new_balance_orig = 0
        
        # Select merchant category with realistic patterns
        if transaction_type == 'CASH_OUT':
            merchant_category = 'atm'
        elif transaction_type == 'ONLINE_PAYMENT':
            merchant_category = np.random.choice(['online', 'entertainment', 'retail'])
        else:
            merchant_category = np.random.choice(merchant_categories)
        
        # Additional features for ML
        transaction = {
            'transaction_id': f'TXN{i+1:08d}',
            'step': i + 1,
            'type': transaction_type,
            'amount': round(final_amount, 2),
            'nameOrig': customer,
            'oldbalanceOrg': round(old_balance_orig, 2),
            'newbalanceOrig': round(new_balance_orig, 2),
            'nameDest': f'M{np.random.randint(1000000, 9999999)}',
            'oldbalanceDest': round(old_balance_dest, 2),
            'newbalanceDest': round(new_balance_dest, 2),
            'isFraud': int(is_fraud),
            'timestamp': timestamp.isoformat(),
            'hour': hour_offset,
            'day_of_week': timestamp.weekday(),
            'month': timestamp.month,
            'merchant_category': merchant_category,
            'location': location,
            'customer_risk_profile': profile['risk_profile'],
            'customer_frequency': profile['frequency'],
            'customer_age_group': profile['age_group'],
            'account_age_days': profile['account_age_days'],
            'device_count': profile['device_count'],
            'fraud_indicators_count': fraud_indicators,
            'is_weekend': int(timestamp.weekday() >= 5),
            'is_night': int(hour_offset >= 22 or hour_offset <= 6),
            'is_business_hours': int(9 <= hour_offset <= 17),
            'amount_rounded': int(final_amount % 100 == 0 or final_amount % 500 == 0)
        }
        
        data.append(transaction)
        
        if (i + 1) % 25000 == 0:
            print(f"   ✅ Generated {i + 1:,} transactions ({fraud_count} fraudulent)")
    
    df = pd.DataFrame(data)
    
    print(f"\n🎯 Synthetic Data Generation Complete!")
    print(f"   📊 Total transactions: {len(df):,}")
    print(f"   🚨 Fraudulent transactions: {df['isFraud'].sum():,} ({df['isFraud'].mean()*100:.3f}%)")
    print(f"   ✅ Legitimate transactions: {(df['isFraud'] == 0).sum():,} ({(1-df['isFraud'].mean())*100:.3f}%)")
    
    return df

# Generate the advanced dataset
fraud_data = generate_advanced_synthetic_data(100000)

# Save the raw dataset
fraud_data.to_csv('advanced_fraud_dataset.csv', index=False)
print(f"💾 Dataset saved as 'advanced_fraud_dataset.csv'")

print(f"\n📈 Dataset Overview:")
print(fraud_data.head())
print(f"\n📊 Transaction Type Distribution:")
print(fraud_data['type'].value_counts())
print(f"\n🏪 Merchant Category Distribution:")
print(fraud_data['merchant_category'].value_counts())
print(f"\n⚠️ Fraud by Transaction Type:")
fraud_by_type = fraud_data.groupby('type')['isFraud'].agg(['count', 'sum', 'mean']).round(4)
fraud_by_type.columns = ['Total', 'Fraud_Count', 'Fraud_Rate']
print(fraud_by_type)