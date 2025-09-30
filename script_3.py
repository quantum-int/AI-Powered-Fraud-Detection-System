# Advanced Feature Engineering and Model Training

def advanced_feature_engineering(df):
    """Advanced feature engineering for high-accuracy fraud detection"""
    
    print("🔧 Advanced Feature Engineering...")
    df = df.copy()
    
    # Convert timestamp to datetime
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Time-based advanced features
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
    df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
    df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
    df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
    df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
    
    # Advanced amount features
    df['amount_log'] = np.log1p(df['amount'])
    df['amount_sqrt'] = np.sqrt(df['amount'])
    df['amount_square'] = df['amount'] ** 2
    df['amount_percentile'] = df['amount'].rank(pct=True)
    
    # Balance-based advanced features
    df['balance_diff_orig'] = df['oldbalanceOrg'] - df['newbalanceOrig']
    df['balance_diff_dest'] = df['newbalanceDest'] - df['oldbalanceDest']
    df['balance_ratio_orig'] = df['newbalanceOrig'] / (df['oldbalanceOrg'] + 1)
    df['balance_ratio_dest'] = df['newbalanceDest'] / (df['oldbalanceDest'] + 1)
    
    # Transaction velocity features (amount-based patterns)
    df['amount_to_orig_balance'] = df['amount'] / (df['oldbalanceOrg'] + 1)
    df['amount_to_dest_balance'] = df['amount'] / (df['oldbalanceDest'] + 1)
    
    # Suspicion indicators
    df['zero_balance_after'] = (df['newbalanceOrig'] == 0).astype(int)
    df['zero_balance_before_dest'] = (df['oldbalanceDest'] == 0).astype(int)
    df['balance_error_orig'] = ((df['oldbalanceOrg'] - df['amount']) != df['newbalanceOrig']).astype(int)
    df['balance_error_dest'] = ((df['oldbalanceDest'] + df['amount']) != df['newbalanceDest']).astype(int)
    
    # High-value transaction indicators
    df['very_high_amount'] = (df['amount'] > df['amount'].quantile(0.99)).astype(int)
    df['high_amount'] = (df['amount'] > df['amount'].quantile(0.95)).astype(int)
    df['medium_amount'] = (df['amount'] > df['amount'].quantile(0.75)).astype(int)
    
    # Customer behavior aggregates
    customer_agg = df.groupby('nameOrig').agg({
        'amount': ['mean', 'std', 'min', 'max', 'count'],
        'isFraud': 'sum',
        'fraud_indicators_count': 'mean'
    })
    customer_agg.columns = ['_'.join(col) for col in customer_agg.columns]
    customer_agg = customer_agg.add_prefix('customer_')
    customer_agg.reset_index(inplace=True)
    
    # Merge customer aggregates
    df = df.merge(customer_agg, left_on='nameOrig', right_on='nameOrig', how='left')
    
    # Fill NaN values
    for col in ['customer_amount_std']:
        if col in df.columns:
            df[col] = df[col].fillna(0)
    
    # Deviation from customer normal behavior
    if 'customer_amount_mean' in df.columns:
        df['amount_deviation'] = abs(df['amount'] - df['customer_amount_mean']) / (df['customer_amount_std'] + 1)
        df['amount_z_score'] = (df['amount'] - df['customer_amount_mean']) / (df['customer_amount_std'] + 1)
    
    # Merchant/destination analysis
    dest_agg = df.groupby('nameDest').agg({
        'amount': ['mean', 'count'],
        'isFraud': 'mean'
    })
    dest_agg.columns = ['dest_amount_mean', 'dest_transaction_count', 'dest_fraud_rate']
    dest_agg.reset_index(inplace=True)
    
    df = df.merge(dest_agg, on='nameDest', how='left')
    df['dest_fraud_rate'] = df['dest_fraud_rate'].fillna(0)
    
    # Encode categorical variables
    encoders = {}
    categorical_cols = ['type', 'merchant_category', 'location', 'customer_risk_profile', 
                       'customer_frequency', 'customer_age_group']
    
    for col in categorical_cols:
        le = LabelEncoder()
        df[f'{col}_encoded'] = le.fit_transform(df[col])
        encoders[col] = le
    
    print(f"   ✅ Feature engineering complete. Shape: {df.shape}")
    print(f"   ✅ Added {df.shape[1] - fraud_data.shape[1]} new features")
    
    return df, encoders

# Apply advanced feature engineering
enhanced_data, feature_encoders = advanced_feature_engineering(fraud_data)

# Select features for modeling (carefully chosen for maximum predictive power)
feature_columns = [
    # Core transaction features
    'amount', 'amount_log', 'amount_sqrt', 'amount_percentile',
    'oldbalanceOrg', 'newbalanceOrig', 'oldbalanceDest', 'newbalanceDest',
    
    # Balance-based features
    'balance_diff_orig', 'balance_diff_dest', 'balance_ratio_orig', 'balance_ratio_dest',
    'amount_to_orig_balance', 'amount_to_dest_balance',
    
    # Time features
    'hour', 'day_of_week', 'month', 'hour_sin', 'hour_cos', 'day_sin', 'day_cos',
    'is_weekend', 'is_night', 'is_business_hours',
    
    # Encoded categorical features
    'type_encoded', 'merchant_category_encoded', 'location_encoded',
    'customer_risk_profile_encoded', 'customer_frequency_encoded', 'customer_age_group_encoded',
    
    # Suspicion indicators
    'zero_balance_after', 'zero_balance_before_dest', 'balance_error_orig', 'balance_error_dest',
    'very_high_amount', 'high_amount', 'amount_rounded', 'fraud_indicators_count',
    
    # Customer behavior features
    'account_age_days', 'device_count',
    'customer_amount_mean', 'customer_amount_std', 'customer_amount_count', 'customer_isFraud_sum',
    
    # Merchant features
    'dest_fraud_rate', 'dest_transaction_count',
    
    # Advanced derived features
    'amount_deviation', 'amount_z_score'
]

# Prepare data for modeling
X = enhanced_data[feature_columns].fillna(0)
y = enhanced_data['isFraud']

print(f"\n📊 Model Training Preparation:")
print(f"   Feature matrix shape: {X.shape}")
print(f"   Target distribution: Fraud: {y.sum():,} ({y.mean()*100:.3f}%), Legitimate: {(y==0).sum():,} ({(1-y.mean())*100:.3f}%)")

# Split data with stratification
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"   Training set: {X_train.shape[0]:,} samples (Fraud: {y_train.sum():,})")
print(f"   Test set: {X_test.shape[0]:,} samples (Fraud: {y_test.sum():,})")

# Scale features for algorithms that need it
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"\n✅ Data preparation complete. Ready for advanced model training...")
print(f"   📈 {len(feature_columns)} features engineered")
print(f"   🎯 Targeting 94%+ accuracy with ensemble methods")