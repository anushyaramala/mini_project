import pandas as pd
import numpy as np
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Define keyword categories with associated popularity multipliers
keyword_multipliers = {
    # High engagement words
    'Ultimate': 2.5, 'Best': 2.2, 'Top': 2.3, 'Amazing': 2.0, 'Incredible': 1.9,
    'How to': 1.8, 'Tutorial': 1.6, 'Guide': 1.5, 'Tips': 1.4, 'Tricks': 1.4,
    'Secrets': 1.7, 'Hacks': 1.6, 'Compilation': 1.5, 'Review': 1.3,
    
    # Topic-based multipliers
    'Python': 1.6, 'JavaScript': 1.5, 'Gaming': 1.9, 'Music': 1.7,
    'Cooking': 1.4, 'Travel': 1.5, 'Tech': 1.6, 'Health': 1.3,
    'Art': 1.2, 'Sports': 1.8, 'Comedy': 2.0, 'Entertainment': 1.7,
    
    # Trending modifiers
    '2024': 1.3, 'New': 1.2, 'Latest': 1.2, 'Trending': 1.8,
    'Viral': 2.1, 'Epic': 1.7, 'Crazy': 1.6, 'Funny': 1.9
}

# Base view counts for different video types
base_views = {
    'educational': 50000,
    'entertainment': 150000,
    'gaming': 200000,
    'music': 300000,
    'comedy': 250000,
    'tech': 80000,
    'lifestyle': 100000
}

# Generate sample video titles with realistic view correlations
def generate_title_with_views():
    """Generate a title and calculate realistic view count based on keywords"""
    
    # Define title patterns
    patterns = [
        lambda: f"{random.choice(list(keyword_multipliers.keys()))} {random.choice(['Python', 'JavaScript', 'Gaming', 'Music', 'Cooking'])} {random.choice(['Tutorial', 'Guide', 'Tips', 'Compilation'])}",
        lambda: f"How to {random.choice(['Learn', 'Master', 'Understand'])} {random.choice(['Python', 'JavaScript', 'Gaming', 'Music', 'Cooking'])} in {random.choice(['30', '7', '10', '60'])} Days",
        lambda: f"{random.choice(['Top', 'Best'])} {random.choice(['10', '5', '20'])} {random.choice(['Gaming', 'Music', 'Travel', 'Tech', 'Food'])} {random.choice(['Moments', 'Destinations', 'Songs', 'Gadgets', 'Recipes'])} {random.choice(['2024', ''])}",
        lambda: f"{random.choice(['Amazing', 'Incredible', 'Epic', 'Crazy'])} {random.choice(['Cat', 'Dog', 'Baby', 'Animal'])} {random.choice(['Videos', 'Moments', 'Compilation'])}",
        lambda: f"{random.choice(['Ultimate', 'Complete', 'Comprehensive'])} {random.choice(['Python', 'JavaScript', 'Cooking', 'Fitness', 'Photography'])} {random.choice(['Guide', 'Tutorial', 'Course'])}",
        lambda: f"{random.choice(['Funny', 'Comedy', 'Hilarious'])} {random.choice(['Moments', 'Videos', 'Compilation', 'Fails'])}",
        lambda: f"{random.choice(['Gaming', 'Music', 'Sports', 'Tech'])} {random.choice(['Highlights', 'Best Moments', 'Compilation', 'Review'])}",
    ]
    
    # Generate title
    title = random.choice(patterns)()
    
    # Calculate base views
    video_type = random.choice(list(base_views.keys()))
    base = base_views[video_type]
    
    # Apply keyword multipliers
    multiplier = 1.0
    for keyword, mult in keyword_multipliers.items():
        if keyword.lower() in title.lower():
            multiplier *= mult
    
    # Add some randomness (log-normal distribution)
    random_factor = np.random.lognormal(0, 0.5)
    
    # Calculate final views
    views = int(base * multiplier * random_factor)
    
    # Clip to reasonable range
    views = np.clip(views, 1000, 50000000)
    
    return title, views

# Generate dataset
num_videos = 500
titles = []
views_list = []

for i in range(num_videos):
    title, views = generate_title_with_views()
    titles.append(title)
    views_list.append(views)

# Generate sample descriptions (simplified for this example)
descriptions = []
for title in titles:
    desc = f"This video is about {title.lower()}. It contains valuable information and entertainment for viewers."
    descriptions.append(desc)

# Create other required columns (simplified)
video_ids = [f"vid_{i:06d}" for i in range(len(titles))]
trending_dates = ["2024.01.01"] * len(titles)
tags = ["education|tutorial"] * len(titles)
category_ids = [22] * len(titles)  # Education category
publish_times = ["2024-01-01T10:00:00.000Z"] * len(titles)

# Create DataFrame
data = {
    'video_id': video_ids,
    'trending_date': trending_dates,
    'title': titles,
    'channel_title': ['Sample Channel'] * len(titles),
    'category_id': category_ids,
    'publish_time': publish_times,
    'tags': tags,
    'views': views_list,
    'likes': (np.array(views_list) * 0.05).astype(int),  # Approximate 5% like rate
    'dislikes': (np.array(views_list) * 0.01).astype(int),  # Approximate 1% dislike rate
    'comment_count': (np.array(views_list) * 0.02).astype(int),  # Approximate 2% comment rate
    'thumbnail_link': ['https://sample.com/thumb.jpg'] * len(titles),
    'comments_disabled': [False] * len(titles),
    'ratings_disabled': [False] * len(titles),
    'video_error_or_removed': [False] * len(titles),
    'description': descriptions
}

# Create DataFrame and save to CSV
df = pd.DataFrame(data)
df.to_csv('../data/USvideos.csv', index=False)

print(f"Sample dataset created with {len(df)} rows")
print("Columns:", list(df.columns))
print("\nFirst few rows:")
print(df[['title', 'views']].head(10))
print(f"\nView count statistics:")
print(f"Min views: {df['views'].min():,}")
print(f"Max views: {df['views'].max():,}")
print(f"Mean views: {df['views'].mean():.0f}")
print(f"Median views: {df['views'].median():.0f}")