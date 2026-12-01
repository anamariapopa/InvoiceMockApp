from __future__ import annotations

import json
import os
from pathlib import Path

from flask import Flask, current_app, request

from .db import ensure_database
from .mutations.engine import MutationEngine
from .ui_registry import get_registry, get_registry_dump

APP_ROOT = Path(__file__).resolve().parent.parent


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get('INVOICEFLOW_SECRET_KEY', 'dev-secret-key'),
        DATABASE=str(APP_ROOT / 'data' / 'invoiceflow.db'),
        TODAY='2026-11-08',
    )

    @app.before_request
    def prepare_runtime_state():
        current_app.config['MUTATION_STAGE'] = MutationEngine.resolve_active_stage(request)
        current_app.config['MUTATION_CONFIG'] = MutationEngine.get_stage_config(current_app.config['MUTATION_STAGE'])

    @app.after_request
    def apply_mutations(response):
        if 'mutation_stage' in request.args:
            response.set_cookie(
                'mutation_stage',
                str(current_app.config['MUTATION_STAGE']),
                httponly=True,
                samesite='Lax',
            )
        if response.mimetype != 'text/html':
            return response
        if request.path.startswith('/static'):
            return response
        engine = MutationEngine()
        response.set_data(engine.apply_structure_mutations(response.get_data(as_text=True), request))
        return response

    app.jinja_env.globals['ui'] = lambda key, **kwargs: get_registry()[key]
    app.jinja_env.globals['ui_dump'] = lambda: json.dumps(get_registry_dump(), indent=2)
    app.jinja_env.globals['app_config'] = lambda: {
        'mutation_stage': current_app.config.get('MUTATION_STAGE', 0),
        'behaviors': MutationEngine().expose_client_behavior(),
    }

    ensure_database()
    from . import routes
    app.register_blueprint(routes.bp)
    return app
