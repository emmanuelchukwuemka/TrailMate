from datetime import date

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    PasswordField,
    SelectField,
    TextAreaField,
    DecimalField,
    FloatField,
    DateField,
    TimeField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from webapp.models import User

CATEGORY_CHOICES = [
    ("cultural", "Cultural Tour"),
    ("adventure", "Adventure"),
    ("culinary", "Culinary Experience"),
    ("city", "City Tour"),
    ("nature", "Nature & Wildlife"),
    ("historical", "Historical Site"),
]


class RegistrationForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=150)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=150)])
    role = SelectField(
        "I am registering as a",
        choices=[(("tourist"), "Tourist"), (("guide"), "Local Tour Guide")],
        validators=[DataRequired()],
    )
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )

    def validate_email(self, field):
        existing = User.query.filter_by(email=field.data.lower().strip()).first()
        if existing:
            raise ValidationError("An account with this email address already exists.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])


class GuideProfileForm(FlaskForm):
    bio = TextAreaField("Bio", validators=[Optional(), Length(max=2000)])
    specializations = StringField(
        "Specializations (comma-separated)", validators=[Optional(), Length(max=255)]
    )
    languages = StringField(
        "Languages Spoken (comma-separated)", validators=[Optional(), Length(max=255)]
    )
    profile_image = FileField(
        "Profile Image", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "gif", "webp"])]
    )


class ExperienceForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=3, max=150)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=3000)])
    location = StringField("Location", validators=[DataRequired(), Length(max=150)])
    category = SelectField("Category", choices=CATEGORY_CHOICES, validators=[DataRequired()])
    price = DecimalField("Price (NGN)", validators=[DataRequired(), NumberRange(min=0)])
    duration_hours = FloatField(
        "Duration (hours)", validators=[DataRequired(), NumberRange(min=0.5, max=72)]
    )


class BookingForm(FlaskForm):
    booking_date = DateField("Preferred Date", validators=[DataRequired()])
    booking_time = TimeField("Preferred Time", validators=[DataRequired()])
    notes = TextAreaField("Notes for the guide", validators=[Optional(), Length(max=1000)])

    def validate_booking_date(self, field):
        if field.data < date.today():
            raise ValidationError("Booking date must be in the future.")


class ReviewForm(FlaskForm):
    rating = SelectField(
        "Rating",
        choices=[(str(i), f"{i} Star{'s' if i > 1 else ''}") for i in range(5, 0, -1)],
        validators=[DataRequired()],
    )
    comment = TextAreaField("Your Review", validators=[DataRequired(), Length(min=5, max=2000)])


class SearchForm(FlaskForm):
    class Meta:
        csrf = False

    query = StringField("Search")
    location = StringField("Location")
    category = SelectField(
        "Category", choices=[("", "All Categories")] + CATEGORY_CHOICES, validators=[Optional()]
    )
    language = StringField("Language")
    min_rating = SelectField(
        "Minimum Rating",
        choices=[("", "Any Rating")] + [(str(i), f"{i}+ Stars") for i in range(1, 5)],
        validators=[Optional()],
    )
