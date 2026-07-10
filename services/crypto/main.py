import os

from flask import Flask

from src.routes.auth_route import auth_bp
from src.routes.user_route import user_bp
from src.routes.document_route import document_bp
from src.routes.certificate_route import cert_bp

app = Flask(__name__)

# Routes
app.register_blueprint(auth_bp)
app.register_blueprint(user_bp)
app.register_blueprint(document_bp)
app.register_blueprint(cert_bp)

if __name__ == '__main__':
  app.run(debug=os.getenv('FLASK_DEBUG') == '1')
