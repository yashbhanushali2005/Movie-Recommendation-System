import pickle

movies = pickle.load(open("model/movies.pkl","rb"))
similarity = pickle.load(open("model/similarity.pkl","rb"))


def recommend(movie):

    index = movies[movies["title"] == movie].index[0]

    distances = similarity[index]

    movies_list = sorted(
        enumerate(distances),
        reverse=True,
        key=lambda x:x[1]
    )[1:6]


    for i in movies_list:
        print(movies.iloc[i[0]].title)


recommend("Avatar")