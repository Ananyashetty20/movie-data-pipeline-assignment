-- queries.sql

-- Question 1: Which movie has the highest average rating?
SELECT 
    t1.title,
    ROUND(AVG(t2.rating), 2) AS average_rating,
    COUNT(t2.rating) AS total_ratings
FROM 
    movies t1
JOIN 
    ratings t2 ON t1.movie_id = t2.movie_id
GROUP BY 
    t1.title
ORDER BY 
    average_rating DESC, total_ratings DESC
LIMIT 1;

-- Question 2: What are the top 5 movie genres that have the highest average rating?
SELECT
    g.genre_name,
    ROUND(AVG(r.rating), 2) AS average_rating,
    COUNT(r.rating) AS rating_count
FROM
    genres g
JOIN
    movie_genres mg ON g.genre_id = mg.genre_id
JOIN
    ratings r ON mg.movie_id = r.movie_id
GROUP BY
    g.genre_name
ORDER BY
    average_rating DESC, rating_count DESC
LIMIT 5;

-- Question 3: Who is the director with the most movies in this dataset?
SELECT
    director,
    COUNT(movie_id) AS movie_count
FROM
    movies
WHERE
    director IS NOT NULL
GROUP BY
    director
ORDER BY
    movie_count DESC
LIMIT 1;

-- Question 4: What is the average rating of movies released each year?
SELECT
    release_year,
    ROUND(AVG(r.rating), 2) AS average_rating
FROM
    movies m
JOIN
    ratings r ON m.movie_id = r.movie_id
WHERE
    m.release_year IS NOT NULL
GROUP BY
    release_year
ORDER BY
    release_year DESC;