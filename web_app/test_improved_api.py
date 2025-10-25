"""
Test script to demonstrate the improved prediction API
"""
import requests
import json

BASE_URL = "http://localhost:5004"

def test_single_prediction():
    """Test single video prediction with detailed analysis"""
    print("=" * 80)
    print("TESTING SINGLE PREDICTION")
    print("=" * 80)
    
    test_titles = [
        "How to Learn Python in 30 Days",
        "Amazing Gaming Compilation 2024",
        "Ultimate Cooking Guide",
        "Simple Recipe Tutorial"
    ]
    
    for title in test_titles:
        print(f"\n📹 Title: {title}")
        print("-" * 80)
        
        response = requests.post(
            f"{BASE_URL}/predict",
            json={"title": title}
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"✅ Predicted Views: {data['prediction']:,}")
            print(f"📊 Percentile Rank: {data['percentile']}%")
            print(f"🎯 Confidence Level: {data['confidence']}")
            print(f"🔑 Keywords Found: {len(data['key_words'])} ({', '.join(data['key_words'][:3])})")
            print(f"📈 Similar Videos: {data['similar_count']}")
            print(f"\n📝 Analysis Preview:")
            # Remove HTML tags for console display
            explanation = data['explanation'].replace('<br>', '\n').replace('<strong>', '').replace('</strong>', '')
            print(explanation[:300] + "...")
        else:
            print(f"❌ Error: {response.status_code}")
        
        print()

def test_bulk_prediction():
    """Test bulk prediction with ranking"""
    print("=" * 80)
    print("TESTING BULK PREDICTION")
    print("=" * 80)
    
    titles = [
        "Top 10 Gaming Moments",
        "Basic Cooking Tutorial",
        "Amazing Cat Videos Compilation",
        "How to Master Python",
        "Ultimate Music Mix 2024"
    ]
    
    print(f"\n📋 Testing {len(titles)} titles...\n")
    
    response = requests.post(
        f"{BASE_URL}/predict_bulk",
        json={"titles": titles}
    )
    
    if response.status_code == 200:
        data = response.json()
        results = data['results']
        
        print(f"{'Rank':<6}{'Title':<40}{'Views':<15}{'Percentile':<12}{'Keywords'}")
        print("-" * 90)
        
        for i, result in enumerate(results, 1):
            percentile_emoji = "🌟" if result['percentile'] >= 70 else "👍" if result['percentile'] >= 40 else "📊"
            print(f"{i:<6}{result['title']:<40}{result['prediction']:>12,}   {percentile_emoji} {result['percentile']:>5.1f}%    {result['key_words_count']} words")
    else:
        print(f"❌ Error: {response.status_code}")
    
    print()

def test_analytics():
    """Test analytics endpoint"""
    print("=" * 80)
    print("TESTING ANALYTICS ENDPOINT")
    print("=" * 80)
    
    response = requests.get(f"{BASE_URL}/analytics")
    
    if response.status_code == 200:
        data = response.json()
        
        print(f"\n🏆 Best Model: {data['model_name']}")
        print(f"📉 RMSE: {data['rmse']:,.2f}")
        print(f"📈 R² Score: {data['r2']:.4f}")
        
        print(f"\n📊 Dataset Statistics:")
        stats = data['dataset_stats']
        print(f"  • Total Videos: {stats['total_videos']:,}")
        print(f"  • View Range: {stats['min_views']:,} to {stats['max_views']:,}")
        print(f"  • Mean Views: {stats['mean_views']:,.0f}")
        print(f"  • Median Views: {stats['median_views']:,.0f}")
        
        print(f"\n🔬 Model Comparison:")
        print(f"{'Model':<25}{'RMSE':<20}{'R² Score'}")
        print("-" * 60)
        for model in data['model_comparison']:
            emoji = "✅" if model['name'] == data['model_name'] else "  "
            print(f"{emoji} {model['name']:<23}{model['rmse']:>12,.2f}    {model['r2']:>8.4f}")
    else:
        print(f"❌ Error: {response.status_code}")
    
    print()

def main():
    """Run all tests"""
    print("\n🚀 YouTube View Predictor - API Test Suite")
    print("=" * 80)
    print("Testing improved real-time prediction with detailed explanations")
    print("=" * 80)
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Server is running!\n")
        else:
            print("⚠️  Server returned unexpected status code\n")
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to server!")
        print("   Make sure the Flask app is running at http://localhost:5004")
        return
    
    # Run tests
    test_single_prediction()
    test_bulk_prediction()
    test_analytics()
    
    print("=" * 80)
    print("✅ All tests completed!")
    print("=" * 80)
    print("\n💡 Try the web interface at: http://localhost:5004")
    print("   Features:")
    print("   • Single video prediction with detailed analysis")
    print("   • Bulk processing with ranking and percentiles")
    print("   • Real-time analytics dashboard")
    print("   • Comprehensive explanations for every prediction")
    print()

if __name__ == "__main__":
    main()
