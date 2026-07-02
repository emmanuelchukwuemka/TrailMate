from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from webapp.decorators import role_required
from webapp.extensions import db
from webapp.forms import BookingForm, ReviewForm
from webapp.models import (
    ROLE_TOURIST,
    ROLE_GUIDE,
    Booking,
    Experience,
    Review,
    BOOKING_PENDING,
    BOOKING_ACCEPTED,
    BOOKING_DECLINED,
    BOOKING_COMPLETED,
)

bookings_bp = Blueprint("bookings", __name__)


def _guide_has_conflict(guide_id, booking_date, exclude_booking_id=None):
    """A guide is considered unavailable on a date if they already have an
    accepted booking for that date across any of their experience listings."""
    query = (
        Booking.query.join(Experience)
        .filter(
            Experience.guide_id == guide_id,
            Booking.booking_date == booking_date,
            Booking.status == BOOKING_ACCEPTED,
        )
    )
    if exclude_booking_id:
        query = query.filter(Booking.id != exclude_booking_id)
    return db.session.query(query.exists()).scalar()


@bookings_bp.route("/book/<int:experience_id>", methods=["GET", "POST"])
@role_required(ROLE_TOURIST)
def new_booking(experience_id):
    experience = Experience.query.get_or_404(experience_id)
    form = BookingForm()

    if form.validate_on_submit():
        if _guide_has_conflict(experience.guide_id, form.booking_date.data):
            flash("This guide is unavailable on the selected date. Please choose another date.", "danger")
            return render_template("bookings/new.html", form=form, experience=experience)

        booking = Booking(
            tourist_id=current_user.id,
            experience_id=experience.id,
            booking_date=form.booking_date.data,
            booking_time=form.booking_time.data,
            notes=form.notes.data,
            status=BOOKING_PENDING,
        )
        db.session.add(booking)
        db.session.commit()
        flash("Booking request submitted. The guide will review it shortly.", "success")
        return redirect(url_for("bookings.history"))

    return render_template("bookings/new.html", form=form, experience=experience)


@bookings_bp.route("/bookings/history")
@role_required(ROLE_TOURIST)
def history():
    bookings = (
        Booking.query.filter_by(tourist_id=current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return render_template("bookings/history.html", bookings=bookings)


@bookings_bp.route("/guide/bookings")
@role_required(ROLE_GUIDE)
def guide_requests():
    guide_id = current_user.guide_profile.id
    bookings = (
        Booking.query.join(Experience)
        .filter(Experience.guide_id == guide_id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return render_template("bookings/guide_requests.html", bookings=bookings)


def _get_owned_booking_or_403(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.experience.guide_id != current_user.guide_profile.id:
        abort(403)
    return booking


@bookings_bp.route("/guide/bookings/<int:booking_id>/accept", methods=["POST"])
@role_required(ROLE_GUIDE)
def accept_booking(booking_id):
    booking = _get_owned_booking_or_403(booking_id)

    if _guide_has_conflict(current_user.guide_profile.id, booking.booking_date, exclude_booking_id=booking.id):
        flash("You already have an accepted booking on this date.", "danger")
        return redirect(url_for("bookings.guide_requests"))

    booking.status = BOOKING_ACCEPTED
    db.session.commit()
    flash("Booking accepted.", "success")
    return redirect(url_for("bookings.guide_requests"))


@bookings_bp.route("/guide/bookings/<int:booking_id>/decline", methods=["POST"])
@role_required(ROLE_GUIDE)
def decline_booking(booking_id):
    booking = _get_owned_booking_or_403(booking_id)
    booking.status = BOOKING_DECLINED
    db.session.commit()
    flash("Booking declined.", "info")
    return redirect(url_for("bookings.guide_requests"))


@bookings_bp.route("/guide/bookings/<int:booking_id>/complete", methods=["POST"])
@role_required(ROLE_GUIDE)
def complete_booking(booking_id):
    booking = _get_owned_booking_or_403(booking_id)
    booking.status = BOOKING_COMPLETED
    db.session.commit()
    flash("Booking marked as completed. The tourist can now leave a review.", "success")
    return redirect(url_for("bookings.guide_requests"))


@bookings_bp.route("/bookings/<int:booking_id>/review", methods=["GET", "POST"])
@role_required(ROLE_TOURIST)
def submit_review(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.tourist_id != current_user.id:
        abort(403)
    if booking.status != BOOKING_COMPLETED:
        flash("You can only review completed bookings.", "warning")
        return redirect(url_for("bookings.history"))
    if booking.review is not None:
        flash("You have already reviewed this booking.", "info")
        return redirect(url_for("bookings.history"))

    form = ReviewForm()
    if form.validate_on_submit():
        review = Review(
            booking_id=booking.id,
            rating=int(form.rating.data),
            comment=form.comment.data.strip(),
        )
        db.session.add(review)
        db.session.commit()

        guide_profile = booking.experience.guide
        guide_profile.recalculate_average_rating()
        db.session.commit()

        flash("Thank you for your review!", "success")
        return redirect(url_for("bookings.history"))

    return render_template("bookings/review_form.html", form=form, booking=booking)
