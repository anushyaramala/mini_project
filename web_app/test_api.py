import requests
import json

# Test the prediction API
url = 'http://localhost:5004/predict'

# Sample video titles to test
test_titles = [
    "How to Learn Python in 30 Days",
    "Amazing Cat Videos Compilation",
    "Top 10 Travel Destinations 2024",
    "Cooking Recipes for Beginners"
]

print("Testing YouTube View Predictor API...")
print("=" * 50)

for title in test_titles:
    data = {'title': title}
    headers = {'Content-Type': 'application/json'}
    
    try:
        response = requests.post(url, data=json.dumps(data), headers=headers)
        result = response.json()
        
        if 'error' in result:
            print(f"Error for '{title}': {result['error']}")
        else:
            print(f"Title: {result['title']}")
            print(f"Predicted Views: {result['prediction']:,}")
            print("-" * 30)
    except Exception as e:
        print(f"Failed to get prediction for '{title}': {e}")

print("\nAPI test completed!")