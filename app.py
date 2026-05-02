"""Flask HTTP API and static UI for the search agent."""

from __future__ import annotations

import logging

from flask import Flask, jsonify, render_template, request

from backend.agent import search_and_answer
from backend.config import configure_logging, get_settings

logger = logging.getLogger(__name__)


def create_app() -> Flask:
    configure_logging()
    app = Flask(__name__, template_folder="templates", static_folder="static")

    @app.route("/")
    def index() -> str:
        return render_template("index.html")

    @app.post("/api/search")
    def search() -> tuple:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": 'Send JSON: {"query": "your question"}'}), 400

        query = (data.get("query") or "").strip()
        if not query:
            return jsonify({"error": "Field \"query\" is required and cannot be empty"}), 400

        try:
            result = search_and_answer(query)
            return jsonify(result)
        except ValueError as e:
            logger.warning("Configuration or client error: %s", e)
            return jsonify({"error": str(e)}), 503
        except Exception as e:
            logger.exception("Search pipeline failed")
            return jsonify({"error": "An unexpected error occurred. Try again later."}), 500

    return app


app = create_app()


if __name__ == "__main__":
    settings = get_settings()
    app.run(debug=settings.flask_debug, port=settings.port)
