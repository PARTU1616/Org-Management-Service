from flask import Flask
from src.routes import OrganizationAPI, AdminLoginAPI

def create_app():
    app = Flask(__name__)

    # Register Class-Based Views
    org_view = OrganizationAPI.as_view('org_api')
    login_view = AdminLoginAPI.as_view('login_api')

    # Routing Configuration
    app.add_url_rule('/org/create', view_func=org_view, methods=['POST'])
    app.add_url_rule('/org/get', view_func=org_view, methods=['GET'])
    app.add_url_rule('/org/update', view_func=org_view, methods=['PUT'])
    app.add_url_rule('/org/delete', view_func=org_view, methods=['DELETE'])

    app.add_url_rule('/admin/login', view_func=login_view, methods=['POST'])
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("Starting Organization Management Service...")
    app.run(debug=True, port=5000)