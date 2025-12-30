import pytest
import requests
import os
import json
from typing import Dict, Optional
from dotenv import load_dotenv
from pathlib import Path

# Charger les variables d'environnement
load_dotenv()

def generate_auth_token():
    """Génère un token d'authentification OAuth2 depuis Microsoft"""
    tenant_id = os.getenv('TENANT_ID')
    client_id = os.getenv('CLIENT_ID') 
    client_secret = os.getenv('CLIENT_SECRET')
    scope = os.getenv('SCOPE')
    
    if not all([tenant_id, client_id, client_secret, scope]):
        raise ValueError("Missing OAuth2 configuration in environment variables")
    
    url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
    
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    data = {
        'client_id': client_id,
        'client_secret': client_secret,
        'scope': scope,
        'grant_type': 'client_credentials'
    }
    
    response = requests.post(url, headers=headers, data=data)
    
    if response.status_code != 200:
        raise Exception(f"Failed to generate token: {response.status_code} - {response.text}")
    
    token_data = response.json()
    return token_data.get('access_token')

class APIClient:
    """Client API pour les tests d'intégration"""
    
    def __init__(self, base_url: str, subscription_key: str):
        self.base_url = base_url.rstrip('/')
        self.subscription_key = subscription_key
        self.session = requests.Session()
        
    def _get_headers(self, auth_token: Optional[str] = None, additional_headers: Optional[Dict] = None) -> Dict:
        """Construire les headers pour les requêtes"""
        headers = {
            'Ocp-Apim-Subscription-Key': self.subscription_key,
            'Content-Type': 'application/json'
        }
        
        if auth_token:
            headers['Authorization'] = f'Bearer {auth_token}'
            
        if additional_headers:
            headers.update(additional_headers)
            
        return headers
    
    def get_chat_id(self, app_id: str, auth_token: Optional[str] = None) -> requests.Response:
        """Endpoint pour récupérer l'ID du chat"""
        url = f"{self.base_url}/get_chat_id"
        headers = self._get_headers(auth_token)
        
        # Ajouter l'app_id comme paramètre de requête
        params = {'app_id': app_id} if app_id else {}
        
        response = self.session.get(url, headers=headers, params=params)
        return response
    
    def extract_from_knowledge_base(self, auth_token: str, unique_name: str, 
                                  chat_id: str, user_question: str, kb_id: str, 
                                  stream: str = "true") -> requests.Response:
        """Endpoint pour extraire des informations de la base de connaissances"""
        url = f"{self.base_url}/extract_from_knowledge_base"
        
        headers = {
            'Authorization': f'Bearer {auth_token}',
            'Unique-Name': unique_name
        }
        
        # Données du formulaire
        data = {
            'stream': stream,
            'chat_id': chat_id,
            'user_question': user_question,
            'kb_id': kb_id
        }
        
        response = self.session.post(url, headers=headers, data=data)
        return response

@pytest.fixture(scope="session")
def apps_data():
    """Charge les données des applications depuis apps.json"""
    apps_file = Path(__file__).parent / "apps.json"
    
    if not apps_file.exists():
        pytest.fail(f"Le fichier apps.json est introuvable : {apps_file}")
    
    with open(apps_file, 'r', encoding='utf-8') as f:
        return json.load(f)

@pytest.fixture(scope="session")
def api_config():
    """Configuration de l'API"""
    return {
        'base_url': os.getenv('API_BASE_URL'),
        'subscription_key': os.getenv('OCP_APIM_SUBSCRIPTION_KEY'),
    }

@pytest.fixture(scope="session")
def api_client(api_config):
    """Client API configuré"""
    return APIClient(
        base_url=api_config['base_url'],
        subscription_key=api_config['subscription_key']
    )

@pytest.fixture
def auth_token():
    """Token d'authentification généré dynamiquement"""
    # Essayer d'abord de récupérer un token statique depuis .env
    static_token = os.getenv('AUTH_TOKEN')
    if static_token:
        return static_token
    
    # Sinon, générer un token OAuth2 dynamiquement
    try:
        return generate_auth_token()
    except Exception as e:
        pytest.fail(f"Failed to generate auth token: {e}")

@pytest.fixture
def frontend_app(apps_data):
    """Retourne l'app frontend (rôle user)"""
    frontend_apps = [app for app in apps_data if app.get('role_priority') == 'user']
    if not frontend_apps:
        pytest.skip("App frontend non trouvée dans apps.json")
    return frontend_apps[0]

@pytest.fixture
def all_app_ids(apps_data):
    """Retourne tous les app_id disponibles"""
    return [app['app_id'] for app in apps_data if 'app_id' in app]

@pytest.fixture
def apps_with_kb_role(apps_data):
    """Retourne les apps qui ont un rôle contenant 'kb'"""
    kb_apps = []
    for app in apps_data:
        if 'roles' in app and app['roles']:
            # Vérifier si un des rôles contient 'kb' (case insensitive)
            if any('kb' in role.lower() for role in app['roles']):
                kb_apps.append(app)
    return kb_apps

@pytest.fixture
def apps_without_kb_role(apps_data):
    """Retourne les apps qui n'ont pas de rôle contenant 'kb'"""
    non_kb_apps = []
    for app in apps_data:
        has_kb_role = False
        if 'roles' in app and app['roles']:
            # Vérifier si un des rôles contient 'kb' (case insensitive)
            has_kb_role = any('kb' in role.lower() for role in app['roles'])
        
        if not has_kb_role:
            non_kb_apps.append(app)
    return non_kb_apps

@pytest.fixture
def kb_app_ids(apps_with_kb_role):
    """Retourne les app_id des apps avec rôle KB"""
    return [app['app_id'] for app in apps_with_kb_role if 'app_id' in app]

@pytest.fixture
def non_kb_app_ids(apps_without_kb_role):
    """Retourne les app_id des apps sans rôle KB"""
    return [app['app_id'] for app in apps_without_kb_role if 'app_id' in app]


def pytest_generate_tests(metafunc):
    """Génère automatiquement les paramètres des tests en fonction des fixtures disponibles"""
    
    if "app_id" in metafunc.fixturenames:
        # Charger les données des apps pour déterminer les paramètres
        import json
        from pathlib import Path
        
        apps_file = Path(__file__).parent / "apps.json"
        with open(apps_file, 'r', encoding='utf-8') as f:
            apps_data = json.load(f)
        
        # Déterminer quels app_ids utiliser selon le nom du test
        if "kb_role_apps" in metafunc.function.__name__:
            # Test pour apps avec rôle KB
            kb_apps = []
            for app in apps_data:
                if 'roles' in app and app['roles']:
                    if any('kb' in role.lower() for role in app['roles']):
                        kb_apps.append(app)
            app_ids = [app['app_id'] for app in kb_apps if 'app_id' in app]
            
        elif "non_kb_role_apps" in metafunc.function.__name__:
            # Test pour apps sans rôle KB  
            non_kb_apps = []
            for app in apps_data:
                has_kb_role = False
                if 'roles' in app and app['roles']:
                    has_kb_role = any('kb' in role.lower() for role in app['roles'])
                if not has_kb_role:
                    non_kb_apps.append(app)
            app_ids = [app['app_id'] for app in non_kb_apps if 'app_id' in app]
            
        else:
            # Par défaut, utiliser tous les app_ids
            app_ids = [app['app_id'] for app in apps_data if 'app_id' in app]
        
        if app_ids:
            metafunc.parametrize("app_id", app_ids)
        else:
            # Si aucun app_id, skip le test
            metafunc.parametrize("app_id", [], ids=[])