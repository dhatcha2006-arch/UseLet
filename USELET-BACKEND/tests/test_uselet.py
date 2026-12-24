from datetime import date, timedelta
import pytest
from app import create_app, db
from app.models.user import User
from app.models.category import Category


@pytest.fixture
def client():
    app = create_app("config.TestConfig")
    with app.app_context():
        db.create_all()
        admin = User(full_name="Admin", email="admin@uselet.in", phone="9876543210", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)
        db.session.add(Category(name="Cameras & Photography", status="active"))
        db.session.commit()
        yield app.test_client()
        db.drop_all()


def test_end_to_end_rental_flow(client):
    # 1. Register Seller & Buyer
    r = client.post("/api/auth/seller/register", json={
        "full_name": "Karthikeyan S", "email": "seller@uselet.in", "phone": "9876543211", "password": "Password123", "city": "Chennai"
    })
    assert r.status_code == 201

    # 2. Seller creates product (Pending)
    r = client.post("/api/seller/products", json={
        "category_id": 1, "name": "Canon EOS R6", "description": "Full frame", "rental_price_per_day": 500, "refundable_deposit": 500, "city": "Chennai", "area": "Adyar", "pickup_address": "14 Gandhi Nagar"
    })
    assert r.status_code == 201
    prod_id = r.get_json()["data"]["id"]
    assert r.get_json()["data"]["approval_status"] == "pending"

    # 3. Public cannot see pending product
    r = client.get(f"/api/products/{prod_id}")
    assert r.status_code == 404

    # 4. Admin approves product
    client.post("/api/auth/login", json={"email": "admin@uselet.in", "password": "Admin@123"})
    r = client.post(f"/api/admin/products/{prod_id}/approve")
    assert r.status_code == 200
    assert r.get_json()["data"]["approval_status"] == "approved"

    # 5. Buyer registers & books for 3 days (500*3 = 1500, comm 150, seller 1350, dep 500, total 2000)
    client.post("/api/auth/buyer/register", json={
        "full_name": "Surya Prakash", "email": "buyer@uselet.in", "phone": "9876543212", "password": "Password123", "city": "Chennai"
    })
    start = (date.today() + timedelta(days=1)).isoformat()
    end = (date.today() + timedelta(days=4)).isoformat()
    r = client.post("/api/buyer/bookings", json={"product_id": prod_id, "start_date": start, "end_date": end})
    assert r.status_code == 201
    booking = r.get_json()["data"]
    booking_id = booking["id"]
    assert booking["rental_days"] == 3
    assert booking["rental_subtotal"] == 1500.0
    assert booking["commission_amount"] == 150.0
    assert booking["seller_earnings"] == 1350.0
    assert booking["total_payable"] == 2000.0

    # 6. Demo payment success confirms booking
    r = client.post("/api/payments/demo", json={"booking_id": booking_id, "payment_method": "UPI"})
    assert r.status_code == 201
    pay_id = r.get_json()["data"]["id"]
    r = client.post(f"/api/payments/{pay_id}/simulate-success")
    assert r.status_code == 200
    assert r.get_json()["data"]["payment_status"] == "success"

    # 7. Overlapping booking is rejected
    r = client.post("/api/buyer/bookings", json={"product_id": prod_id, "start_date": start, "end_date": end})
    assert r.status_code == 400

    # 8. Pickup & Return completion
    client.post(f"/api/bookings/{booking_id}/buyer-confirm-pickup")
    client.post("/api/auth/login", json={"email": "seller@uselet.in", "password": "Password123"})
    r = client.post(f"/api/bookings/{booking_id}/seller-confirm-pickup", json={"condition_before": "Mint"})
    assert r.get_json()["data"]["booking_status"] == "active"

    client.post(f"/api/bookings/{booking_id}/seller-confirm-return", json={"condition_after": "Mint"})
    client.post("/api/auth/login", json={"email": "buyer@uselet.in", "password": "Password123"})
    r = client.post(f"/api/bookings/{booking_id}/buyer-confirm-return")
    assert r.get_json()["data"]["booking_status"] == "completed"

    # 9. Buyer submits review
    r = client.post("/api/reviews/", json={"booking_id": booking_id, "product_rating": 5, "seller_rating": 5, "review_text": "Great!"})
    assert r.status_code == 201

    # 10. Admin dashboard reports real stats
    client.post("/api/auth/login", json={"email": "admin@uselet.in", "password": "Admin@123"})
    r = client.get("/api/admin/dashboard")
    assert r.status_code == 200
    dash = r.get_json()["data"]
    assert dash["completed_bookings"] == 1
    assert dash["commission_revenue"] == 150.0
    assert dash["refunded_deposits"] == 500.0
