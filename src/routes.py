from flask import request, jsonify
from flask.views import MethodView
from src.services import OrgService
from src.database import Database
from src.middleware import token_required

class OrganizationAPI(MethodView):
    
    def get(self):
        # Endpoint: GET /org/get
        org_name = request.args.get('organization_name')
        if not org_name:
            return jsonify({"error": "Organization name required"}), 400
        
        org = Database.get_collection("organizations").find_one(
            {"organization_name": org_name}, 
            {"_id": 0, "password": 0} 
        )
        
        if not org:
            return jsonify({"error": "Organization not found"}), 404
            
        return jsonify(org), 200

    def post(self):
        # Endpoint: POST /org/create
        data = request.get_json()
        response, status = OrgService.create_organization(data)
        return jsonify(response), status

    @token_required
    def put(self, current_org_name):
        # Endpoint: PUT /org/update
        data = request.get_json()
        response, status = OrgService.update_organization(current_org_name, data)
        return jsonify(response), status

    @token_required
    def delete(self, current_org_name):
        # Endpoint: DELETE /org/delete
        coll_name = f"org_{current_org_name}"
        
        # Drop Tenant Collection
        Database.get_collection(coll_name).drop()
        
        # Remove from Master
        Database.get_collection("organizations").delete_one({"organization_name": current_org_name})
        
        return jsonify({"message": f"Organization {current_org_name} deleted successfully"}), 200

class AdminLoginAPI(MethodView):
    def post(self):
        # Endpoint: POST /admin/login
        data = request.get_json()
        response, status = OrgService.login_admin(data)
        return jsonify(response), status