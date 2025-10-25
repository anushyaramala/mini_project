import os
import sys
import nltk
import pandas as pd
import numpy as np
import re
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
from scipy.sparse import csr_matrix
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, Ridge, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score
from flask import Flask, render_template, request, jsonify
import json

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

app = Flask(__name__, template_folder='templates')

# Global variables for model and vectorizer
model = None
vocabulary = {}
feature_names = []
model_results = {}
X_test_data = None
y_test_data = None
model_name = ""

def rmse(y_true, y_pred):
    """Calculate Root Mean Square Error"""
    return np.sqrt(mean_squared_error(y_true, y_pred))

def preprocess_title(title):
    """Preprocess a single title for prediction"""
    # Convert to lowercase
    title = str(title).lower()
    
    # Remove numbers
    title = re.sub(r'\d+', '', title)
    
    # Remove links
    title = re.sub(r'http[s]?://\S+', '', title)
    
    # Remove punctuation
    punctuations = '''!()-[]{};:'"\\,<>./?@#$%^&*_~'''
    no_punct = ""
    for char in title:
        if char not in punctuations:
            no_punct = no_punct + char
    title = no_punct
    
    # Stemming
    stemmer = PorterStemmer()
    tokens = word_tokenize(title)
    stemmed_title = ""
    for word in tokens:
        stemmed_word = stemmer.stem(word)
        stemmed_title += stemmed_word + " "
    
    # Tokenize and remove stopwords
    stop_words = set(stopwords.words('english'))
    tokenized = word_tokenize(stemmed_title)
    filtered_tokens = [i for i in tokenized if not i in stop_words]
    
    return filtered_tokens

def create_feature_vector(tokens, original_title):
    """Create feature vector from tokens using the trained vocabulary"""
    # Create bag-of-words features
    bow_features = np.zeros(len(vocabulary))
    for word in tokens:
        if word in vocabulary:
            bow_features[vocabulary[word]] = 1
    
    # Additional features (must match training)
    title_length = len(tokens)  # Number of words
    title_char_length = len(original_title)  # Number of characters
    capital_count = sum(1 for c in original_title if c.isupper())  # Capital letters
    unique_word_count = len(set(tokens))  # Unique words
    
    # Combine all features
    feature_vector = np.hstack([
        bow_features,
        [title_length, title_char_length, capital_count, unique_word_count]
    ])
    
    return feature_vector.reshape(1, -1)

def generate_prediction_explanation(title, prediction, percentile, key_words_count, similar_videos, all_views, model_name):
    """Generate detailed explanation for the prediction"""
    explanation = []
    
    # Overall prediction summary
    explanation.append(f"<strong>Prediction Analysis for: '{title}'</strong><br>")
    explanation.append(f"<br><strong>Predicted Views:</strong> {int(prediction):,} views<br>")
    
    # Percentile analysis
    if percentile >= 80:
        explanation.append(f"<br>🌟 <strong>Performance Outlook:</strong> Excellent! This title is predicted to perform in the top {100-percentile:.0f}% of videos.")
    elif percentile >= 60:
        explanation.append(f"<br>👍 <strong>Performance Outlook:</strong> Above Average! This title is predicted to perform better than {percentile:.0f}% of videos.")
    elif percentile >= 40:
        explanation.append(f"<br>📊 <strong>Performance Outlook:</strong> Average performance expected, ranking around the {percentile:.0f}th percentile.")
    else:
        explanation.append(f"<br>📉 <strong>Performance Outlook:</strong> Below average performance predicted. Consider revising the title for better engagement.")
    
    # Key words analysis
    explanation.append(f"<br><br><strong>Title Analysis:</strong>")
    if key_words_count >= 3:
        explanation.append(f"<br>✓ Your title contains {key_words_count} relevant keywords recognized by our model, indicating good optimization.")
    elif key_words_count >= 1:
        explanation.append(f"<br>⚠ Your title contains {key_words_count} relevant keywords. Consider adding more descriptive terms to improve visibility.")
    else:
        explanation.append(f"<br>⚠ Your title has very few recognized keywords. Try using more popular or trending terms.")
    
    # Similar videos comparison
    if len(similar_videos) > 0:
        explanation.append(f"<br><br><strong>Market Context:</strong>")
        explanation.append(f"<br>• We found {len(similar_videos)} similar videos in our dataset with comparable view counts.")
        explanation.append(f"<br>• This suggests your predicted performance is based on real market data.")
    
    # Dataset context
    explanation.append(f"<br><br><strong>Dataset Context:</strong>")
    explanation.append(f"<br>• Dataset range: {int(all_views.min()):,} to {int(all_views.max()):,} views")
    explanation.append(f"<br>• Average video performance: {int(all_views.mean()):,} views")
    explanation.append(f"<br>• Median video performance: {int(all_views.median()):,} views")
    
    # Model information
    explanation.append(f"<br><br><strong>Model Information:</strong>")
    explanation.append(f"<br>• Prediction Model: {model_name}")
    explanation.append(f"<br>• Analysis Method: Natural Language Processing with Machine Learning")
    
    # Recommendations
    explanation.append(f"<br><br><strong>Recommendations:</strong>")
    if percentile < 50:
        explanation.append(f"<br>• Try incorporating trending keywords or topics")
        explanation.append(f"<br>• Make your title more specific and descriptive")
        explanation.append(f"<br>• Consider using numbers or compelling adjectives (e.g., 'Top 10', 'Ultimate', 'Best')")
    else:
        explanation.append(f"<br>• Your title shows good potential! Ensure your content matches the title's promise.")
        explanation.append(f"<br>• Focus on quality content and thumbnail to maximize the predicted performance.")
    
    return '<br>'.join(explanation)

def train_model():
    """Train the model with the dataset"""
    global model, vocabulary, feature_names, model_results, X_test_data, y_test_data, model_name
    
    # Check if dataset exists
    dataset_path = '../data/USvideos.csv'
    if not os.path.exists(dataset_path):
        print(f"Dataset '{dataset_path}' not found!")
        print("Creating sample dataset...")
        # Execute the create_sample_data.py script
        import sys
        sys.path.append('../scripts')
        import create_sample_data
    
    # Load dataset
    us_videos = pd.read_csv(dataset_path)
    views = list(us_videos["views"])
    titles = list(us_videos["title"])
    
    print(f"Loaded {len(titles)} videos for training")
    print(f"View range: {min(views):,} to {max(views):,}")
    
    # Preprocess titles
    processed_titles = []
    for title in titles:
        tokens = preprocess_title(title)
        processed_titles.append(tokens)
    
    # Create vocabulary with minimum frequency threshold
    word_freq = {}
    for title_tokens in processed_titles:
        for word in title_tokens:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Filter words that appear at least twice
    min_frequency = 2
    vocabulary = {}
    for word, freq in word_freq.items():
        if freq >= min_frequency:
            vocabulary[word] = len(vocabulary)
    
    print(f"Vocabulary size: {len(vocabulary)} words (min frequency: {min_frequency})")
    
    # Create feature matrix
    indptr = [0]
    indices = []
    traindata = []
    
    for title_tokens in processed_titles:
        for word in title_tokens:
            if word in vocabulary:
                index = vocabulary[word]
                indices.append(index)
                traindata.append(1)
        indptr.append(len(indices))
    
    # Create matrix
    matrix = csr_matrix((traindata, indices, indptr), dtype=float).toarray()
    
    # Add additional features
    # Feature 1: Title length (number of words)
    title_lengths = np.array([len(tokens) for tokens in processed_titles]).reshape(-1, 1)
    
    # Feature 2: Title length (number of characters)
    title_char_lengths = np.array([len(title) for title in titles]).reshape(-1, 1)
    
    # Feature 3: Number of capital letters
    capital_counts = np.array([sum(1 for c in title if c.isupper()) for title in titles]).reshape(-1, 1)
    
    # Feature 4: Number of unique words
    unique_word_counts = np.array([len(set(tokens)) for tokens in processed_titles]).reshape(-1, 1)
    
    # Combine all features
    matrix = np.hstack([matrix, title_lengths, title_char_lengths, capital_counts, unique_word_counts])
    
    print(f"Feature matrix shape: {matrix.shape}")
    
    # Apply log transformation to views for better model performance
    views_array = np.array(views)
    log_views = np.log1p(views_array)  # log(1 + x) to handle zeros
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        matrix, log_views, test_size=0.33, random_state=42
    )
    
    # Save test data for analytics (original scale)
    X_test_data = X_test
    y_test_data = np.expm1(y_test)  # Convert back to original scale
    
    # Train multiple models and select the best one
    models = {
        'Linear Regression': LinearRegression(),
        'Ridge Regression': Ridge(alpha=1.0),
        'ElasticNet': ElasticNet(alpha=0.1, l1_ratio=0.5, random_state=12, max_iter=2000),
        'Random Forest': RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42)
    }
    
    best_model = None
    best_rmse = float('inf')
    
    print("Training models...")
    for name, model_obj in models.items():
        model_obj.fit(X_train, y_train)
        y_pred_log = model_obj.predict(X_test)
        
        # Convert predictions back to original scale
        y_pred = np.expm1(y_pred_log)
        y_test_original = np.expm1(y_test)
        
        model_rmse = rmse(y_test_original, y_pred)
        r2 = r2_score(y_test_original, y_pred)
        
        model_results[name] = {
            'RMSE': model_rmse,
            'R2': r2,
            'Model': model_obj
        }
        
        print(f"{name} RMSE: {model_rmse:.2f}, R²: {r2:.4f}")
        
        if model_rmse < best_rmse:
            best_rmse = model_rmse
            best_model = model_obj
            model_name = name
    
    print(f"\nBest model: {model_name} with RMSE: {best_rmse:.2f}")
    model = best_model
    
    # Save feature names for display
    feature_names = list(vocabulary.keys())[:10]  # Show first 10 features
    
    return model_name, best_rmse

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Model not trained yet'})
    
    try:
        data = request.get_json()
        title = data['title']
        
        # Preprocess the title
        tokens = preprocess_title(title)
        
        # Create feature vector
        feature_vector = create_feature_vector(tokens, title)
        
        # Make prediction (model predicts log-transformed values)
        prediction_log = model.predict(feature_vector)[0]
        prediction = np.expm1(prediction_log)  # Convert back to original scale
        
        # Ensure prediction is non-negative
        prediction = max(0, prediction)
        
        # Calculate real-time statistics
        dataset_path = '../data/USvideos.csv'
        us_videos = pd.read_csv(dataset_path)
        views = us_videos["views"]
        
        # Calculate percentile rank
        percentile = (views < prediction).sum() / len(views) * 100
        
        # Find similar videos in the dataset
        similar_range = 0.2  # ±20% range
        lower_bound = prediction * (1 - similar_range)
        upper_bound = prediction * (1 + similar_range)
        similar_videos = us_videos[(views >= lower_bound) & (views <= upper_bound)]
        
        # Get key words from title
        key_words = [w for w in tokens if w in vocabulary][:5]
        
        # Calculate confidence metrics
        confidence_score = "High" if len(key_words) >= 3 else "Medium" if len(key_words) >= 1 else "Low"
        
        # Generate explanation
        explanation = generate_prediction_explanation(
            title, prediction, percentile, len(key_words), 
            similar_videos, views, model_name
        )
        
        return jsonify({
            'prediction': int(prediction),
            'title': title,
            'percentile': round(percentile, 1),
            'confidence': confidence_score,
            'key_words': key_words,
            'similar_count': len(similar_videos),
            'explanation': explanation,
            'min_views': int(views.min()),
            'max_views': int(views.max()),
            'mean_views': int(views.mean()),
            'median_views': int(views.median())
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/predict_bulk', methods=['POST'])
def predict_bulk():
    if model is None:
        return jsonify({'error': 'Model not trained yet'})
    
    try:
        data = request.get_json()
        titles = data['titles']
        
        # Load dataset for statistics
        dataset_path = '../data/USvideos.csv'
        us_videos = pd.read_csv(dataset_path)
        views = us_videos["views"]
        
        results = []
        for title in titles:
            # Preprocess the title
            tokens = preprocess_title(title)
            
            # Create feature vector
            feature_vector = create_feature_vector(tokens, title)
            
            # Make prediction (model predicts log-transformed values)
            prediction_log = model.predict(feature_vector)[0]
            prediction = np.expm1(prediction_log)  # Convert back to original scale
            
            # Ensure prediction is non-negative
            prediction = max(0, prediction)
            
            # Calculate percentile
            percentile = (views < prediction).sum() / len(views) * 100
            
            # Get key words
            key_words = [w for w in tokens if w in vocabulary][:3]
            
            results.append({
                'title': title,
                'prediction': int(prediction),
                'percentile': round(percentile, 1),
                'key_words_count': len(key_words)
            })
        
        # Sort by prediction
        results.sort(key=lambda x: x['prediction'], reverse=True)
        
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/analytics')
def analytics():
    if model is None:
        return jsonify({'error': 'Model not trained yet'})
    
    try:
        # Note: y_test_data is already in original scale (not log-transformed)
        # But we need to predict in log scale and convert back
        y_pred_log = model.predict(X_test_data)
        y_pred = np.expm1(y_pred_log)  # Convert predictions back to original scale
        
        # Calculate metrics
        rmse_score = rmse(y_test_data, y_pred)
        r2 = r2_score(y_test_data, y_pred)
        
        # Convert to lists for JSON serialization
        y_test_list = y_test_data.tolist() if hasattr(y_test_data, 'tolist') else list(y_test_data)
        y_pred_list = y_pred.tolist() if hasattr(y_pred, 'tolist') else list(y_pred)
        
        # Get model comparison data
        model_comparison = []
        for name, results in model_results.items():
            model_comparison.append({
                'name': name,
                'rmse': results['RMSE'],
                'r2': results['R2']
            })
        
        # Sort by RMSE
        model_comparison.sort(key=lambda x: x['rmse'])
        
        # Get dataset statistics
        dataset_path = '../data/USvideos.csv'
        us_videos = pd.read_csv(dataset_path)
        views = us_videos["views"]
        
        dataset_stats = {
            'total_videos': len(views),
            'min_views': int(views.min()),
            'max_views': int(views.max()),
            'mean_views': float(views.mean()),
            'median_views': float(views.median())
        }
        
        # Get feature importance if available
        feature_importance = []
        if hasattr(model, 'feature_importances_'):
            # For tree-based models
            importances = model.feature_importances_
            feature_names_list = list(vocabulary.keys())
            # Get top 10 features by importance
            top_indices = np.argsort(importances)[::-1][:10]
            for idx in top_indices:
                if idx < len(feature_names_list):
                    feature_importance.append({
                        'feature': feature_names_list[idx],
                        'importance': float(importances[idx])
                    })
                else:
                    # These are additional engineered features
                    feature_names_extra = ['title_length', 'char_length', 'capital_count', 'unique_words']
                    extra_idx = idx - len(feature_names_list)
                    if extra_idx < len(feature_names_extra):
                        feature_importance.append({
                            'feature': feature_names_extra[extra_idx],
                            'importance': float(importances[idx])
                        })
        elif hasattr(model, 'coef_'):
            # For linear models
            coef = model.coef_
            feature_names_list = list(vocabulary.keys())
            # Get top 10 features by absolute coefficient
            top_indices = np.argsort(np.abs(coef))[::-1][:10]
            for idx in top_indices:
                if idx < len(feature_names_list):
                    feature_importance.append({
                        'feature': feature_names_list[idx],
                        'importance': float(abs(coef[idx]))
                    })
                else:
                    # These are additional engineered features
                    feature_names_extra = ['title_length', 'char_length', 'capital_count', 'unique_words']
                    extra_idx = idx - len(feature_names_list)
                    if extra_idx < len(feature_names_extra):
                        feature_importance.append({
                            'feature': feature_names_extra[extra_idx],
                            'importance': float(abs(coef[idx]))
                        })
        
        return jsonify({
            'model_name': model_name,
            'rmse': rmse_score,
            'r2': r2,
            'test_actual': y_test_list[:100],  # Limit to first 100 for performance
            'test_predicted': y_pred_list[:100],  # Limit to first 100 for performance
            'model_comparison': model_comparison,
            'dataset_stats': dataset_stats,
            'feature_importance': feature_importance
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/train')
def train_status():
    """Endpoint to check training status"""
    if model is None:
        return jsonify({'status': 'not_trained'})
    else:
        return jsonify({'status': 'trained'})

if __name__ == '__main__':
    print("Starting YouTube View Predictor Web App...")
    print("Training model (this may take a moment)...")
    
    try:
        model_name, model_rmse = train_model()
        print(f"Model training complete! Best model: {model_name}")
        print("Starting web server...")
        app.run(debug=True, host='0.0.0.0', port=5004)
    except Exception as e:
        print(f"Error during training: {e}")
        sys.exit(1)