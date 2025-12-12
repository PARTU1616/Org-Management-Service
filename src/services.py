import bcrypt
import jwt
import datetime
from src.database import Database
from config import Config

class OrgService:
    collection = Database.get_collection("organizations")

    @staticmethod
    def create_organization(data):
        org_name = data.get('organization_name')
        email = data.get('email')
        password = data.get('password')

        if not org_name or not email or not password:
            return {"error": "Missing required fields"}, 400

        # 1. Validation: Check if exists
        if OrgService.collection.find_one({"organization_name": org_name}):
            return {"error": "Organization already exists"}, 400

        # 2. Hash Password
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        # 3. Define Collection Name
        org_collection_name = f"org_{org_name}"

        # 4. Store Metadata in Master DB
        org_doc = {
            "organization_name": org_name,
            "org_collection_name": org_collection_name,
            "admin_email": email,
            "password": hashed_pw, # Stored as bytes
            "created_at": datetime.datetime.utcnow()
        }
        OrgService.collection.insert_one(org_doc)

        # 5. Initialize Dynamic Collection
        tenant_collection = Database.get_collection(org_collection_name)
        tenant_collection.insert_one({
            "type": "system_info",
            "msg": f"Collection for {org_name} initialized",
            "created_at": datetime.datetime.utcnow()
        })

        return {
            "message": "Organization created successfully", 
            "organization": org_name,
            "collection": org_collection_name
        }, 201

    @staticmethod
    def update_organization(old_org_name, data):
        new_name = data.get('organization_name')
        
        if not new_name or new_name == old_org_name:
             return {"message": "No valid name change detected"}, 400

        if OrgService.collection.find_one({"organization_name": new_name}):
            return {"error": "New organization name already exists"}, 400

        # Define names
        old_coll_name = f"org_{old_org_name}"
        new_coll_name = f"org_{new_name}"

        # 1. Sync Data: Copy documents
        old_coll = Database.get_collection(old_coll_name)
        new_coll = Database.get_collection(new_coll_name)
        
        docs = list(old_coll.find())
        if docs:
            new_coll.insert_many(docs)

        # 2. Update Master Metadata
        OrgService.collection.update_one(
            {"organization_name": old_org_name},
            {"$set": {"organization_name": new_name, "org_collection_name": new_coll_name}}
        )

        # 3. Drop old collection
        old_coll.drop()

        return {"message": f"Organization renamed from {old_org_name} to {new_name}"}, 200

    @staticmethod
    def login_admin(data):
        email = data.get('email')
        password = data.get('password')

        user = OrgService.collection.find_one({"admin_email": email})

        if user and bcrypt.checkpw(password.encode('utf-8'), user['password']):
            # Generate JWT
            token = jwt.encode({
                'org_name': user['organization_name'],
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
            }, Config.SECRET_KEY, algorithm="HS256")
            
            return {"token": token, "org": user['organization_name']}, 200
        
        return {"error": "Invalid credentials"}, 401