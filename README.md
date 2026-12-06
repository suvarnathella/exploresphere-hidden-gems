# ExploreSphere — Hidden Gems Discovery

A full-stack web application built with **FastAPI, SQLAlchemy, MySQL (`pymysql`), Pydantic, and Jinja2** that discovers and ranks lesser-known, uncrowded travel destinations using a weighted **Hidden Gem Score**.

---

## Overview

Most travel platforms rank places by review volume and popularity, pushing travelers toward overcrowded spots. **ExploreSphere** takes the opposite approach—evaluating destinations based on crowd levels, uniqueness, accessibility, and traveler ratings to highlight peaceful, offbeat locations.

---

## Key Features

- **Hidden Gem Score Engine:** Automatically calculates a 0–100 discovery score when a destination is added and recalculates it live as new reviews come in.
- **Travel Preference Filtering (`/dashboard`):** Filter destinations by location, category, maximum budget (`₹`), trip duration (days), and a **"Less Crowded"** filter while logging search preferences in MySQL.
- **Nearby Places Discovery (`/item/{id}`):** Automatically detects the destination's primary district/region and displays clickable nearby hidden gems on the detail page.
- **Live Visitor Reviews:** Submit a 1–5 star rating and review to dynamically update the destination's quality score and overall ranking.
- **Full CRUD & Auto-Seeding:** Create and delete destinations with Pydantic validation, relational cascade cleanup, and automatic database table creation and sample seeding on first launch.

---

## Hidden Gem Score Formula

$$\text{Gem Score} = 0.30(Q) + 0.25(L) + 0.20(U) + 0.15(A) + 0.10(C)$$

| Factor | Weight | Calculation / Scale |
| :--- | :---: | :--- |
| **$Q$ — Visitor Quality** | 30% | `(AVG(rating) / 5) * 100` |
| **$L$ — Low Popularity** | 25% | `100 - popularity` |
| **$U$ — Uniqueness** | 20% | `0 – 100` |
| **$A$ — Accessibility** | 15% | `0 – 100` |
| **$C$ — Low Crowd Level** | 10% | `100 - crowd_level` |

---

## Database Schema (6 Tables)

- **`categories`** — Destination categories (*Waterfalls*, *Lakes*, *Hills & Viewpoints*, *Historical & Caves*)
- **`destinations`** — Core place info, cost, duration, best season, distance, and image URL
- **`destination_stats`** — One-to-one metrics (`popularity`, `crowd_level`, `uniqueness`, `accessibility`)
- **`gem_scores`** — One-to-one calculated scores (`quality_score`, `final_score`)
- **`reviews`** — One-to-many visitor ratings (1–5) and comments
- **`travel_preferences`** — Logs search filter queries (`interest`, `budget`, `duration`)

---

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn
- **Database & ORM:** MySQL, SQLAlchemy, PyMySQL
- **Validation:** Pydantic
- **Frontend:** Jinja2, HTML5, CSS3, Bootstrap 5

---

## Project Structure

```text
hiddengem/
├── database.py          # MySQL engine & session setup (SQLAlchemy URL.create)
├── dependencies.py      # Database session dependency
├── models.py            # 6 SQLAlchemy ORM models & score computation
├── schemas.py           # Pydantic request validation schemas
├── main.py              # FastAPI routes, filtering, review updates & seeding
├── requirements.txt     # Project dependencies
└── templates/
    ├── home.html        # Landing page with category filters & top-ranked gems
    ├── dashboard.html   # Filterable discovery board
    ├── single_item.html # Destination details, score breakdown, reviews & nearby places
    └── item_form.html   # Form to add new hidden gems
```

---

## How to Run Locally

1. **Clone the repository**
   ```bash
   git clone [https://github.com/suvarnathella/exploresphere-hidden-gems.git]
   cd exploresphere
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create the MySQL database**
   ```sql
   CREATE DATABASE hidden_gems_discovery_db;
   ```
   *(Update `username`, `password`, and `port` inside `database.py` to match your local MySQL setup.)*

5. **Start the server**
   ```bash
   uvicorn main:app --reload
   ```

6. **Open in browser**
   - Web App: `http://127.0.0.1:8000`
   - API Docs: `http://127.0.0.1:8000/docs`

---

## Walkthrough & Feature Testing

1. **Explore Top Gems (`/`):** View the highest-scoring destinations on the home page or click an interest button (e.g., *Waterfalls*, *Lakes*) to jump straight to filtered results.
2. **Filter by Travel Preferences (`/dashboard`):** Search by location (such as `Mulugu`), set a maximum budget (`₹2000`), check **Less Crowded**, and click **Search**. Filter criteria are also logged to the `travel_preferences` table.
3. **Discover Nearby Places (`/item/2`):** Open **Laknavaram Lake** to view **Bogatha Waterfall** automatically recommended in the **Places Near** sidebar via district matching.
4. **Live Score Recalculation:** Submit a 1–5 star rating and review on any destination detail page to trigger a live SQL `AVG()` recalculation and watch **Visitor Quality (Q)** and the overall **Gem Score** update immediately.
5. **Create & Delete Destinations (`/item/new/form`):** Use **+ Submit Hidden Gem** to add a new destination with Pydantic validation and automatic score calculation, or test cascade deletion from any detail page.
