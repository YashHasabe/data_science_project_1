import os
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings('always')
warnings.filterwarnings('ignore')
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# Define tfidf_matrix globally
tfidf_matrix = None

# Load the updated dataset
csv_path = os.path.join(os.path.dirname(__file__), 'restaurant1.csv')
zomato_df = pd.read_csv(csv_path)

def get_recommendations(restaurant_name):
    # Check if the restaurant exists in the dataset
    matching_restaurants = zomato_df[zomato_df['name'].str.lower() == restaurant_name.lower()]
    
    if matching_restaurants.empty:
        return f"Error: Restaurant '{restaurant_name}' not found. Please check the spelling and try again."
    
    # Find the details of the input restaurant
    input_restaurant = matching_restaurants.iloc[0]

    # Get the first keyword of the cuisine of the input restaurant
    if pd.isna(input_restaurant['cuisines']) or input_restaurant['cuisines'] == '':
        return f"Error: Restaurant '{restaurant_name}' has no cuisine information."
    
    first_cuisine_keyword = str(input_restaurant['cuisines']).split()[0]

    # Filter restaurants with cuisines that start with the first keyword
    similar_restaurants = zomato_df[zomato_df['cuisines'].apply(lambda x: str(x).split()[0] == first_cuisine_keyword if pd.notna(x) else False)]

    if similar_restaurants.empty:
        return f"Error: Could not find similar restaurants for cuisine '{first_cuisine_keyword}'."

    # Sort by Mean Rating (in descending order)
    top_restaurants = similar_restaurants.sort_values(by='Mean Rating', ascending=False)

    # Remove duplicates while preserving order
    top_restaurants = top_restaurants[~top_restaurants.duplicated(subset=['name', 'cuisines', 'cost'], keep='first')]

    # Convert cost to thousands
    top_restaurants['cost'] = top_restaurants['cost']
    
    return top_restaurants.head(10)


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/recommend', methods=['GET'])
def recommend():
    return render_template('recommend.html')

@app.route('/result', methods=['GET', 'POST'])
def result():
    if request.method == 'POST':
        restaurant_name = request.form.get('restaurant_name')
        if not restaurant_name:
            return "Error: No restaurant name provided. Please go back and enter a restaurant name."
        top_restaurants = get_recommendations(restaurant_name)
        if isinstance(top_restaurants, str):
            # If top_restaurants is a string, it's an error message
            return top_restaurants
        top_restaurants_list = top_restaurants.to_dict('records')
        return render_template('result.html', recommended_restaurants=top_restaurants_list)
    else:
        return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)




