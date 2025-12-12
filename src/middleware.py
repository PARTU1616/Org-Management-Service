from functools import wraps
from flask import request, jsonify
import jwt
from config import Config

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check Authorization header
        if 'Authorization' in request.headers:
            try:
                # Format: "Bearer <token>"
                token = request.headers['Authorization'].split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Token is malformed'}), 401
            
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            # Decode Token
            data = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
            current_user_org = data['org_name']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except Exception:
            return jsonify({'message': 'Token is invalid!'}), 401
            
        # Inject org_name into the route function
        return f(current_user_org, *args, **kwargs)
    
    return decorated