"""
Test pour le scénario get_recent_chats - endpoint public
Date: 2025-12-30
Test de l'endpoint get_recent_chats
"""

import pytest

from tests.conftest import APIClient


@pytest.mark.integration
class TestGetRecentChatsEndpoint:
    """Test pour le scénario get_recent_chats avec les apps ayant ou pas fetch_history"""
    
    def test_get_recent_chats_with_fetch_history_apps_expected_success(
        self, api_client: APIClient, auth_token: str, fetch_history_app_ids: list
    ):
        """
        Date: 2025-12-30
        Test avec les apps qui ont fetch_history = 1 (saved in app collection)
        Expected result: 200
        """
        if not fetch_history_app_ids:
            pytest.skip("Aucune app avec fetch_history=1 trouvée dans apps.json")
        
        for app_id in fetch_history_app_ids:
            print(f"\n2025-12-30 - Testing Fetch History App ID: {app_id}")
            
            response = api_client.get_recent_chats(
                app_id=app_id,
                auth_token=auth_token
            )
            
            print(f"App ID: {app_id}")
            print(f"Status Code: {response.status_code}")
            print(f"Response Text: {response.text[:200]}...")
            
            # Vérifier que la requête réussit pour les apps avec fetch_history = 1
            assert response.status_code == 200, f"App {app_id}: Expected 200, got {response.status_code}"
            
            # Vérifier que la réponse est du JSON valide
            try:
                response_json = response.json()
                print(f"Response JSON keys: {list(response_json.keys()) if isinstance(response_json, dict) else 'Array response'}")
            except ValueError:
                print(f"Response is not JSON: {response.text[:100]}...")
            
            print(f"✅ Get recent chats successful for app {app_id}")
    
    def test_get_recent_chats_without_fetch_history_apps_expected_forbidden(
        self, api_client: APIClient, auth_token: str, non_fetch_history_app_ids: list
    ):
        """
        Date: 2025-12-30
        Test avec les apps qui ont fetch_history = 0 ou pas de fetch_history
        Expected result: 401 ou 403 (accès refusé car app not saved in collection)
        """
        if not non_fetch_history_app_ids:
            pytest.skip("Aucune app avec fetch_history=0 trouvée dans apps.json")
        
        for app_id in non_fetch_history_app_ids:
            print(f"\n2025-12-30 - Testing Non-Fetch History App ID: {app_id}")
            
            response = api_client.get_recent_chats(
                app_id=app_id,
                auth_token=auth_token
            )
            
            print(f"App ID: {app_id}")
            print(f"Status Code: {response.status_code}")
            print(f"Response Text: {response.text}")
            
            # Vérifier que l'accès est refusé pour les apps sans fetch_history
            assert response.status_code in [401, 403], f"App {app_id}: Expected 401/403 for non-fetch-history app, got {response.status_code}"
            
            print(f"✅ Access correctly denied for non-fetch-history app {app_id}")