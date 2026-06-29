import streamlit as st
import pickle
import requests


# ---------------- CONFIG ----------------

st.set_page_config(
    page_title="CineAI",
    page_icon="🎬",
    layout="wide"
)


movies = pickle.load(open("model/movies.pkl", "rb"))
similarity = pickle.load(open("model/similarity.pkl", "rb"))

API_KEY = "659e56ee0a010a9a425c2e16b70e34c2"


# ---------------- CSS ----------------

st.markdown("""
<style>

.stApp {
    background:#0b0b0b;
    color:white;
}


h1 {
    text-align:center;
    color:#e50914;
    font-size:45px;
}


.subtitle {
    text-align:center;
    color:#bbbbbb;
    margin-bottom:30px;
}


.movie-title {
    font-size:18px;
    font-weight:bold;
    text-align:center;
    margin-top:10px;
}


.rating {
    text-align:center;
    color:#ffd700;
}


div.stButton > button {
    width:100%;
    background:#e50914;
    color:white;
    border-radius:8px;
    height:45px;
    font-size:18px;
}


</style>
""", unsafe_allow_html=True)



# ---------------- API FUNCTIONS ----------------


def fetch_movie_details(movie_id):

    url = (
        f"https://api.themoviedb.org/3/movie/"
        f"{movie_id}?api_key={API_KEY}"
    )

    data = requests.get(url).json()


    poster = None

    if data.get("poster_path"):
        poster = (
            "https://image.tmdb.org/t/p/w500"
            + data["poster_path"]
        )


    return {
        "poster":poster,
        "rating":data.get("vote_average","N/A"),
        "overview":data.get(
            "overview",
            "No description available"
        )
    }



def get_trending_movies():

    url = (
        "https://api.themoviedb.org/3/trending/movie/week"
        f"?api_key={API_KEY}"
    )


    data = requests.get(url).json()


    trending=[]


    for movie in data.get("results",[])[:5]:

        poster=None

        if movie.get("poster_path"):
            poster=(
                "https://image.tmdb.org/t/p/w500"
                + movie["poster_path"]
            )


        trending.append({

            "title":movie["title"],
            "poster":poster,
            "rating":movie["vote_average"]

        })


    return trending



def recommend(movie):

    index = movies[
        movies["title"] == movie
    ].index[0]


    distances = similarity[index]


    results = sorted(
        enumerate(distances),
        reverse=True,
        key=lambda x:x[1]
    )[1:6]


    output=[]


    for i in results:

        data = movies.iloc[i[0]]

        details = fetch_movie_details(
            data.movie_id
        )


        output.append({

            "title":data.title,
            **details

        })


    return output



# ---------------- UI ----------------


st.markdown(
"""
<h1>🎬 CineAI</h1>

<div class="subtitle">
AI Powered Movie Recommendation System
</div>
""",
unsafe_allow_html=True
)



# Trending Section

st.subheader("🔥 Trending Movies")


trending = get_trending_movies()


cols = st.columns(5)


for i,movie in enumerate(trending):

    with cols[i]:

        if movie["poster"]:
            st.image(
                movie["poster"],
                use_container_width=True
            )

        st.markdown(
            f"""
            <div class="movie-title">
            {movie["title"]}
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            f"""
            <div class="rating">
            ⭐ {movie["rating"]}
            </div>
            """,
            unsafe_allow_html=True
        )



st.divider()



# Search

st.subheader("🔎 Find Similar Movies")


selected_movie = st.selectbox(
    "",
    movies["title"].values
)



if st.button("✨ Recommend Movies"):


    with st.spinner("Finding movies..."):

        results = recommend(selected_movie)



    st.subheader("🎥 Recommended For You")


    cols = st.columns(5)


    for i,movie in enumerate(results):

        with cols[i]:

            if movie["poster"]:

                st.image(
                    movie["poster"],
                    use_container_width=True
                )

            else:

                st.write("No Poster")


            st.markdown(
                f"""
                <div class="movie-title">
                {movie["title"]}
                </div>
                """,
                unsafe_allow_html=True
            )


            st.markdown(
                f"""
                <div class="rating">
                ⭐ {movie["rating"]}
                </div>
                """,
                unsafe_allow_html=True
            )


            with st.expander("Details"):
                st.write(movie["overview"])