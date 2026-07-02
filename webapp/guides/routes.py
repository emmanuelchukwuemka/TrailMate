from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from webapp.decorators import role_required
from webapp.extensions import db
from webapp.forms import GuideProfileForm, ExperienceForm
from webapp.models import ROLE_GUIDE, Experience, BOOKING_PENDING, BOOKING_ACCEPTED
from webapp.utils import save_uploaded_image

guides_bp = Blueprint("guides", __name__, url_prefix="/guide")


@guides_bp.route("/dashboard")
@role_required(ROLE_GUIDE)
def dashboard():
    profile = current_user.guide_profile
    experiences = profile.experiences.order_by(Experience.created_at.desc()).all()
    pending_count = sum(
        1 for exp in experiences for b in exp.bookings if b.status == BOOKING_PENDING
    )
    upcoming_count = sum(
        1 for exp in experiences for b in exp.bookings if b.status == BOOKING_ACCEPTED
    )
    return render_template(
        "guides/dashboard.html",
        profile=profile,
        experiences=experiences,
        pending_count=pending_count,
        upcoming_count=upcoming_count,
    )


@guides_bp.route("/profile", methods=["GET", "POST"])
@role_required(ROLE_GUIDE)
def edit_profile():
    profile = current_user.guide_profile
    form = GuideProfileForm(obj=profile)

    if form.validate_on_submit():
        profile.bio = form.bio.data
        profile.specializations = form.specializations.data
        profile.languages = form.languages.data

        saved_filename = save_uploaded_image(form.profile_image.data)
        if saved_filename:
            profile.profile_image = saved_filename

        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("guides.dashboard"))

    return render_template("guides/profile_form.html", form=form, profile=profile)


@guides_bp.route("/experiences/new", methods=["GET", "POST"])
@role_required(ROLE_GUIDE)
def new_experience():
    form = ExperienceForm()
    if form.validate_on_submit():
        experience = Experience(
            guide_id=current_user.guide_profile.id,
            title=form.title.data.strip(),
            description=form.description.data,
            location=form.location.data.strip(),
            category=form.category.data,
            price=form.price.data,
            duration_hours=form.duration_hours.data,
        )
        db.session.add(experience)
        db.session.commit()
        flash("Experience listing created.", "success")
        return redirect(url_for("guides.dashboard"))

    return render_template("guides/experience_form.html", form=form, mode="create")


@guides_bp.route("/experiences/<int:experience_id>/edit", methods=["GET", "POST"])
@role_required(ROLE_GUIDE)
def edit_experience(experience_id):
    experience = Experience.query.get_or_404(experience_id)
    if experience.guide_id != current_user.guide_profile.id:
        abort(403)

    form = ExperienceForm(obj=experience)
    if form.validate_on_submit():
        experience.title = form.title.data.strip()
        experience.description = form.description.data
        experience.location = form.location.data.strip()
        experience.category = form.category.data
        experience.price = form.price.data
        experience.duration_hours = form.duration_hours.data
        db.session.commit()
        flash("Experience listing updated.", "success")
        return redirect(url_for("guides.dashboard"))

    return render_template("guides/experience_form.html", form=form, mode="edit", experience=experience)


@guides_bp.route("/experiences/<int:experience_id>/delete", methods=["POST"])
@role_required(ROLE_GUIDE)
def delete_experience(experience_id):
    experience = Experience.query.get_or_404(experience_id)
    if experience.guide_id != current_user.guide_profile.id:
        abort(403)

    db.session.delete(experience)
    db.session.commit()
    flash("Experience listing removed.", "info")
    return redirect(url_for("guides.dashboard"))
