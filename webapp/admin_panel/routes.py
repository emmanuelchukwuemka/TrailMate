from flask import Blueprint, render_template, redirect, url_for, flash

from webapp.decorators import role_required
from webapp.extensions import db
from webapp.models import (
    ROLE_ADMIN,
    ROLE_GUIDE,
    User,
    GuideProfile,
    Booking,
    Review,
    BOOKING_PENDING,
    BOOKING_ACCEPTED,
    BOOKING_COMPLETED,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@role_required(ROLE_ADMIN)
def dashboard():
    stats = {
        "total_users": User.query.count(),
        "total_guides": GuideProfile.query.count(),
        "verified_guides": GuideProfile.query.filter_by(is_verified=True).count(),
        "total_bookings": Booking.query.count(),
        "pending_bookings": Booking.query.filter_by(status=BOOKING_PENDING).count(),
        "accepted_bookings": Booking.query.filter_by(status=BOOKING_ACCEPTED).count(),
        "completed_bookings": Booking.query.filter_by(status=BOOKING_COMPLETED).count(),
        "total_reviews": Review.query.count(),
    }
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()
    return render_template(
        "admin/dashboard.html", stats=stats, recent_users=recent_users, recent_bookings=recent_bookings
    )


@admin_bp.route("/users")
@role_required(ROLE_ADMIN)
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/guides/<int:guide_id>/verify", methods=["POST"])
@role_required(ROLE_ADMIN)
def verify_guide(guide_id):
    guide = GuideProfile.query.get_or_404(guide_id)
    guide.is_verified = True
    db.session.commit()
    flash(f"{guide.user.full_name} has been verified.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/guides/<int:guide_id>/unverify", methods=["POST"])
@role_required(ROLE_ADMIN)
def unverify_guide(guide_id):
    guide = GuideProfile.query.get_or_404(guide_id)
    guide.is_verified = False
    db.session.commit()
    flash(f"Verification revoked for {guide.user.full_name}.", "info")
    return redirect(url_for("admin.users"))


@admin_bp.route("/reviews")
@role_required(ROLE_ADMIN)
def reviews():
    all_reviews = Review.query.order_by(Review.created_at.desc()).all()
    return render_template("admin/reviews.html", reviews=all_reviews)


@admin_bp.route("/reviews/<int:review_id>/flag", methods=["POST"])
@role_required(ROLE_ADMIN)
def flag_review(review_id):
    review = Review.query.get_or_404(review_id)
    review.is_flagged = not review.is_flagged
    db.session.commit()
    flash("Review flag status updated.", "info")
    return redirect(url_for("admin.reviews"))


@admin_bp.route("/reviews/<int:review_id>/delete", methods=["POST"])
@role_required(ROLE_ADMIN)
def delete_review(review_id):
    review = Review.query.get_or_404(review_id)
    guide_profile = review.booking.experience.guide
    db.session.delete(review)
    db.session.commit()
    guide_profile.recalculate_average_rating()
    db.session.commit()
    flash("Review removed.", "info")
    return redirect(url_for("admin.reviews"))
