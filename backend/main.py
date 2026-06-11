from flask import Flask

from src.routes.auth_route import auth_bp
from src.routes.user_route import user_bp

app = Flask(__name__)

# Routes
app.register_blueprint(auth_bp)
app.register_blueprint(user_bp)

app.run(debug=True)
