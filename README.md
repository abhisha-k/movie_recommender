# 🎬 Netflix Movie Recommender System

A Machine Learning-based web application that recommends movies similar to a selected movie using **content-based filtering techniques**. The application features a **Netflix-style user interface** with dynamic movie posters.

---

## 🚀 Features

* 🎥 Recommends top 5 similar movies based on user selection
* 🧠 Uses content-based filtering with cosine similarity
* 🔍 Easy movie search using dropdown selection
* 🖼️ Displays movie posters using TMDB API
* ⚡ Fast and interactive web app built with Streamlit
* 🎨 Clean Netflix-inspired UI

---

## 🧠 Tech Stack

* **Programming Language:** Python
* **Libraries:** Pandas, NumPy, Scikit-learn
* **Web Framework:** Streamlit
* **API:** TMDB (The Movie Database API)

---

## ⚙️ How It Works

1. Movie dataset is preprocessed (genres, cast, keywords, overview)
2. Features are combined into a single text column (`tags`)
3. Text data is converted into numerical vectors using **CountVectorizer**
4. **Cosine similarity** is computed between all movies
5. When a movie is selected, the system recommends the top 5 most similar movies

---

## ▶️ How to Run the Project

```bash
git clone <your-repo-link>
cd Movie_Recommender_Project
pip install -r requirements.txt
cd app
streamlit run app.py
```

---

## 🔐 API Key Setup

1. Create an API key from TMDB (The Movie Database)
2. Add your API key inside the code:

```python
api_key = "your_api_key_here"
```

---

## ⚠️ Note

Some movie posters may not load due to mismatches between the dataset and the TMDB API.
Fallback images are used to ensure a smooth user experience.

---

## 📌 Future Improvements

* Add collaborative filtering
* Build hybrid recommendation system
* Add user login & personalization
* Use real-time movie database
* Improve search with autocomplete

---

## 🏆 Project Outcome

This project demonstrates:

* Machine Learning (Content-Based Recommendation)
* Data preprocessing & feature engineering
* Model building using similarity techniques
* Web application development using Streamlit
* API integration for real-time data

---
