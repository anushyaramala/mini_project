import requests
import json

# Test the analytics API
url = 'http://localhost:5004/analytics'

print("Retrieving YouTube View Predictor Analytics...")
print("=" * 50)

try:
    response = requests.get(url)
    result = response.json()
    
    if 'error' in result:
        print(f"Error: {result['error']}")
    else:
        print("MODEL PERFORMANCE")
        print("=" * 30)
        print(f"Best Model: {result['model_name']}")
        print(f"RMSE: {result['rmse']:,.2f}")
        print(f"R² Score: {result['r2']:.4f}")
        
        print("\nMODEL COMPARISON")
        print("=" * 30)
        print(f"{'Model':<25} {'RMSE':<15} {'R² Score':<10}")
        print("-" * 50)
        for model in result['model_comparison']:
            print(f"{model['name']:<25} {model['rmse']:>12,.0f} {model['r2']:>8.4f}")
        
        print("\nDATASET STATISTICS")
        print("=" * 30)
        stats = result['dataset_stats']
        print(f"Total Videos: {stats['total_videos']:,}")
        print(f"Min Views: {stats['min_views']:,}")
        print(f"Max Views: {stats['max_views']:,}")
        print(f"Mean Views: {stats['mean_views']:,.0f}")
        print(f"Median Views: {stats['median_views']:,.0f}")
        
        if 'feature_importance' in result and result['feature_importance']:
            print("\nTOP FEATURES")
            print("=" * 30)
            print(f"{'Feature':<20} {'Importance':<10}")
            print("-" * 30)
            for feature in result['feature_importance'][:10]:
                print(f"{feature['feature']:<20} {feature['importance']:.4f}")
        
        print("\nAnalytics retrieval completed!")
        
except Exception as e:
    print(f"Failed to retrieve analytics: {e}")