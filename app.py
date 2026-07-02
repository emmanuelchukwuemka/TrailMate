from webapp import create_app
from webapp.extensions import db
from webapp.models import User, GuideProfile, Experience, ROLE_ADMIN, ROLE_GUIDE, ROLE_TOURIST

app = create_app()


@app.cli.command("init-db")
def init_db():
    """Create all database tables."""
    db.create_all()
    print("Database tables created.")


@app.cli.command("create-admin")
def create_admin():
    """Create a default admin account (admin@trailmate.com / Admin@12345) if none exists."""
    existing = User.query.filter_by(role=ROLE_ADMIN).first()
    if existing:
        print(f"An admin already exists: {existing.email}")
        return

    admin = User(full_name="Site Administrator", email="admin@trailmate.com", role=ROLE_ADMIN)
    admin.set_password("Admin@12345")
    db.session.add(admin)
    db.session.commit()
    print("Admin created: admin@trailmate.com / Admin@12345")


@app.cli.command("seed-demo")
def seed_demo():
    """Populate the database with a couple of demo guides, experiences, and a tourist."""
    if User.query.filter_by(email="amaka.guide@trailmate.com").first():
        print("Demo data already seeded.")
        return

    guide1 = User(full_name="Amaka Eze", email="amaka.guide@trailmate.com", role=ROLE_GUIDE)
    guide1.set_password("Guide@12345")
    guide2 = User(full_name="Tunde Bakare", email="tunde.guide@trailmate.com", role=ROLE_GUIDE)
    guide2.set_password("Guide@12345")
    tourist = User(full_name="Chidi Okafor", email="chidi.tourist@trailmate.com", role=ROLE_TOURIST)
    tourist.set_password("Tourist@12345")

    db.session.add_all([guide1, guide2, tourist])
    db.session.commit()

    guide1.guide_profile.bio = "Umudike-based cultural historian with 8 years of guiding experience."
    guide1.guide_profile.specializations = "Cultural Tours, Historical Sites"
    guide1.guide_profile.languages = "English, Igbo"
    guide1.guide_profile.is_verified = True

    guide2.guide_profile.bio = "Adventure guide specializing in nature trails around Abia State."
    guide2.guide_profile.specializations = "Adventure, Nature & Wildlife"
    guide2.guide_profile.languages = "English, Yoruba"
    guide2.guide_profile.is_verified = False

    db.session.add(
        Experience(
            guide_id=guide1.guide_profile.id,
            title="Umudike Cultural Heritage Walk",
            description="Explore the rich cultural history of Umudike with a knowledgeable local historian.",
            location="Umudike, Abia State",
            category="cultural",
            price=8500,
            duration_hours=3,
        )
    )
    db.session.add(
        Experience(
            guide_id=guide2.guide_profile.id,
            title="Azumini Blue River Adventure",
            description="A scenic hike and boat trip along the famous Azumini Blue River.",
            location="Azumini, Abia State",
            category="adventure",
            price=15000,
            duration_hours=5,
        )
    )
    db.session.commit()
    print("Demo data seeded: 2 guides, 2 experiences, 1 tourist.")


@app.cli.command("seed-more")
def seed_more():
    """Add additional guides and experiences covering every category for a richer demo catalog."""
    if User.query.filter_by(email="ngozi.guide@trailmate.com").first():
        print("Additional demo data already seeded.")
        return

    guides_data = [
        dict(
            full_name="Ngozi Umeh",
            email="ngozi.guide@trailmate.com",
            bio="Passionate food guide showcasing authentic Igbo cuisine and street food culture.",
            specializations="Culinary Experience, Cultural Tours",
            languages="English, Igbo",
            verified=True,
            experience=dict(
                title="Umuahia Street Food & Market Tour",
                description="Taste authentic local delicacies and explore a vibrant traditional market with a native food expert.",
                location="Umuahia, Abia State",
                category="culinary",
                price=6500,
                duration_hours=2.5,
            ),
        ),
        dict(
            full_name="Femi Adebayo",
            email="femi.guide@trailmate.com",
            bio="City tour specialist covering Aba's commercial districts and hidden gems.",
            specializations="City Tour, Shopping",
            languages="English, Yoruba, Igbo",
            verified=True,
            experience=dict(
                title="Aba City & Market Explorer",
                description="A guided walk through Aba's famous markets, industrial hubs, and local craft workshops.",
                location="Aba, Abia State",
                category="city",
                price=7000,
                duration_hours=4,
            ),
        ),
        dict(
            full_name="Grace Okonkwo",
            email="grace.guide@trailmate.com",
            bio="Nature enthusiast and certified eco-guide for Abia's forest reserves and wildlife trails.",
            specializations="Nature & Wildlife, Adventure",
            languages="English, Igbo",
            verified=False,
            experience=dict(
                title="Ibeku Forest Reserve Nature Trail",
                description="A guided nature walk through lush forest reserve trails with birdwatching and wildlife spotting.",
                location="Ibeku, Abia State",
                category="nature",
                price=9500,
                duration_hours=3.5,
            ),
        ),
        dict(
            full_name="Emeka Nwosu",
            email="emeka.guide@trailmate.com",
            bio="Local historian focused on colonial-era landmarks and heritage sites across Abia State.",
            specializations="Historical Site, Cultural Tours",
            languages="English, Igbo, French",
            verified=True,
            experience=dict(
                title="National War Museum Heritage Tour",
                description="An in-depth guided tour of the National War Museum and surrounding historical landmarks.",
                location="Umuahia, Abia State",
                category="historical",
                price=5000,
                duration_hours=2,
            ),
        ),
        dict(
            full_name="Blessing Ike",
            email="blessing.guide@trailmate.com",
            bio="Adventure and hiking guide leading trips across Abia's most scenic hill trails.",
            specializations="Adventure",
            languages="English, Igbo",
            verified=True,
            experience=dict(
                title="Okpuala Ngwa Hill Hiking Expedition",
                description="A full-day hiking adventure up the scenic Okpuala Ngwa hills with a certified adventure guide.",
                location="Ngwa, Abia State",
                category="adventure",
                price=12000,
                duration_hours=6,
            ),
        ),
        dict(
            full_name="Adaeze Chukwu",
            email="adaeze.guide@trailmate.com",
            bio="Cultural ambassador specializing in traditional festivals, masquerades, and folklore tours.",
            specializations="Cultural Tours",
            languages="English, Igbo",
            verified=True,
            experience=dict(
                title="Traditional Masquerade & Folklore Experience",
                description="Witness traditional masquerade displays and hear captivating local folklore from a cultural expert.",
                location="Ikwuano, Abia State",
                category="cultural",
                price=7500,
                duration_hours=3,
            ),
        ),
    ]

    created_experiences = 0
    for data in guides_data:
        guide_user = User(full_name=data["full_name"], email=data["email"], role=ROLE_GUIDE)
        guide_user.set_password("Guide@12345")
        db.session.add(guide_user)
        db.session.commit()

        profile = guide_user.guide_profile
        profile.bio = data["bio"]
        profile.specializations = data["specializations"]
        profile.languages = data["languages"]
        profile.is_verified = data["verified"]

        exp = data["experience"]
        db.session.add(
            Experience(
                guide_id=profile.id,
                title=exp["title"],
                description=exp["description"],
                location=exp["location"],
                category=exp["category"],
                price=exp["price"],
                duration_hours=exp["duration_hours"],
            )
        )
        created_experiences += 1

    db.session.commit()
    print(f"Additional demo data seeded: {len(guides_data)} guides, {created_experiences} experiences.")


if __name__ == "__main__":
    app.run(debug=True)
