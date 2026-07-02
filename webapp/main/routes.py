from flask import Blueprint, render_template, request

from webapp.forms import SearchForm
from webapp.models import Experience, GuideProfile, db

main_bp = Blueprint("main", __name__)


def _apply_experience_filters(query, args):
    """Shared search/filter logic for experience listings (FR05)."""
    search_query = args.get("query", "").strip()
    location = args.get("location", "").strip()
    category = args.get("category", "").strip()
    language = args.get("language", "").strip()
    min_rating = args.get("min_rating", "").strip()

    if search_query:
        like = f"%{search_query}%"
        query = query.filter(
            db.or_(Experience.title.ilike(like), Experience.description.ilike(like))
        )
    if location:
        query = query.filter(Experience.location.ilike(f"%{location}%"))
    if category:
        query = query.filter(Experience.category == category)
    if language:
        query = query.join(GuideProfile).filter(GuideProfile.languages.ilike(f"%{language}%"))
    if min_rating:
        query = query.join(GuideProfile).filter(GuideProfile.average_rating >= float(min_rating))

    return query


@main_bp.route("/")
def index():
    featured = (
        Experience.query.join(GuideProfile)
        .order_by(GuideProfile.average_rating.desc(), Experience.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template("index.html", featured=featured)


@main_bp.route("/experiences")
def experience_list():
    form = SearchForm(request.args, meta={"csrf": False})
    query = Experience.query.join(GuideProfile)
    query = _apply_experience_filters(query, request.args)
    experiences = query.order_by(Experience.created_at.desc()).all()
    return render_template("main/experience_list.html", experiences=experiences, form=form)


@main_bp.route("/experiences/<int:experience_id>")
def experience_detail(experience_id):
    experience = Experience.query.get_or_404(experience_id)
    reviews = [
        booking.review
        for booking in experience.bookings.all()
        if booking.review is not None
    ]
    return render_template(
        "main/experience_detail.html", experience=experience, guide=experience.guide, reviews=reviews
    )


@main_bp.route("/guides/<int:guide_id>")
def guide_detail(guide_id):
    guide = GuideProfile.query.get_or_404(guide_id)
    experiences = guide.experiences.order_by(Experience.created_at.desc()).all()
    return render_template("main/guide_detail.html", guide=guide, experiences=experiences)
