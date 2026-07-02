from datetime import datetime, date as date_cls

from flask_login import UserMixin
from sqlalchemy import event
from werkzeug.security import generate_password_hash, check_password_hash

from webapp.extensions import db

ROLE_TOURIST = "tourist"
ROLE_GUIDE = "guide"
ROLE_ADMIN = "admin"

BOOKING_PENDING = "pending"
BOOKING_ACCEPTED = "accepted"
BOOKING_DECLINED = "declined"
BOOKING_COMPLETED = "completed"
BOOKING_CANCELLED = "cancelled"


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_TOURIST)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    guide_profile = db.relationship(
        "GuideProfile", backref="user", uselist=False, cascade="all, delete-orphan"
    )
    bookings = db.relationship(
        "Booking", backref="tourist", lazy="dynamic", foreign_keys="Booking.tourist_id"
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password, method="pbkdf2:sha256")

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_guide(self):
        return self.role == ROLE_GUIDE

    @property
    def is_tourist(self):
        return self.role == ROLE_TOURIST

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


@event.listens_for(User, "after_insert")
def create_guide_profile(mapper, connection, target):
    """Mirrors the reference project's post_save signal: auto-create a
    GuideProfile row whenever a User with role='guide' is created."""
    if target.role == ROLE_GUIDE:
        connection.execute(
            GuideProfile.__table__.insert().values(
                user_id=target.id,
                bio="",
                specializations="",
                languages="",
                profile_image=None,
                is_verified=False,
                average_rating=0.0,
                created_at=datetime.utcnow(),
            )
        )


class GuideProfile(db.Model):
    __tablename__ = "guide_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    bio = db.Column(db.Text, default="")
    specializations = db.Column(db.String(255), default="")
    languages = db.Column(db.String(255), default="")
    profile_image = db.Column(db.String(255), nullable=True)
    is_verified = db.Column(db.Boolean, default=False)
    average_rating = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    experiences = db.relationship(
        "Experience", backref="guide", lazy="dynamic", cascade="all, delete-orphan"
    )

    def recalculate_average_rating(self):
        ratings = [
            review.rating
            for experience in self.experiences
            for booking in experience.bookings
            for review in ([booking.review] if booking.review else [])
        ]
        self.average_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0.0

    def specializations_list(self):
        return [s.strip() for s in self.specializations.split(",") if s.strip()]

    def languages_list(self):
        return [l.strip() for l in self.languages.split(",") if l.strip()]

    def __repr__(self):
        return f"<GuideProfile user_id={self.user_id}>"


class Experience(db.Model):
    __tablename__ = "experiences"

    id = db.Column(db.Integer, primary_key=True)
    guide_id = db.Column(db.Integer, db.ForeignKey("guide_profiles.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, default="")
    location = db.Column(db.String(150), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False, index=True)
    price = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    duration_hours = db.Column(db.Float, nullable=False, default=1.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship(
        "Booking", backref="experience", lazy="dynamic", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Experience {self.title}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    tourist_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    experience_id = db.Column(db.Integer, db.ForeignKey("experiences.id"), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    booking_time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(20), nullable=False, default=BOOKING_PENDING, index=True)
    notes = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    review = db.relationship(
        "Review", backref="booking", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Booking #{self.id} status={self.status}>"


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), unique=True, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, default="")
    is_flagged = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Review booking_id={self.booking_id} rating={self.rating}>"
