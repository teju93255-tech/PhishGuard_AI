import os, re
from urllib.parse import urlparse
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from database.db import db, User, Scan
from ml_model.predict import predict_url
from ml_model.feature_extraction import normalize_url

app=Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager=LoginManager()
login_manager.login_view="login"
login_manager.login_message="Please log in to access that page."
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User,int(user_id))

def admin_required():
    return current_user.is_authenticated and current_user.role=="admin"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form.get("name","").strip()
        email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        if not name or not email or len(password)<8:
            flash("Enter your name, a valid email and a password of at least 8 characters.","error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.","error")
        else:
            user=User(name=name,email=email,password_hash=generate_password_hash(password))
            db.session.add(user); db.session.commit()
            login_user(user)
            flash("Account created successfully.","success")
            return redirect(url_for("scanner"))
    return render_template("register.html")

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        user=User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash,password):
            login_user(user)
            return redirect(url_for("admin") if user.role=="admin" else url_for("scanner"))
        flash("Invalid email or password.","error")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.","success")
    return redirect(url_for("index"))

@app.route("/scanner")
@login_required
def scanner():
    return render_template("scanner.html")

@app.route("/scan",methods=["POST"])
@login_required
def scan():
    raw=request.form.get("url","")
    try:
        url=normalize_url(raw)
        result=predict_url(url)
        record=Scan(user_id=current_user.id,url=url,prediction=result["prediction"],risk_score=result["risk_score"])
        db.session.add(record); db.session.commit()
        return render_template("result.html",url=url,result=result)
    except (ValueError,FileNotFoundError) as exc:
        flash(str(exc),"error")
        return redirect(url_for("scanner"))

@app.route("/api/scan",methods=["POST"])
@login_required
def api_scan():
    data=request.get_json(silent=True) or {}
    try:
        url=normalize_url(data.get("url",""))
        result=predict_url(url)
        db.session.add(Scan(user_id=current_user.id,url=url,prediction=result["prediction"],risk_score=result["risk_score"]))
        db.session.commit()
        return jsonify({"url":url,**result})
    except (ValueError,FileNotFoundError) as exc:
        return jsonify({"error":str(exc)}),400

@app.route("/history")
@login_required
def history():
    scans=Scan.query.filter_by(user_id=current_user.id).order_by(Scan.created_at.desc()).limit(100).all()
    return render_template("history.html",scans=scans)

@app.route("/admin")
@login_required
def admin():
    if not admin_required():
        flash("Administrator access required.","error")
        return redirect(url_for("scanner"))
    total=Scan.query.count()
    phishing=Scan.query.filter(Scan.prediction=="Potential phishing").count()
    legitimate=total-phishing
    users=User.query.count()
    recent=Scan.query.order_by(Scan.created_at.desc()).limit(12).all()
    return render_template("admin.html",total=total,phishing=phishing,legitimate=legitimate,users=users,recent=recent)

@app.route("/health")
def health():
    return jsonify({"status":"ok","application":"PhishGuard AI"})

with app.app_context():
    db.create_all()
    # Create a demo admin only if no admin exists. Change the password after first login.
    if not User.query.filter_by(role="admin").first():
        admin_user=User(name="Administrator",email="admin@phishguard.local",
                        password_hash=generate_password_hash("Admin@12345"),role="admin")
        db.session.add(admin_user)
        db.session.commit()

if __name__=="__main__":
    app.run(debug=True)
