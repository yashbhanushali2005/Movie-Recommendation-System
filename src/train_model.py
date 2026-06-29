import pandas as pd
import ast
import pickle
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


movies = pd.read_csv("data/tmdb_5000_movies.csv")
credits = pd.read_csv("data/tmdb_5000_credits.csv")

movies = movies.merge(credits, on="title")

movies = movies[
    [
        "movie_id",
        "title",
        "overview",
        "genres",
        "keywords",
        "cast",
        "crew"
    ]
]

movies.dropna(inplace=True)


def convert(obj):
    return [i["name"] for i in ast.literal_eval(obj)]


movies["genres"] = movies["genres"].apply(convert)
movies["keywords"] = movies["keywords"].apply(convert)


def convert_cast(obj):
    return [i["name"] for i in ast.literal_eval(obj)[:3]]


movies["cast"] = movies["cast"].apply(convert_cast)


def fetch_director(obj):
    for i in ast.literal_eval(obj):
        if i["job"] == "Director":
            return [i["name"]]
    return []


movies["crew"] = movies["crew"].apply(fetch_director)

movies["overview"] = movies["overview"].apply(lambda x:x.split())


movies["tags"] = (
    movies["overview"] +
    movies["genres"] +
    movies["keywords"] +
    movies["cast"] +
    movies["crew"]
)

movies["tags"] = movies["tags"].apply(lambda x:" ".join(x))

movies = movies[["movie_id","title","tags"]]


# ML Model

cv = CountVectorizer(max_features=5000, stop_words="english")

vectors = cv.fit_transform(movies["tags"]).toarray()

similarity = cosine_similarity(vectors)


# Save model

pickle.dump(movies, open("model/movies.pkl","wb"))
pickle.dump(similarity, open("model/similarity.pkl","wb"))


print("Model Created Successfully!")