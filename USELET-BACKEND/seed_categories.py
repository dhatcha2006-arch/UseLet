from app import create_app, db
from app.models.category import Category

CATEGORIES = [
    ("Cameras & Photography", "DSLRs, mirrorless cameras, lenses, gimbals & lighting."),
    ("Electronics", "Projectors, VR headsets, drones, speakers & laptops."),
    ("Tools & Equipment", "Power drills, pressure washers, ladders & workshop gear."),
    ("Camping & Outdoor", "Tents, sleeping bags, trekking backpacks & portable stoves."),
    ("Musical Instruments", "Acoustic/electric guitars, keyboards, mics & audio interfaces."),
    ("Sports Equipment", "Badminton rackets, footballs, cycles, yoga & fitness gear."),
]

app = create_app()

with app.app_context():
    for name, desc in CATEGORIES:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name, description=desc, status="active"))
    db.session.commit()
    print("Categories seeded.")
