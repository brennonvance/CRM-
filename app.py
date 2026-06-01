"""Partnership CRM for Brennon Vance and James Exarchou.

Tracks leads and MRR across two businesses: Submattic and Superbroker.
"""
from __future__ import annotations

import os
from datetime import date, datetime

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import text
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash


BUSINESSES = ("submattic", "superbroker")
BUSINESS_LABELS = {"submattic": "Submattic", "superbroker": "Superbroker"}
STATUSES = ("prospect", "customer", "lost")
STATUS_LABELS = {
    "prospect": "Prospect (follow up)",
    "customer": "Customer (paying)",
    "lost": "Lost",
}


db = SQLAlchemy()
login_manager = LoginManager()


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    display_name = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    leads = db.relationship("Lead", backref="owner", lazy="dynamic")

    def set_password(self, raw: str) -> None:
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw: str) -> bool:
        return check_password_hash(self.password_hash, raw)


class Lead(db.Model):
    __tablename__ = "leads"

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    business = db.Column(db.String(32), nullable=False)  # submattic / superbroker
    first_name = db.Column(db.String(120), nullable=False)
    last_name = db.Column(db.String(120), nullable=False)
    organization = db.Column(db.String(200), nullable=False, default="")
    monthly_amount = db.Column(db.Float, nullable=False, default=0.0)
    commission_pct = db.Column(db.Float, nullable=True)  # superbroker only
    status = db.Column(db.String(32), nullable=False, default="prospect")
    notes = db.Column(db.Text, nullable=False, default="")
    email = db.Column(db.String(200), nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    follow_up_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def monthly_commission(self) -> float:
        """Monthly $ commission for Superbroker leads."""
        if self.business != "superbroker" or self.commission_pct is None:
            return 0.0
        return round(float(self.monthly_amount) * float(self.commission_pct) / 100.0, 2)

    @property
    def mrr_contribution(self) -> float:
        """How much this lead contributes to MRR if they are a paying customer.

        For Submattic the MRR is the monthly payment. For Superbroker we only
        earn the commission, so that is what counts toward MRR.
        """
        if self.status != "customer":
            return 0.0
        if self.business == "superbroker":
            return self.monthly_commission
        return float(self.monthly_amount)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-change-me-please")
    db_path = os.path.join(app.instance_path, "crm.db")
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    register_routes(app)

    with app.app_context():
        db.create_all()
        _migrate_add_columns(app)
        seed_default_users()

    @app.context_processor
    def inject_globals():
        return {
            "BUSINESS_LABELS": BUSINESS_LABELS,
            "STATUS_LABELS": STATUS_LABELS,
            "today": date.today(),
            "all_users": User.query.order_by(User.id).all(),
        }

    return app


BOOKING_URL = "https://link.submattic.com/widget/booking/MSmZcZkBmle1d85fhPfG"


def _migrate_add_columns(app: Flask) -> None:
    """Safely add new nullable columns to existing databases."""
    new_cols = [("email", "VARCHAR(200)"), ("phone", "VARCHAR(50)")]
    with db.engine.connect() as conn:
        for col, col_type in new_cols:
            try:
                conn.execute(text(f"ALTER TABLE leads ADD COLUMN {col} {col_type}"))
                conn.commit()
            except Exception:
                pass  # Column already exists


def seed_default_users() -> None:
    """Create Brennon and James on first run with default password 'changeme'."""
    defaults = [
        ("brennon", "Brennon Vance"),
        ("james", "James Exarchou"),
    ]
    created = False
    for username, display in defaults:
        if not User.query.filter_by(username=username).first():
            user = User(username=username, display_name=display)
            user.set_password("changeme")
            db.session.add(user)
            created = True
    if created:
        db.session.commit()


def register_routes(app: Flask) -> None:
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                login_user(user)
                return redirect(url_for("dashboard"))
            flash("Invalid username or password.", "error")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    @app.route("/")
    @login_required
    def dashboard():
        users = User.query.order_by(User.id).all()
        # Build stats: {user_id: {business: {mrr, customers, prospects}}}
        stats = {}
        for user in users:
            user_stats = {}
            for biz in BUSINESSES:
                leads = Lead.query.filter_by(owner_id=user.id, business=biz).all()
                mrr = sum(l.mrr_contribution for l in leads)
                customers = [l for l in leads if l.status == "customer"]
                prospects = [l for l in leads if l.status == "prospect"]
                user_stats[biz] = {
                    "mrr": round(mrr, 2),
                    "customer_count": len(customers),
                    "prospect_count": len(prospects),
                    "total_leads": len(leads),
                }
            stats[user.id] = user_stats

        totals = {biz: 0.0 for biz in BUSINESSES}
        for user in users:
            for biz in BUSINESSES:
                totals[biz] += stats[user.id][biz]["mrr"]
        totals = {k: round(v, 2) for k, v in totals.items()}
        combined_mrr = round(sum(totals.values()), 2)

        # Upcoming follow-ups across both partners (shared visibility)
        upcoming = (
            Lead.query.filter(Lead.status == "prospect")
            .filter(Lead.follow_up_date.isnot(None))
            .order_by(Lead.follow_up_date.asc())
            .limit(10)
            .all()
        )

        return render_template(
            "dashboard.html",
            users=users,
            stats=stats,
            totals=totals,
            combined_mrr=combined_mrr,
            upcoming=upcoming,
        )

    @app.route("/leads/<business>")
    @login_required
    def list_leads(business: str):
        if business not in BUSINESSES:
            abort(404)
        owner_filter = request.args.get("owner", "all")
        status_filter = request.args.get("status", "all")

        query = Lead.query.filter_by(business=business)
        if owner_filter != "all":
            try:
                query = query.filter_by(owner_id=int(owner_filter))
            except ValueError:
                pass
        if status_filter != "all" and status_filter in STATUSES:
            query = query.filter_by(status=status_filter)

        leads = query.order_by(Lead.status.asc(), Lead.created_at.desc()).all()
        users = User.query.order_by(User.id).all()
        return render_template(
            "leads.html",
            business=business,
            leads=leads,
            users=users,
            owner_filter=owner_filter,
            status_filter=status_filter,
        )

    @app.route("/leads/new", methods=["GET", "POST"])
    @login_required
    def new_lead():
        """Unified 'new lead' page. The company is picked on the form itself.

        GET supports ?business=submattic|superbroker to pre-select the company
        (used by the per-business list pages' "New lead" buttons).
        """
        if request.method == "POST":
            business = request.form.get("business", "").strip().lower()
            if business not in BUSINESSES:
                flash("Please choose a company for this lead.", "error")
                return render_template(
                    "lead_form.html",
                    business=business or None,
                    lead=None,
                    form=request.form,
                )
            lead = Lead(owner_id=current_user.id, business=business)
            error = apply_lead_form(lead, request.form, business)
            if error:
                flash(error, "error")
                return render_template(
                    "lead_form.html", business=business, lead=lead, form=request.form
                )
            db.session.add(lead)
            db.session.commit()
            flash(f"Added {lead.full_name} to {BUSINESS_LABELS[business]}.", "success")
            return redirect(url_for("list_leads", business=business))

        preselect = request.args.get("business", "").strip().lower()
        if preselect not in BUSINESSES:
            preselect = None
        return render_template(
            "lead_form.html", business=preselect, lead=None, form={}
        )

    @app.route("/leads/<int:lead_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_lead(lead_id: int):
        lead = db.session.get(Lead, lead_id) or abort(404)
        if request.method == "POST":
            error = apply_lead_form(lead, request.form, lead.business)
            if error:
                flash(error, "error")
                return render_template(
                    "lead_form.html",
                    business=lead.business,
                    lead=lead,
                    form=request.form,
                )
            db.session.commit()
            flash(f"Updated {lead.full_name}.", "success")
            return redirect(url_for("list_leads", business=lead.business))
        return render_template(
            "lead_form.html", business=lead.business, lead=lead, form={}
        )

    @app.route("/leads/<int:lead_id>/delete", methods=["POST"])
    @login_required
    def delete_lead(lead_id: int):
        lead = db.session.get(Lead, lead_id) or abort(404)
        business = lead.business
        name = lead.full_name
        db.session.delete(lead)
        db.session.commit()
        flash(f"Deleted {name}.", "success")
        return redirect(url_for("list_leads", business=business))

    @app.route("/follow-ups")
    @login_required
    def follow_ups():
        leads = (
            Lead.query.filter_by(status="prospect")
            .order_by(Lead.follow_up_date.asc().nullslast(), Lead.created_at.desc())
            .all()
        )
        return render_template("follow_ups.html", leads=leads)

    @app.route("/event", methods=["GET", "POST"])
    def event_capture():
        """Public lead capture page for business events. No login required."""
        if request.method == "POST":
            first = request.form.get("first_name", "").strip()
            last = request.form.get("last_name", "").strip()
            org = request.form.get("organization", "").strip()
            email = request.form.get("email", "").strip()
            phone = request.form.get("phone", "").strip()
            notes = request.form.get("notes", "").strip()

            if not first or not last:
                error = "First and last name are required."
                return render_template("event_capture.html", error=error, booking_url=BOOKING_URL, form=request.form)

            brennon = User.query.filter_by(username="brennon").first()
            owner_id = brennon.id if brennon else User.query.order_by(User.id).first().id

            lead = Lead(
                owner_id=owner_id,
                business="submattic",
                first_name=first,
                last_name=last,
                organization=org,
                email=email,
                phone=phone,
                notes=notes,
                status="prospect",
            )
            db.session.add(lead)
            db.session.commit()

            return redirect(url_for("event_capture", success="1", name=first))

        submitted = request.args.get("success") == "1"
        name = request.args.get("name", "")
        return render_template("event_capture.html", submitted=submitted, name=name, booking_url=BOOKING_URL, form={})

    @app.route("/account", methods=["GET", "POST"])
    @login_required
    def account():
        if request.method == "POST":
            current_pw = request.form.get("current_password", "")
            new_pw = request.form.get("new_password", "")
            confirm = request.form.get("confirm_password", "")
            if not current_user.check_password(current_pw):
                flash("Current password is incorrect.", "error")
            elif len(new_pw) < 6:
                flash("New password must be at least 6 characters.", "error")
            elif new_pw != confirm:
                flash("New passwords do not match.", "error")
            else:
                current_user.set_password(new_pw)
                db.session.commit()
                flash("Password updated.", "success")
                return redirect(url_for("account"))
        return render_template("account.html")


def apply_lead_form(lead: Lead, form, business: str) -> str | None:
    """Populate lead from form data. Returns an error message or None."""
    first = form.get("first_name", "").strip()
    last = form.get("last_name", "").strip()
    org = form.get("organization", "").strip()
    monthly_raw = form.get("monthly_amount", "").strip()
    status = form.get("status", "prospect")
    notes = form.get("notes", "").strip()
    follow_up_raw = form.get("follow_up_date", "").strip()
    commission_raw = form.get("commission_pct", "").strip()
    owner_raw = form.get("owner_id", "").strip()

    if not first or not last:
        return "First and last name are required."
    if status not in STATUSES:
        return "Invalid status."
    try:
        monthly = float(monthly_raw) if monthly_raw else 0.0
    except ValueError:
        return "Monthly amount must be a number."
    if monthly < 0:
        return "Monthly amount cannot be negative."

    commission = None
    if business == "superbroker":
        if commission_raw:
            try:
                commission = float(commission_raw)
            except ValueError:
                return "Commission % must be a number."
            if commission < 0 or commission > 100:
                return "Commission % must be between 0 and 100."

    follow_up = None
    if follow_up_raw:
        try:
            follow_up = datetime.strptime(follow_up_raw, "%Y-%m-%d").date()
        except ValueError:
            return "Follow-up date must be in YYYY-MM-DD format."

    if owner_raw:
        try:
            owner_id = int(owner_raw)
        except ValueError:
            return "Invalid owner."
        if not db.session.get(User, owner_id):
            return "Invalid owner."
        lead.owner_id = owner_id

    lead.first_name = first
    lead.last_name = last
    lead.organization = org
    lead.monthly_amount = monthly
    lead.commission_pct = commission
    lead.status = status
    lead.notes = notes
    lead.follow_up_date = follow_up
    return None


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
