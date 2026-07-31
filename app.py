import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Spotify Data Visualization Dashboard",
    page_icon="🎵",
    layout="wide"
)

# Dashboard title
st.title("🎵 Spotify Data Visualization Dashboard")
st.write("Interactive dashboard created using Streamlit and Plotly.")

# Sidebar
st.sidebar.title("Navigation")
st.sidebar.write("Spotify Dashboard")

# Load and clean dataset
df = pd.read_csv("data/dataset.csv")
df = df.drop(columns=["Unnamed: 0"], errors="ignore")
df = df.dropna()
df = df.drop_duplicates()

# Genre filter
selected_genre = st.sidebar.selectbox(
    "Select Music Genre",
    ["All"] + sorted(df["track_genre"].unique().tolist())
)

if selected_genre == "All":
    filtered_df = df.copy()
else:
    filtered_df = df[df["track_genre"] == selected_genre].copy()

# Popularity range filter
popularity_range = st.sidebar.slider(
    "Select Popularity Range",
    min_value=int(df["popularity"].min()),
    max_value=int(df["popularity"].max()),
    value=(
        int(df["popularity"].min()),
        int(df["popularity"].max())
    )
)

filtered_df = filtered_df[
    filtered_df["popularity"].between(
        popularity_range[0],
        popularity_range[1]
    )
]

# Dashboard metrics
col1, col2, col3 = st.columns(3)

col1.metric("Total Songs", len(filtered_df))

if len(filtered_df) > 0:
    col2.metric(
        "Average Popularity",
        round(filtered_df["popularity"].mean(), 1)
    )

    col3.metric(
        "Average Danceability",
        round(filtered_df["danceability"].mean(), 2)
    )
else:
    col2.metric("Average Popularity", "No data")
    col3.metric("Average Danceability", "No data")

# Stop if filters return no rows
if filtered_df.empty:
    st.warning("No songs match the selected filters.")
    st.stop()

# Dataset preview
st.subheader("Dataset Preview")
st.dataframe(filtered_df.head(), use_container_width=True)

# Chart 1
st.subheader("Popularity Distribution")

fig1 = px.histogram(
    filtered_df,
    x="popularity",
    nbins=20,
    title="Distribution of Song Popularity"
)

fig1.update_layout(
    template="plotly_white",
    xaxis_title="Popularity",
    yaxis_title="Number of Songs"
)

st.plotly_chart(fig1, use_container_width=True)

# Chart 2
st.subheader("Danceability vs Energy")

fig2 = px.scatter(
    filtered_df,
    x="danceability",
    y="energy",
    color="popularity",
    title="Danceability and Energy Across Songs",
    color_continuous_scale="Blues"
)

fig2.update_layout(
    template="plotly_white",
    xaxis_title="Danceability",
    yaxis_title="Energy"
)

st.plotly_chart(fig2, use_container_width=True)

# Chart 3
st.subheader("Average Popularity by Genre")

genre_avg = (
    filtered_df.groupby("track_genre")["popularity"]
    .mean()
    .sort_values(ascending=False)
    .head(20)
    .reset_index()
)

fig3 = px.bar(
    genre_avg,
    x="track_genre",
    y="popularity",
    title="Genres Differ Strongly in Average Popularity"
)

fig3.update_layout(
    template="plotly_white",
    xaxis_title="Music Genre",
    yaxis_title="Average Popularity",
    xaxis_tickangle=-45
)

st.plotly_chart(fig3, use_container_width=True)

# Chart 4
st.subheader("Explicit vs Non-Explicit Songs")

explicit_counts = (
    filtered_df["explicit"]
    .value_counts()
    .reset_index()
)

explicit_counts.columns = ["explicit", "count"]

explicit_counts["explicit"] = explicit_counts["explicit"].map(
    {
        True: "Explicit",
        False: "Non-Explicit"
    }
)

fig4 = px.pie(
    explicit_counts,
    names="explicit",
    values="count",
    title="Most Songs in the Selected Data Are Non-Explicit",
    color="explicit",
    color_discrete_map={
        "Explicit": "#D55E00",
        "Non-Explicit": "#0072B2"
    }
)

st.plotly_chart(fig4, use_container_width=True)

# Chart 5
st.subheader("Top Artists by Average Popularity")

top_artists = (
    filtered_df.groupby("artists")
    .agg(
        average_popularity=("popularity", "mean"),
        song_count=("track_id", "count")
    )
    .query("song_count >= 2")
    .sort_values("average_popularity", ascending=False)
    .head(10)
    .reset_index()
)

fig5 = px.bar(
    top_artists,
    x="average_popularity",
    y="artists",
    orientation="h",
    title="Top Artists Maintain the Highest Average Popularity",
    hover_data=["song_count"]
)

fig5.update_layout(
    template="plotly_white",
    xaxis_title="Average Popularity",
    yaxis_title="Artist",
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig5, use_container_width=True)

# Chart 6
st.subheader("Tempo Distribution")

fig6 = px.histogram(
    filtered_df,
    x="tempo",
    nbins=25,
    title="Song Tempos Are Concentrated Within a Clear Range"
)

fig6.update_layout(
    template="plotly_white",
    xaxis_title="Tempo",
    yaxis_title="Number of Songs"
)

st.plotly_chart(fig6, use_container_width=True)

# Chart 7
st.subheader("Energy Distribution by Genre")

energy_genres = (
    filtered_df.groupby("track_genre")["energy"]
    .mean()
    .sort_values(ascending=False)
    .head(15)
    .index
)

energy_filtered = filtered_df[
    filtered_df["track_genre"].isin(energy_genres)
]

fig7 = px.box(
    energy_filtered,
    x="track_genre",
    y="energy",
    title="Energy Levels Vary Widely Across Leading Genres"
)

fig7.update_layout(
    template="plotly_white",
    xaxis_title="Music Genre",
    yaxis_title="Energy",
    xaxis_tickangle=-45
)

st.plotly_chart(fig7, use_container_width=True)

# Chart 8
st.subheader("Loudness vs Popularity")

scatter_sample = filtered_df.sample(
    n=min(10000, len(filtered_df)),
    random_state=42
)

fig8 = px.scatter(
    scatter_sample,
    x="loudness",
    y="popularity",
    color="energy",
    title="Louder Songs Do Not Always Achieve Higher Popularity",
    color_continuous_scale="Blues",
    hover_data=["track_name", "artists", "track_genre"]
)

fig8.update_layout(
    template="plotly_white",
    xaxis_title="Loudness",
    yaxis_title="Popularity"
)

st.plotly_chart(fig8, use_container_width=True)

# Chart 9
st.subheader("Average Valence by Genre")

valence_avg = (
    filtered_df.groupby("track_genre")["valence"]
    .mean()
    .sort_values(ascending=False)
    .head(20)
    .reset_index()
)

fig9 = px.bar(
    valence_avg,
    x="track_genre",
    y="valence",
    title="Some Genres Have a Much More Positive Musical Mood"
)

fig9.update_layout(
    template="plotly_white",
    xaxis_title="Music Genre",
    yaxis_title="Average Valence",
    xaxis_tickangle=-45
)

st.plotly_chart(fig9, use_container_width=True)

# Chart 10
st.subheader("Correlation Heatmap")

numeric_columns = [
    "popularity",
    "danceability",
    "energy",
    "loudness",
    "speechiness",
    "acousticness",
    "instrumentalness",
    "liveness",
    "valence",
    "tempo"
]

correlation_matrix = filtered_df[numeric_columns].corr()

fig10 = px.imshow(
    correlation_matrix,
    text_auto=".2f",
    color_continuous_scale="RdBu_r",
    zmin=-1,
    zmax=1,
    title="Energy and Loudness Show the Strongest Positive Relationship"
)

fig10.update_layout(
    template="plotly_white"
)

st.plotly_chart(fig10, use_container_width=True)

# Final note
st.success("Dashboard loaded successfully with 10 interactive visualizations.")