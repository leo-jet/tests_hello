"""
Test pour le scénario get_chat_id - requesting public endpoint
Date: 2025-12-30
Basé sur le test API DEV03 - APIM HQ
"""
import pytest
from tests.conftest import APIClient


@pytest.mark.integration
class TestGetChatIdPublicEndpoint:
    """Test pour le scénario get_chat_id en tant qu'endpoint public"""
    
    def test_get_chat_id_with_generated_app_id_expected_401(
        self, api_client: APIClient, auth_token: str
    ):
        """
        Date: 2025-12-30
        Test avec app_id généré (non existant)
        Expected result: 401
        """
        # Générer un app_id qui n'existe pas
        generated_app_id = f"generated-app-id-{int('2025123012345', 16)}"
        
        response = api_client.get_chat_id(
            app_id=generated_app_id,
            auth_token=auth_token
        )
        
        print(f"\n2025-12-30 - Generated App ID Test:")
        print(f"App ID: {generated_app_id}")
        print(f"Status Code: {response.status_code}")
        print(f"Response Text: {response.text}")
        
        # Vérifier le status code attendu
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
    
    @pytest.mark.parametrize("app_id", pytest.lazy_fixture("all_app_ids"))
    def test_get_chat_id_with_all_apps_from_json_expected_200(
        self, api_client: APIClient, auth_token: str, app_id: str
    ):
        """
        Date: 2025-12-30
        Test avec toutes les app_id du fichier apps.json
        Expected result: 200 et response.text commence par YYYY-MM-DD-(.*)
        """
        response = api_client.get_chat_id(
            app_id=app_id,
            auth_token=auth_token
        )
        
        print(f"App ID: {app_id}")
        print(f"Status Code: {response.status_code}")
        print(f"Response Text: {response.text}")
        
        # Vérifier le status code attendu
        assert response.status_code == 200, f"App {app_id}: Expected 200, got {response.status_code}"
        
        # Vérifier que response.text commence par YYYY-MM-DD-
        response_text = response.text.strip()
        assert len(response_text) > 0, f"App {app_id}: Response text should not be empty"
        
        # Vérifier le format YYYY-MM-DD-(.*)
        import re
        pattern = r'^\d{4}-\d{2}-\d{2}-.*'
        assert re.match(pattern, response_text), f"App {app_id}: Response text should start with YYYY-MM-DD-. Got: {response_text[:20]}..."
        
        print(f"✅ Format validation passed for {app_id}")