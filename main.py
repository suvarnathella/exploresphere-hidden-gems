from typing import Optional

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

import models
import schemas
from database import SessionLocal, engine
from dependencies import get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="ExploreSphere - Hidden Gems Discovery")
templates = Jinja2Templates(directory="templates")


def seed_data(db: Session):
    if db.query(models.Category).first():
        return

    cats = [
        models.Category(name="Waterfalls"),
        models.Category(name="Lakes"),
        models.Category(name="Hills & Viewpoints"),
        models.Category(name="Historical & Caves"),
    ]
    db.add_all(cats)
    db.commit()

    cat_map = {c.name: c.id for c in db.query(models.Category).all()}

    samples = [
        {
            "dest": models.Destination(
                name="Bheemuni Paadam Waterfalls",
                description="A scenic 70-foot waterfall surrounded by rocky landscapes and forest greenery.",
                location="Mahabubabad, Telangana",
                why_hidden="Tucked inside Gudur forest away from mainstream highway tourist routes.",
                image_url="https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=900&q=80",
                estimated_cost=1500,
                duration_days=1,
                best_season="July to December",
                distance="200 km from Hyderabad",
                nearby_attractions="Pakhal Lake, Ramappa Temple",
                category_id=cat_map["Waterfalls"],
            ),
            "stats": models.DestinationStats(popularity=20, crowd_level=18, uniqueness=86, accessibility=70),
            "quality": 88.0,
        },
        {
            "dest": models.Destination(
                name="Laknavaram Lake",
                description="A tranquil lake surrounded by forested hills and connected across islands by a suspension bridge.",
                location="Mulugu, Telangana",
                why_hidden="Quiet island trails and forested surroundings remain peaceful compared to city lakes.",
                image_url="https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=900&q=80",
                estimated_cost=1800,
                duration_days=1,
                best_season="August to February",
                distance="215 km from Hyderabad",
                nearby_attractions="Bogatha Waterfall, Medaram",
                category_id=cat_map["Lakes"],
            ),
            "stats": models.DestinationStats(popularity=30, crowd_level=25, uniqueness=90, accessibility=80),
            "quality": 91.0,
        },
        {
            "dest": models.Destination(
                name="Bogatha Waterfall",
                description="Known as the 'Niagara of Telangana', this wide multi-stream waterfall plunges down stepped rock formations.",
                location="Mulugu, Telangana",
                why_hidden="Located deep in Mulugu forest range near the Chhattisgarh border, rewarding travelers willing to take a scenic drive.",
                image_url="https://images.unsplash.com/photo-1546587348-d12660c30c50?auto=format&fit=crop&w=900&q=80",
                estimated_cost=2000,
                duration_days=1,
                best_season="July to November",
                distance="325 km from Hyderabad",
                nearby_attractions="Laknavaram Lake, Eturnagaram Wildlife Sanctuary",
                category_id=cat_map["Waterfalls"],
            ),
            "stats": models.DestinationStats(popularity=24, crowd_level=22, uniqueness=94, accessibility=62),
            "quality": 92.0,
        },
        {
            "dest": models.Destination(
                name="Akkamahadevi Caves",
                description="Naturally formed ancient quartzite caves inside Nallamala forest overlooking the Krishna River.",
                location="Nagarkurnool, Telangana",
                why_hidden="Reached via a scenic river gorge boat ride followed by a short forest trek.",
                image_url="https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=900&q=80",
                estimated_cost=2000,
                duration_days=1,
                best_season="October to March",
                distance="220 km from Hyderabad",
                nearby_attractions="Mallela Theertham, Srisailam Dam",
                category_id=cat_map["Historical & Caves"],
            ),
            "stats": models.DestinationStats(popularity=15, crowd_level=12, uniqueness=95, accessibility=60),
            "quality": 89.0,
        },
    ]

    for item in samples:
        db.add(item["dest"])
        db.commit()
        db.refresh(item["dest"])

        stats = item["stats"]
        stats.destination_id = item["dest"].id
        db.add(stats)

        score = models.GemScore(destination_id=item["dest"].id, quality_score=item["quality"])
        score.compute_score(stats)
        db.add(score)
        db.commit()


@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    top_gems = (
        db.query(models.Destination)
        .join(models.GemScore)
        .order_by(models.GemScore.final_score.desc())
        .limit(3)
        .all()
    )
    categories = db.query(models.Category).all()
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={
            "top_gems": top_gems,
            "categories": categories,
        },
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(
    request: Request,
    location: Optional[str] = None,
    category_id: Optional[str] = None,
    max_budget: Optional[str] = None,
    duration: Optional[str] = None,
    less_crowded: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.Destination).join(models.DestinationStats).join(models.GemScore)

    if location and location.strip():
        query = query.filter(models.Destination.location.ilike(f"%{location.strip()}%"))

    if category_id and category_id.isdigit():
        query = query.filter(models.Destination.category_id == int(category_id))

    if max_budget and max_budget.isdigit():
        query = query.filter(models.Destination.estimated_cost <= int(max_budget))

    if duration and duration.isdigit():
        query = query.filter(models.Destination.duration_days <= int(duration))

    if less_crowded == "true":
        query = query.filter(models.DestinationStats.crowd_level <= 30.0)

    if any([category_id, max_budget, duration]):
        pref = models.TravelPreferences(
            interest=category_id or "All",
            budget=int(max_budget) if max_budget and max_budget.isdigit() else None,
            duration=int(duration) if duration and duration.isdigit() else None,
        )
        db.add(pref)
        db.commit()

    destinations = query.order_by(models.GemScore.final_score.desc()).all()
    categories = db.query(models.Category).all()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "destinations": destinations,
            "categories": categories,
            "filters": {
                "location": location or "",
                "category_id": category_id or "",
                "max_budget": max_budget or "",
                "duration": duration or "",
                "less_crowded": less_crowded or "",
            },
        },
    )


@app.get("/item/{item_id}", response_class=HTMLResponse)
def single_item(request: Request, item_id: int, db: Session = Depends(get_db)):
    gem = db.query(models.Destination).filter(models.Destination.id == item_id).first()
    if not gem:
        raise HTTPException(status_code=404, detail="Destination not found")

    primary_area = gem.location.split(",")[0].strip()

    nearby_places = (
        db.query(models.Destination)
        .join(models.GemScore)
        .filter(
            models.Destination.id != gem.id,
            models.Destination.location.ilike(f"%{primary_area}%"),
        )
        .order_by(models.GemScore.final_score.desc())
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="single_item.html",
        context={
            "gem": gem,
            "nearby_places": nearby_places,
            "primary_area": primary_area,
        },
    )


@app.post("/item/{item_id}/review")
def add_review(
    item_id: int,
    rating: int = Form(...),
    comment: str = Form(...),
    db: Session = Depends(get_db),
):
    gem = db.query(models.Destination).filter(models.Destination.id == item_id).first()
    if not gem:
        raise HTTPException(status_code=404, detail="Destination not found")

    validated = schemas.ReviewCreate(rating=rating, comment=comment.strip())
    review = models.Reviews(
        destination_id=gem.id,
        rating=validated.rating,
        comment=validated.comment,
    )
    db.add(review)
    db.commit()

    avg_rating = (
        db.query(func.avg(models.Reviews.rating))
        .filter(models.Reviews.destination_id == gem.id)
        .scalar()
    )
    if avg_rating and gem.gem_score and gem.stats:
        gem.gem_score.quality_score = round((float(avg_rating) / 5.0) * 100, 1)
        gem.gem_score.compute_score(gem.stats)
        db.commit()

    return RedirectResponse(url=f"/item/{gem.id}", status_code=303)


@app.get("/item/new/form", response_class=HTMLResponse)
def new_item_form(request: Request, db: Session = Depends(get_db)):
    categories = db.query(models.Category).all()
    return templates.TemplateResponse(
        request=request,
        name="item_form.html",
        context={
            "categories": categories,
            "gem": None,
        },
    )


@app.post("/item/new")
def create_item(
    name: str = Form(...),
    description: str = Form(...),
    location: str = Form(...),
    why_hidden: str = Form(...),
    image_url: str = Form(...),
    estimated_cost: int = Form(...),
    duration_days: int = Form(...),
    best_season: str = Form(...),
    distance: str = Form(...),
    nearby_attractions: str = Form(...),
    category_id: int = Form(...),
    popularity: float = Form(25.0),
    crowd_level: float = Form(20.0),
    uniqueness: float = Form(80.0),
    accessibility: float = Form(75.0),
    db: Session = Depends(get_db),
):
    validated = schemas.DestinationCreate(
        name=name,
        description=description,
        location=location,
        why_hidden=why_hidden,
        image_url=image_url,
        estimated_cost=estimated_cost,
        duration_days=duration_days,
        best_season=best_season,
        distance=distance,
        nearby_attractions=nearby_attractions,
        category_id=category_id,
        popularity=popularity,
        crowd_level=crowd_level,
        uniqueness=uniqueness,
        accessibility=accessibility,
    )

    new_dest = models.Destination(
        name=validated.name,
        description=validated.description,
        location=validated.location,
        why_hidden=validated.why_hidden,
        image_url=validated.image_url,
        estimated_cost=validated.estimated_cost,
        duration_days=validated.duration_days,
        best_season=validated.best_season,
        distance=validated.distance,
        nearby_attractions=validated.nearby_attractions,
        category_id=validated.category_id,
    )
    db.add(new_dest)
    db.commit()
    db.refresh(new_dest)

    stats = models.DestinationStats(
        destination_id=new_dest.id,
        popularity=validated.popularity,
        crowd_level=validated.crowd_level,
        uniqueness=validated.uniqueness,
        accessibility=validated.accessibility,
    )
    db.add(stats)

    score = models.GemScore(destination_id=new_dest.id, quality_score=80.0)
    score.compute_score(stats)
    db.add(score)
    db.commit()

    return RedirectResponse(url=f"/item/{new_dest.id}", status_code=303)


@app.post("/item/{item_id}/delete")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    gem = db.query(models.Destination).filter(models.Destination.id == item_id).first()
    if not gem:
        raise HTTPException(status_code=404, detail="Destination not found")
    db.delete(gem)
    db.commit()
    return RedirectResponse(url="/dashboard", status_code=303)