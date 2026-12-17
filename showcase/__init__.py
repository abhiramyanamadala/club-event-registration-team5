"""VIT EventHub: polished showcase build of the Team 5 club event registration project.

Unofficial student project. All data is mock data. Built with Claude.
"""
import os
from pathlib import Path

import click
from flask import Flask, send_from_directory

DIST = Path(__file__).parent / "web" / "dist"


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True, static_folder=None)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("EVENTHUB_SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.path.join(app.instance_path, "eventhub.sqlite"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        TODAY=None,  # tests can pin "today"
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    from . import api, db, seed
    app.teardown_appcontext(db.close_db)
    app.register_blueprint(api.bp)

    @app.cli.command("seed")
    def seed_command():
        """Reset the database and load the mock data."""
        seed.run(app)
        click.echo("EventHub database seeded.")

    @app.before_request
    def ensure_db():
        if not os.path.exists(app.config["DATABASE"]):
            seed.run(app)

    @app.after_request
    def headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "same-origin")
        return resp

    # Serve the built React app; any non-API path falls back to index.html.
    @app.get("/", defaults={"path": ""})
    @app.get("/<path:path>")
    def spa(path):
        if path and (DIST / path).is_file():
            return send_from_directory(DIST, path)
        if (DIST / "index.html").is_file():
            return send_from_directory(DIST, "index.html")
        return ("Frontend not built. Run: cd showcase/web && npm install && npm run build", 503)

    return app
