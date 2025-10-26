# etl.py
import pandas as pd
import requests
import time
import re
import sqlite3

OMDB_API_KEY = '4913920f'
OMDB_URL = 'http://www.omdbapi.com/'
DATABASE_NAME = 'movie_pipeline.db'

print("Starting Extraction: Reading files and calling OMDb API...")

try:
    movies_df = pd.read_csv('movies.csv')
    ratings_df = pd.read_csv('ratings.csv')
except FileNotFoundError:
    print("Error: movies.csv or ratings.csv not found.")
    exit()

movies_df = movies_df.head(100)

omdb_details = [] 
total_movies = len(movies_df)

for index, row in movies_df.iterrows():
    movie_title = row['title']
    
    if (index + 1) % 10 == 0:
        print(f"Processing movie {index + 1}/{total_movies}...")

    title_match = re.search(r'(.+)\s\((\d{4})\)$', movie_title)
    search_title = title_match.group(1).strip() if title_match else movie_title
    search_year = title_match.group(2) if title_match else None

    try:
        response = requests.get(OMDB_URL, params={'t': search_title, 'y': search_year, 'apikey': OMDB_API_KEY})
        
        if response.status_code == 200 and response.json().get('Response') == 'True':
            data = response.json()
            omdb_details.append({
                'movieId': row['movieId'],
                'Director': data.get('Director'),
                'Plot': data.get('Plot'),
                'imdbRating': float(data.get('imdbRating')) if data.get('imdbRating') not in ('N/A', None) else None,
                'imdbID': data.get('imdbID')
            })
        else:
            omdb_details.append({'movieId': row['movieId'], 'Director': None, 'Plot': None, 'imdbRating': None, 'imdbID': None})

    except requests.exceptions.RequestException:
        omdb_details.append({'movieId': row['movieId'], 'Director': None, 'Plot': None, 'imdbRating': None, 'imdbID': None})
    
    time.sleep(0.1) 

omdb_df = pd.DataFrame(omdb_details)
print("Finished API Extraction.")


# --- 2. TRANSFORM DATA ---
print("Starting Transformation...")

movies_df = movies_df.merge(omdb_df, on='movieId', how='left')

def extract_year(title):
    match = re.search(r'\((\d{4})\)$', title)
    return int(match.group(1)) if match else None

movies_df['release_year'] = movies_df['title'].apply(extract_year)

all_genres = movies_df['genres'].str.split('|', expand=True).stack().unique()
genres_df = pd.DataFrame(all_genres, columns=['genre_name'])
genres_df = genres_df[genres_df['genre_name'] != '(no genres listed)'].reset_index(drop=True)
genres_df['genre_id'] = genres_df.index + 1

movie_genres_split = movies_df[['movieId', 'genres']].copy()
movie_genres_split['genre_name'] = movie_genres_split['genres'].str.split('|')
movie_genres_split = movie_genres_split.explode('genre_name')
movie_genres_split = movie_genres_split[movie_genres_split['genre_name'] != '(no genres listed)']

final_movie_genres_df = movie_genres_split.merge(
    genres_df, on='genre_name', how='inner'
)

valid_movie_ids = movies_df['movieId'].unique()
ratings_df = ratings_df[ratings_df['movieId'].isin(valid_movie_ids)]

final_ratings_df = ratings_df.copy()
final_ratings_df['rating_time'] = pd.to_datetime(final_ratings_df['timestamp'], unit='s')
final_ratings_df = final_ratings_df.rename(columns={'userId': 'user_id', 'movieId': 'movie_id'})

final_movies_df = movies_df.rename(columns={'movieId': 'movie_id', 'Director': 'director', 'Plot': 'plot', 'imdbRating': 'imdb_rating', 'imdbID': 'imdb_id'})
final_genres_df = genres_df[['genre_id', 'genre_name']]
final_movie_genres_df = final_movie_genres_df[['movieId', 'genre_id']].rename(columns={'movieId': 'movie_id'})
final_ratings_df = final_ratings_df[['user_id', 'movie_id', 'rating', 'rating_time']]

print("Transformation Complete. Data is ready for Load.")


# --- 3. LOAD DATA (Loading into SQLite) ---

print("Connecting to SQLite database...")

try:
    conn = sqlite3.connect(DATABASE_NAME) 
    
    final_movies_df.to_sql('movies', conn, if_exists='replace', index=False)
    final_genres_df.to_sql('genres', conn, if_exists='replace', index=False)
    final_movie_genres_df.to_sql('movie_genres', conn, if_exists='replace', index=False)
    final_ratings_df.to_sql('ratings', conn, if_exists='replace', index=False)

    conn.close()
    print("ETL pipeline complete. Data loaded into movie_pipeline.db.")

except Exception as e:
    print(f"An error occurred during loading: {e}")