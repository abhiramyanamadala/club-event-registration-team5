"""Club Event Registration (P5) - working slice, Team 5."""
import os
import secrets

from flask import Flask, abort, request, session


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("CLUBEVENTS_SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.path.join(app.instance_path, "clubevents.sqlite"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        RUN_JOBS_ON_REQUEST=True,
        CSRF_ENABLED=True,
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    from . import db, views, seed
    db.init_app(app)
    seed.init_app(app)
    app.register_blueprint(views.bp)

    @app.before_request
    def csrf_protect():
        if request.method == "POST" and app.config["CSRF_ENABLED"] and not request.path.startswith("/api/"):
            token = session.get("csrf_token")
            if not token or token != request.form.get("csrf_token"):
                abort(400, "Invalid form token. Please reload the page and try again.")

    @app.context_processor
    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return {"csrf_token": session["csrf_token"]}

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "same-origin")
        resp.headers.setdefault("Content-Security-Policy",
                                "default-src 'self'; style-src 'self'; frame-ancestors 'none'")
        return resp

    return app
