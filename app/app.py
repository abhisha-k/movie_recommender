import streamlit as st
import pickle
import requests
from thefuzz import process

st.set_page_config(
    page_title="Cinétheque · Film Recommender",
    page_icon="🎞",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── RELIABLE CSS INJECTION ─────────────────────────────────────────────────────
def inject_css(css: str):
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# Google Fonts
st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=IBM+Plex+Sans:wght@300;400;500&family=IBM+Plex+Mono:wght@400&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

inject_css("""
/* ── Base ── */
#MainMenu, footer, header { visibility: hidden; }
* { box-sizing: border-box; }

.stApp {
    background: #f5f0e8 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #1a1510 !important;
}
.block-container {
    padding: 2.5rem 3rem 6rem !important;
    max-width: 1200px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #ede7d9; }
::-webkit-scrollbar-thumb { background: #c8421a; border-radius: 3px; }

/* ── TextInput ── */
div[data-testid="stTextInput"] > div > div > input {
    background: #fff !important;
    border: 1.5px solid #c4b89e !important;
    border-radius: 4px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #1a1510 !important;
    padding: 10px 14px !important;
}
div[data-testid="stTextInput"] > div > div > input:focus {
    border-color: #c8421a !important;
    box-shadow: 0 0 0 3px rgba(200,66,26,0.10) !important;
}

/* ── Button ── */
div[data-testid="stButton"] button {
    background: #1a1510 !important;
    color: #f5f0e8 !important;
    border: none !important;
    border-radius: 4px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    letter-spacing: 0.8px !important;
    width: 100% !important;
    height: 44px !important;
    transition: background 0.2s !important;
    margin-top: 1px !important; 
}
div[data-testid="stButton"] button:hover {
    background: #c8421a !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: #c8421a !important; }
""")

# ── Data Loading & APIs ────────────────────────────────────────────────────────
@st.cache_resource
def load_data():
    movies     = pickle.load(open("../models/movies.pkl", "rb"))
    similarity = pickle.load(open("../models/similarity.pkl", "rb"))
    return movies, similarity

movies, similarity = load_data()
API_KEY = "429a6957bbf745a1031873f5f79eedaf"

def find_closest_movie(movie_name: str, movie_list: list) -> str:
    """Fuzzy-match input to nearest title in the dataset."""
    match = process.extractOne(movie_name, movie_list)
    return match[0] if match else None

@st.cache_data(show_spinner=False)
def fetch_details(title: str) -> dict:
    url = (
        f"https://api.themoviedb.org/3/search/movie"
        f"?api_key={API_KEY}&query={title.replace(':','').replace('-',' ')}"
    )
    try:
        results = requests.get(url, timeout=6).json().get("results", [])
        for r in results:
            if r.get("poster_path"):
                return {
                    "poster":   "https://image.tmdb.org/t/p/w300" + r["poster_path"],
                    "rating":   round(r.get("vote_average", 0), 1),
                    "year":     (r.get("release_date") or "")[:4],
                    "overview": (r.get("overview") or "")[:200] + "…",
                    "votes":    r.get("vote_count", 0),
                    "language": (r.get("original_language") or "").upper(),
                }
    except Exception:
        pass
    return {}

def recommend(movie: str, n: int = 5):
    # Locate exact index based on the fuzzy-matched string
    idx       = movies[movies["title"] == movie].index[0]
    distances = similarity[idx]
    top       = sorted(enumerate(distances), key=lambda x: x[1], reverse=True)[1:30]
    results   = []
    for i, score in top:
        name    = movies.iloc[i].title
        details = fetch_details(name)
        if details.get("poster"):
            details.update({"title": name, "match": round(score * 100)})
            results.append(details)
        if len(results) == n:
            break
    return results

# ── Masthead ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style="border-bottom:2px solid #1a1510;padding-bottom:1.1rem;margin-bottom:2.5rem;
            display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem;">
  <div style="display:flex;align-items:baseline;gap:1.25rem;">
    <div style="font-family:'Playfair Display',serif;font-size:42px;font-weight:700;
                letter-spacing:-1.5px;color:#1a1510;line-height:1;">
      Cin&eacute;<span style="color:#c8421a;">&bull;</span>theque
    </div>
    <span style="font-family:'IBM Plex Mono',monospace;font-size:10px;letter-spacing:3px;
                 color:#7a6e60;border:1px solid #c4b89e;padding:4px 10px;
                 border-radius:2px;background:#fff;">AI RECOMMENDER</span>
  </div>
  <span style="font-family:'IBM Plex Mono',monospace;font-size:10px;
               color:#b0a490;letter-spacing:2px;">
    CONTENT-BASED FILTERING &nbsp;/&nbsp; TMDB API
  </span>
</div>
""", unsafe_allow_html=True)

# ── Two-Column Layout ──────────────────────────────────────────────────────────
main_col, side_col = st.columns([2.2, 1], gap="large")

with main_col:
    st.markdown(
        '<span style="font-family:\'IBM Plex Mono\',monospace;font-size:10px;'
        'letter-spacing:3px;text-transform:uppercase;color:#c8421a;'
        'margin-bottom:10px;display:block;">Discover your next obsession</span>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<h1 style="font-family:\'Playfair Display\',serif;font-size:32px;'
        'font-weight:400;line-height:1.2;color:#1a1510;margin-bottom:1.5rem;">'
        'What film <em style="font-style:italic;color:#c8421a;">moved</em> you last?</h1>',
        unsafe_allow_html=True,
    )

    sel_c, btn_c = st.columns([4, 1])
    with sel_c:
        # Replaced selectbox with text_input
        search_query = st.text_input(
            "Movie", 
            placeholder="Search films, directors, or moods…", 
            label_visibility="collapsed"
        )
    with btn_c:
        clicked = st.button("Discover →")

    st.markdown("""
    <div style="margin-top:8px;margin-bottom:2rem;display:flex;flex-wrap:wrap;
                gap:6px;align-items:center;">
      <span style="font-family:'IBM Plex Mono',monospace;font-size:10px;
                   color:#b0a490;letter-spacing:1.5px;text-transform:uppercase;">Try</span>
      <span style="font-size:12px;color:#7a6e60;font-style:italic;">
        The Dark Knight &nbsp;·&nbsp; Inception &nbsp;·&nbsp; Parasite
        &nbsp;·&nbsp; La La Land &nbsp;·&nbsp; Interstellar
      </span>
    </div>
    """, unsafe_allow_html=True)

    # ── Results ──
    if clicked:
        if not search_query.strip():
            st.markdown(
                "<div style='color:#c8421a; font-size:14px; font-weight:500; margin-bottom:20px;'>"
                "Please enter a title to query the archive.</div>", 
                unsafe_allow_html=True
            )
        else:
            # Implement fuzzy matching
            movie_list = movies['title'].tolist()
            closest = find_closest_movie(search_query.strip().lower(), movie_list)

            if not closest:
                st.markdown("""
                <div style="padding:4rem 0;text-align:center;">
                  <h3 style="font-family:'Playfair Display',serif;font-size:22px;
                             font-weight:400;font-style:italic;color:#7a6e60;margin-bottom:8px;">
                    "No records found in the archival index."
                  </h3>
                  <p style="font-size:13px;color:#b0a490;line-height:1.8;
                            max-width:360px;margin:0 auto;">
                    Try a different title to access the catalogue.
                  </p>
                </div>""", unsafe_allow_html=True)
            else:
                # Fuzzy-match notice (if adjusting for typos)
                if search_query.strip().lower() != closest.lower():
                    st.markdown(f"""
                    <div style="background-color:#fff; border-left:3px solid #c4b89e; 
                                padding:10px 15px; margin-bottom:1.5rem; border-radius:0 4px 4px 0;">
                        <span style="font-family:'IBM Plex Mono',monospace;font-size:11px;color:#b0a490;">
                        ARCHIVE ADJUSTED &nbsp;·&nbsp; SHOWING RESULTS FOR
                        </span><br>
                        <span style="font-size:14px;color:#1a1510;font-weight:500;">
                        {closest.title()}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)

                with st.spinner("Searching the archives…"):
                    recs = recommend(closest)

                if not recs:
                    st.markdown("""
                    <div style="padding:4rem 0;text-align:center;">
                      <h3 style="font-family:'Playfair Display',serif;font-size:22px;
                                 font-weight:400;font-style:italic;color:#7a6e60;margin-bottom:8px;">
                        "The requested archive appears to be empty."
                      </h3>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="display:flex;align-items:baseline;justify-content:space-between;
                                margin-bottom:1.5rem;border-bottom:1px solid #c4b89e;padding-bottom:12px;">
                      <h2 style="font-family:'Playfair Display',serif;font-size:20px;
                                 font-weight:400;color:#1a1510;">
                        Because you watched &mdash;
                        <em style="font-style:italic;color:#c8421a;">{closest}</em>
                      </h2>
                      <span style="font-family:'IBM Plex Mono',monospace;font-size:11px;color:#b0a490;">
                        {len(recs)}&nbsp;TITLES
                      </span>
                    </div>""", unsafe_allow_html=True)

                    for i, r in enumerate(recs):
                        lang_badge = ""
                        if r.get("language"):
                            lang_badge = (
                                f'<span style="display:inline-block;background:#c8421a;color:#fff;'
                                f'font-family:\'IBM Plex Mono\',monospace;font-size:9px;'
                                f'letter-spacing:1px;padding:2px 6px;border-radius:2px;'
                                f'vertical-align:middle;margin-left:6px;">'
                                f'{r["language"]}</span>'
                            )
                        votes_fmt = f'{r.get("votes", 0):,}' if r.get("votes") else "—"
                        num_str   = f"0{i+1}" if i + 1 < 10 else str(i + 1)

                        st.markdown(f"""
                        <div style="background:#fff;border:1px solid #e0d8c8;border-radius:6px;
                                    display:grid;grid-template-columns:150px 1fr;
                                    margin-bottom:14px;overflow:hidden;">
                          <img src="{r['poster']}" alt="{r['title']}" loading="lazy"
                               style="width:150px;height:220px;object-fit:cover;display:block;"/>
                          <div style="padding:20px 24px;display:flex;flex-direction:column;
                                      justify-content:space-between;">
                            <div>
                              <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
                                          color:#c4b89e;letter-spacing:2px;margin-bottom:6px;">
                                NO.&nbsp;{num_str}
                              </div>
                              <div style="font-family:'Playfair Display',serif;font-size:20px;
                                          font-weight:700;line-height:1.25;color:#1a1510;margin-bottom:4px;">
                                {r['title']}{lang_badge}
                              </div>
                              <div style="font-size:12px;color:#b0a490;margin-bottom:12px;">
                                {r.get('year', '')}&nbsp;&nbsp;·&nbsp;&nbsp;{votes_fmt} votes
                              </div>
                              <div style="font-size:13px;color:#5a5040;line-height:1.75;font-weight:300;">
                                {r.get('overview', 'No synopsis available.')}
                              </div>
                            </div>
                            <div style="display:flex;align-items:center;gap:14px;margin-top:16px;
                                        padding-top:14px;border-top:1px solid #ede7d9;">
                              <span style="font-family:'IBM Plex Mono',monospace;font-size:12px;
                                           color:#c8421a;white-space:nowrap;font-weight:500;">
                                {r['match']}% match
                              </span>
                              <div style="flex:1;height:2px;background:#ede7d9;border-radius:2px;overflow:hidden;">
                                <div style="height:100%;width:{r['match']}%;
                                            background:linear-gradient(90deg,#c8421a,#e8632e);
                                            border-radius:2px;"></div>
                              </div>
                              <span style="font-family:'IBM Plex Mono',monospace;font-size:12px;
                                           color:#b0a490;white-space:nowrap;">
                                &#9733;&nbsp;{r['rating']}
                              </span>
                            </div>
                          </div>
                        </div>""", unsafe_allow_html=True)

    else:
        st.markdown("""
        <div style="padding:5rem 0;text-align:center;">
          <h3 style="font-family:'Playfair Display',serif;font-size:22px;font-weight:400;
                     font-style:italic;color:#b0a490;margin-bottom:10px;">
            "Every great film begins with a single frame."
          </h3>
          <p style="font-size:13px;color:#c4b89e;line-height:1.8;
                    max-width:360px;margin:0 auto;">
            Search for a title above and we'll surface five films<br>tuned precisely to your taste.
          </p>
        </div>""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with side_col:

    # Trending
    trending = [
        ("Oppenheimer", "2023"), ("Poor Things", "2023"),
        ("The Holdovers", "2023"), ("Past Lives", "2023"),
        ("Zone of Interest", "2023"),
    ]
    trend_rows = ""
    for idx_t, (t_title, t_year) in enumerate(trending):
        border = "border-bottom:1px solid #f5f0e8;" if idx_t < len(trending) - 1 else ""
        trend_rows += (
            f'<div style="display:flex;align-items:baseline;gap:10px;padding:8px 0;'
            f'{border}font-size:13px;color:#1a1510;font-weight:300;">'
            f'<span style="font-family:\'IBM Plex Mono\',monospace;font-size:10px;'
            f'color:#c4b89e;min-width:18px;">0{idx_t+1}</span>'
            f'<span>{t_title}</span>'
            f'<span style="font-family:\'IBM Plex Mono\',monospace;font-size:10px;'
            f'color:#c4b89e;margin-left:auto;">{t_year}</span>'
            f'</div>'
        )
    st.markdown(f"""
    <div style="background:#fff;border:1.5px solid #c4b89e;border-radius:4px;
                padding:1.25rem;margin-bottom:1.25rem;">
      <div style="font-family:'Playfair Display',serif;font-size:15px;font-weight:700;
                  border-bottom:1px solid #ede7d9;padding-bottom:8px;margin-bottom:4px;
                  color:#1a1510;">Trending this week</div>
      {trend_rows}
    </div>""", unsafe_allow_html=True)

    # Genre tags
    genres = ["Thriller", "Drama", "Sci-Fi", "Crime", "Romance",
              "Comedy", "Biography", "Horror", "Action", "Mystery"]
    genre_html = "".join([
        f'<span style="display:inline-block;border:1px solid #c4b89e;border-radius:2px;'
        f'padding:5px 12px;font-size:11px;color:#7a6e60;margin:3px;">{g}</span>'
        for g in genres
    ])
    st.markdown(f"""
    <div style="background:#fff;border:1.5px solid #c4b89e;border-radius:4px;
                padding:1.25rem;margin-bottom:1.25rem;">
      <div style="font-family:'Playfair Display',serif;font-size:15px;font-weight:700;
                  border-bottom:1px solid #ede7d9;padding-bottom:8px;margin-bottom:10px;
                  color:#1a1510;">Browse by genre</div>
      <div style="display:flex;flex-wrap:wrap;gap:2px;">{genre_html}</div>
    </div>""", unsafe_allow_html=True)

    # Pull quote
    st.markdown("""
    <div style="border-left:3px solid #c8421a;padding:1rem 1.25rem;background:#fff;
                border-radius:0 4px 4px 0;margin-bottom:1.25rem;">
      <p style="font-family:'Playfair Display',serif;font-size:13px;font-style:italic;
                line-height:1.7;color:#1a1510;">
        "Cinema is a matter of what's in the frame and what's out."
      </p>
      <cite style="font-size:10px;color:#b0a490;font-style:normal;letter-spacing:1.5px;
                   text-transform:uppercase;font-family:'IBM Plex Mono',monospace;
                   margin-top:8px;display:block;">
        &mdash; Martin Scorsese
      </cite>
    </div>""", unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;color:#c4b89e;
                letter-spacing:1px;line-height:2;text-align:center;padding-top:4px;">
      POWERED BY TMDB API<br>COSINE SIMILARITY MODEL
    </div>""", unsafe_allow_html=True)