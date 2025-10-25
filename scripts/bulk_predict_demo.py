import requests
import json

# Test the bulk prediction API
url = 'http://localhost:5004/predict_bulk'

# Sample video titles to test
test_titles = [
    "How to Learn Python in 30 Days",
    "Amazing Cat Videos Compilation",
    "Top 10 Travel Destinations 2024",
    "Cooking Recipes for Beginners",
    "Machine Learning Tutorial for Beginners",
    "Funny Dog Moments Compilation",
    "Best Gaming Setup 2024",
    "DIY Home Improvement Projects",
    "Music Concert Live Performance",
    "Science Experiments at Home"
]

print("Testing YouTube View Predictor Bulk API...")
print("=" * 50)

data = {'titles': test_titles}
headers = {'Content-Type': 'application/json'}

try:
    response = requests.post(url, data=json.dumps(data), headers=headers)
    result = response.json()
    
    if 'error' in result:
        print(f"Error: {result['error']}")
    else:
        print(f"Successfully predicted views for {len(result['results'])} videos:\n")
        print(f"{'Title':<40} {'Predicted Views':<15}")
        print("-" * 60)
        for item in result['results']:
            # Truncate title for display
            title = item['title'][:37] + "..." if len(item['title']) > 37 else item['title']
            print(f"{title:<40} {item['prediction']:,}")
            
        # Calculate and display statistics
        predictions = [item['prediction'] for item in result['results']]
        avg_views = sum(predictions) / len(predictions)
        max_views = max(predictions)
        min_views = min(predictions)
        
        print("\n" + "=" * 60)
        print("STATISTICS")
        print("=" * 60)
        print(f"Average predicted views: {avg_views:,.0f}")
        print(f"Highest predicted views: {max_views:,}")
        print(f"Lowest predicted views: {min_views:,}")
        
except Exception as e:
    print(f"Failed to get predictions: {e}")

print("\nBulk API test completed!")