from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from io import BytesIO

app = Flask(__name__)

# Small built-in dataset so the website works immediately, even before a CSV is uploaded.
DEFAULT_SONGS = [
    ("Blinding Lights", "The Weeknd", 171, .80), ("Levitating", "Dua Lipa", 103, .71),
    ("Stay", "The Kid LAROI & Justin Bieber", 170, .76), ("Shape of You", "Ed Sheeran", 96, .65),
    ("Believer", "Imagine Dragons", 125, .78), ("Bad Guy", "Billie Eilish", 135, .43),
    ("Watermelon Sugar", "Harry Styles", 95, .55), ("Dance Monkey", "Tones and I", 98, .59),
    ("Uptown Funk", "Mark Ronson", 115, .86), ("Peaches", "Justin Bieber", 90, .68),
    ("Someone You Loved", "Lewis Capaldi", 110, .32), ("Lovely", "Billie Eilish & Khalid", 115, .29),
    ("All of Me", "John Legend", 120, .26), ("Perfect", "Ed Sheeran", 95, .24),
    ("Fix You", "Coldplay", 138, .22), ("Photograph", "Ed Sheeran", 108, .31),
    ("Counting Stars", "OneRepublic", 122, .71), ("Thunder", "Imagine Dragons", 168, .82),
    ("Shake It Off", "Taylor Swift", 160, .78), ("Can't Stop the Feeling!", "Justin Timberlake", 113, .82),
    ("Happier", "Marshmello", 100, .45), ("Circles", "Post Malone", 120, .55),
    ("Sunflower", "Post Malone & Swae Lee", 90, .48), ("Memories", "Maroon 5", 91, .39),
    ("Cheap Thrills", "Sia", 90, .74), ("Roar", "Katy Perry", 90, .78),
    ("Closer", "The Chainsmokers", 95, .52), ("Faded", "Alan Walker", 90, .63),
    ("Heathens", "Twenty One Pilots", 90, .39), ("Radioactive", "Imagine Dragons", 137, .44),
    ("Senorita", "Shawn Mendes & Camila Cabello", 117, .55), ("Attention", "Charlie Puth", 100, .61),
]

def prepare_data(df):
    # Accept common column-name variations.
    normalized = {str(c).strip().lower(): c for c in df.columns}
    def find_col(options):
        for option in options:
            if option in normalized:
                return normalized[option]
        return None

    song_col = find_col(["song", "song name", "track", "track name", "name"])
    artist_col = find_col(["artist", "artist name"])
    tempo_col = find_col(["tempo", "bpm"])
    energy_col = find_col(["energy", "energy level"])

    if tempo_col is None or energy_col is None:
        raise ValueError("Your CSV must contain Tempo and Energy columns. Song and Artist columns are optional.")

    result = pd.DataFrame({
        "song": df[song_col].fillna("Unknown song").astype(str) if song_col else [f"Song {i+1}" for i in range(len(df))],
        "artist": df[artist_col].fillna("Unknown artist").astype(str) if artist_col else ["Unknown artist"] * len(df),
        "tempo": pd.to_numeric(df[tempo_col], errors="coerce"),
        "energy": pd.to_numeric(df[energy_col], errors="coerce")
    }).dropna(subset=["tempo", "energy"])

    result = result[(result["tempo"] > 0) & (result["energy"] >= 0) & (result["energy"] <= 1)]
    if len(result) < 3:
        raise ValueError("At least 3 valid songs are required. Energy should be between 0 and 1.")
    return result.reset_index(drop=True)

def cluster_songs(df, n_clusters):
    features = df[["tempo", "energy"]].to_numpy()
    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(scaled)
    df = df.copy()
    df["cluster"] = labels
    score = silhouette_score(scaled, labels) if 2 <= n_clusters < len(df) and len(set(labels)) > 1 else None

    groups = []
    descriptions = [
        ("Chill & Calm", "Gentler tracks with a more relaxed feel."),
        ("High-Energy Beats", "Upbeat tracks made for movement."),
        ("Mid-tempo Mix", "A balanced mix of rhythm and energy."),
        ("Fast & Powerful", "Quick-paced songs with strong energy."),
        ("Slow Groove", "Slower tracks with a steady feel.")
    ]
    for cluster_id in sorted(df["cluster"].unique()):
        part = df[df["cluster"] == cluster_id]
        avg_tempo = float(part["tempo"].mean())
        avg_energy = float(part["energy"].mean())
        # Give each cluster a descriptive label based on its average features.
        if avg_energy >= .68 and avg_tempo >= 120:
            label = "High-Energy Beats"
            desc = "Upbeat, energetic tracks with a faster pulse."
        elif avg_energy < .42:
            label = "Chill & Calm"
            desc = "Relaxed songs with lower energy levels."
        elif avg_tempo >= 125:
            label = "Fast Groove"
            desc = "Faster-paced songs with a lively rhythm."
        elif avg_tempo < 100:
            label = "Easy Listening"
            desc = "A laid-back tempo for an easy listening mood."
        else:
            label = "Balanced Vibes"
            desc = "A balanced combination of tempo and energy."
        groups.append({
            "id": int(cluster_id), "name": label, "description": desc,
            "count": int(len(part)), "avg_tempo": round(avg_tempo, 1),
            "avg_energy": round(avg_energy, 2),
            "songs": [{"song": r.song, "artist": r.artist, "tempo": round(float(r.tempo), 1),
                       "energy": round(float(r.energy), 2)} for r in part.itertuples()]
        })

    points = [{"song": r.song, "artist": r.artist, "tempo": round(float(r.tempo), 1),
               "energy": round(float(r.energy), 2), "cluster": int(r.cluster)}
              for r in df.itertuples()]
    return {"total": len(df), "cluster_count": n_clusters, "silhouette": round(float(score), 3) if score is not None else None,
            "groups": groups, "points": points}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/demo", methods=["GET"])
def demo():
    df = pd.DataFrame(DEFAULT_SONGS, columns=["song", "artist", "tempo", "energy"])
    return jsonify(cluster_songs(df, 3))

@app.route("/api/cluster", methods=["POST"])
def cluster():
    try:
        if "file" not in request.files:
            return jsonify({"error": "Please choose a CSV file first."}), 400
        file = request.files["file"]
        if not file.filename.lower().endswith(".csv"):
            return jsonify({"error": "Please upload a .csv file."}), 400
        df = prepare_data(pd.read_csv(file))
        n_clusters = int(request.form.get("clusters", 3))
        if n_clusters < 2 or n_clusters > min(8, len(df) - 1):
            return jsonify({"error": f"Choose between 2 and {min(8, len(df)-1)} clusters for this dataset."}), 400
        return jsonify(cluster_songs(df, n_clusters))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

if __name__ == "__main__":
    app.run(debug=True)
