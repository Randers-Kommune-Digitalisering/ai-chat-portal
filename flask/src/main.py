from flask import Flask, redirect, url_for, session, request
from flask_cors import CORS
from authlib.integrations.flask_client import OAuth
from healthcheck import HealthCheck
from prometheus_client import generate_latest
from utils.logging import set_logging_configuration, is_ready_gauge, last_updated_gauge
from utils.config import DEBUG, PORT, POD_NAME, COOKIE_SECRET, KEYCLOAK_URL, KEYCLOAK_CLIENT_ID, KEYCLOAK_CLIENT_SECRET, KEYCLOAK_REALM, DISABLE_KEYCLOAK
from api_endpoints import api_endpoints

set_logging_configuration()


def create_app():
    app = Flask(__name__, static_folder='dist')
    CORS(app)

    if DISABLE_KEYCLOAK:
        @app.route('/api/userinfo')
        def user_info():
            user_info = {'name': 'Test Testsen', 'email': 'test@test.dk', 'roles': ['demo-role']}
            return user_info, 200
    else:
        missing = [
            name
            for name, value in (
                ("COOKIE_SECRET", COOKIE_SECRET),
                ("KEYCLOAK_URL", KEYCLOAK_URL),
                ("KEYCLOAK_REALM", KEYCLOAK_REALM),
                ("KEYCLOAK_CLIENT_ID", KEYCLOAK_CLIENT_ID),
                ("KEYCLOAK_CLIENT_SECRET", KEYCLOAK_CLIENT_SECRET),
            )
            if not value
        ]
        if missing:
            raise RuntimeError(
                "Missing required environment variables for Keycloak auth: "
                + ", ".join(missing)
                + ". Set DISABLE_KEYCLOAK=true to run without Keycloak."
            )

        app.secret_key = COOKIE_SECRET
        oauth = OAuth(app)
        oauth.register(name='keycloak', client_id=KEYCLOAK_CLIENT_ID, client_secret=KEYCLOAK_CLIENT_SECRET, server_metadata_url=f'{KEYCLOAK_URL.rstrip("/")}/realms/{KEYCLOAK_REALM}/.well-known/openid-configuration', client_kwargs={'scope': 'openid profile email'})

        @app.before_request
        def check_authenticated():
            if 'user' not in session and request.path not in ['/api/login', '/api/auth', '/healthz', '/metrics']:
                return redirect(url_for("login"))

        @app.route("/api/login")
        def login():
            redirect_uri = url_for("auth", _external=True)
            return oauth.keycloak.authorize_redirect(redirect_uri)

        @app.route("/api/auth")
        def auth():
            token = oauth.keycloak.authorize_access_token()
            session["user"] = token['userinfo']
            return redirect("/")

        @app.route('/api/userinfo')
        def user_info():
            if 'user' in session:
                user_info = session['user']
                user_info['roles'] = user_info.get('resource_access', {}).get(KEYCLOAK_CLIENT_ID, {}).get('roles', [])
                return user_info, 200
            else:
                return redirect(url_for('login'))

    health = HealthCheck()
    app.add_url_rule('/healthz', 'healthcheck', view_func=lambda: health.run())
    app.add_url_rule('/metrics', 'metrics', view_func=generate_latest)

    app.register_blueprint(api_endpoints)

    @app.before_request
    def set_ready():
        is_ready_gauge.labels(job_name=POD_NAME, error_type=None).set(1)
        last_updated_gauge.set_to_current_time()

    return app


app = create_app()


@app.route('/assets/<path:path>')
def static_file(path):
    return app.send_static_file('assets/' + path)


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def index(path):
    return app.send_static_file('index.html')


if __name__ == '__main__':  # pragma: no cover
    app.run(debug=DEBUG, host='0.0.0.0', port=PORT)
