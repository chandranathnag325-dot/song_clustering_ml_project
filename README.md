# SONIQ — Grouping Songs Based on Tempo and Energy Using K-Means

A working Machine Learning mini-project with a Flask website. It groups songs using two audio features:
- **Tempo:** beats per minute (BPM)
- **Energy:** a value from 0 to 1

## 1. Requirements
- Python 3.10 or newer
- Internet connection for Google Fonts and Chart.js CDN (the Flask app itself runs locally)

## 2. Run on Windows
1. Extract the ZIP file.
2. Open the extracted `song_clustering_ml_project` folder.
3. Click the folder address bar, type `cmd`, and press Enter.
4. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
5. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
6. Start the website:
   ```bash
   python app.py
   ```
7. Open this address in Chrome:
   `http://127.0.0.1:5000`

## 3. Use the website
- The demo dataset loads automatically.
- Upload your own CSV and choose the number of clusters (2–8).
- Click **Run K-Means** to see the cluster cards and scatter plot.

## 4. CSV format
Your CSV must contain `tempo` and `energy`. `song` and `artist` are optional.

Example:
```csv
song,artist,tempo,energy
Blinding Lights,The Weeknd,171,0.80
Perfect,Ed Sheeran,95,0.24
Levitating,Dua Lipa,103,0.71
```
Energy must be between 0 and 1. Use numeric tempo values.

## 5. How the ML model works
1. Read the song features from the dataset.
2. Clean invalid or missing tempo/energy values.
3. Standardise tempo and energy so their scales do not dominate one another.
4. Apply K-Means to group songs into the selected number of clusters.
5. Display the groups and a tempo-versus-energy scatter plot.

The silhouette score is shown as a clustering-quality indicator when it can be calculated. It ranges from -1 to 1; higher values generally indicate better-separated clusters.

## 6. Project structure
```
song_clustering_ml_project/
├── app.py
├── requirements.txt
├── sample_songs.csv
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Academic note
The built-in sample songs and their tempo/energy values are illustrative demo data for demonstrating the algorithm. For a research-grade project, replace them with measured audio features from a properly sourced dataset and cite that dataset in your report.
