"""
YouTube Video View Prediction Analysis
=====================================

This script demonstrates predicting YouTube video views based on video titles using various regression algorithms.
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt

def rmse(y_true, y_pred):
    """Calculate Root Mean Square Error"""
    return np.sqrt(mean_squared_error(y_true, y_pred))

def main():
    print("=" * 60)
    print("YouTube Video View Prediction Analysis")
    print("=" * 60)
    
    # Load the dataset
    print("\n1. Loading Dataset...")
    us_videos = pd.read_csv('../data/USvideos.csv')
    print(f"Dataset loaded: {len(us_videos)} videos")
    print(f"Columns: {list(us_videos.columns)}")
    
    # Display basic statistics
    print(f"\nView Count Statistics:")
    print(f"- Min views: {us_videos['views'].min():,}")
    print(f"- Max views: {us_videos['views'].max():,}")
    print(f"- Mean views: {us_videos['views'].mean():.0f}")
    print(f"- Median views: {us_videos['views'].median():.0f}")
    
    print(f"\nSample titles:")
    for i, title in enumerate(us_videos['title'].head(5)):
        print(f"  {i+1}. {title}")
    
    # Feature engineering (simplified for demo)
    print("\n2. Feature Engineering...")
    
    # Simple features from titles
    features = []
    for title in us_videos['title']:
        title_lower = str(title).lower()
        features.append([
            len(title_lower),  # Title length
            title_lower.count(' '),  # Number of words
            title_lower.count('!'),  # Exclamation marks
            title_lower.count('?'),  # Question marks
            1 if 'how' in title_lower else 0,  # Contains "how"
            1 if 'top' in title_lower else 0,  # Contains "top"
            1 if 'best' in title_lower else 0,  # Contains "best"
            1 if any(num in title_lower for num in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10']) else 0,  # Contains numbers
        ])
    
    X = np.array(features)
    y = us_videos['views'].values
    
    feature_names = [
        'Title Length', 'Word Count', 'Exclamation Marks', 'Question Marks',
        'Contains "How"', 'Contains "Top"', 'Contains "Best"', 'Contains Numbers'
    ]
    
    print(f"Features extracted: {X.shape[1]} features")
    print(f"Feature names: {feature_names}")
    
    # Split the data
    print("\n3. Splitting Data...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    print(f"Training set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Train and evaluate models
    print("\n4. Training Models...")
    print("-" * 50)
    
    models = {
        'Linear Regression': LinearRegression(),
        'Ridge Regression': Ridge(alpha=1.0),
        'ElasticNet': ElasticNet(alpha=1.0, random_state=42),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42)
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        # Calculate metrics
        rmse_score = rmse(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {
            'RMSE': rmse_score,
            'R²': r2,
            'Model': model
        }
        
        print(f"  RMSE: {rmse_score:,.0f}")
        print(f"  R² Score: {r2:.4f}")
    
    # Summary of results
    print("\n5. Model Performance Summary")
    print("=" * 60)
    print(f"{'Model':<20} {'RMSE':<15} {'R² Score':<10}")
    print("-" * 50)
    
    # Sort by RMSE (lower is better)
    sorted_results = sorted(results.items(), key=lambda x: x[1]['RMSE'])
    
    for name, metrics in sorted_results:
        print(f"{name:<20} {metrics['RMSE']:>12,.0f} {metrics['R²']:>8.4f}")
    
    best_model = sorted_results[0][0]
    print(f"\nBest performing model: {best_model}")
    
    # Feature importance (for tree-based models)
    print("\n6. Feature Importance Analysis")
    print("-" * 40)
    
    for name, data in results.items():
        if hasattr(data['Model'], 'feature_importances_'):
            print(f"\n{name} Feature Importances:")
            importances = data['Model'].feature_importances_
            for i, importance in enumerate(importances):
                print(f"  {feature_names[i]:<20}: {importance:.4f}")
    
    # Predictions on sample data
    print("\n7. Sample Predictions")
    print("-" * 30)
    
    best_model_obj = results[best_model]['Model']
    sample_indices = np.random.choice(len(X_test), 5, replace=False)
    
    print(f"Using {best_model} for predictions:")
    print(f"{'Actual Views':<15} {'Predicted Views':<18} {'Title'}")
    print("-" * 80)
    
    for idx in sample_indices:
        actual = y_test[idx]
        predicted = best_model_obj.predict(X_test[idx].reshape(1, -1))[0]
        # Get the original title (this is a simplified approach)
        title = us_videos.iloc[idx]['title'][:50] + "..." if len(us_videos.iloc[idx]['title']) > 50 else us_videos.iloc[idx]['title']
        print(f"{actual:<15,.0f} {predicted:<18,.0f} {title}")
    
    print("\n" + "=" * 60)
    print("Analysis Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()