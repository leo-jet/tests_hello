"""
Test pour le scénario request_kb - knowledge base endpoint
Date: 2025-12-30
Test de l'endpoint extract_from_knowledge_base
"""

import pytest

from tests.conftest import APIClient


@pytest.mark.integration
class TestRequestKbEndpoint:
    """Test pour le scénario request_kb avec les apps ayant ou pas le rôle KB"""
    
    def test_request_kb_with_kb_role_apps_expected_success(
        self, api_client: APIClient, auth_token: str, kb_app_ids: list
    ):
        """
        Date: 2025-12-30
        Test avec les apps qui ont un rôle contenant 'kb'
        Expected result: 200 (ou autre code de succès selon l'API)
        """
        if not kb_app_ids:
            pytest.skip("Aucune app avec rôle KB trouvée dans apps.json")
        
        for app_id in kb_app_ids:
            print(f"\n2025-12-30 - Testing KB App ID: {app_id}")
            
            # D'abord obtenir le chat_id avec get_chat_id
            chat_response = api_client.get_chat_id(
                app_id=app_id,
                auth_token=auth_token
            )
            
            assert chat_response.status_code == 200, f"Failed to get chat_id for {app_id}: {chat_response.status_code}"
            chat_id = chat_response.text.strip()
            
            # Paramètres de test pour KB
            unique_name = "emmanuel.tematio-ext@rexel.com"
            user_question = "Hello"
            kb_id = "fr - Kezako"
            
            response = api_client.extract_from_knowledge_base(
                auth_token=auth_token,
                unique_name=unique_name,
                chat_id=chat_id,
                user_question=user_question,
                kb_id=kb_id
            )
            
            print(f"Chat ID: {chat_id}")
            print(f"Status Code: {response.status_code}")
            print(f"Response Text: {response.text[:200]}...")
            
            # Vérifier que la requête réussit pour les apps avec rôle KB
            assert response.status_code in [200, 201, 202], f"App {app_id}: Expected success status, got {response.status_code}"
            
            print(f"✅ KB request successful for app {app_id}")

    
    def test_request_kb_with_non_kb_role_apps_expected_forbidden(
        self, api_client: APIClient, auth_token: str, non_kb_app_ids: list
    ):
        """
        Date: 2025-12-30
        Test avec les apps qui n'ont pas de rôle contenant 'kb'
        Expected result: 403 ou 401 (accès refusé)
        """
        if not non_kb_app_ids:
            pytest.skip("Aucune app sans rôle KB trouvée dans apps.json")
        
        for app_id in non_kb_app_ids:
            print(f"\n2025-12-30 - Testing Non-KB App ID: {app_id}")
            
            # D'abord obtenir le chat_id avec get_chat_id
            chat_response = api_client.get_chat_id(
                app_id=app_id,
                auth_token=auth_token
            )
            
            assert chat_response.status_code == 200, f"Failed to get chat_id for {app_id}: {chat_response.status_code}"
            chat_id = chat_response.text.strip()
            
            # Paramètres de test pour KB
            unique_name = "emmanuel.tematio-ext@rexel.com"
            user_question = "Hello"
            kb_id = "fr - Kezako"
            
            response = api_client.extract_from_knowledge_base(
                auth_token=auth_token,
                unique_name=unique_name,
                chat_id=chat_id,
                user_question=user_question,
                kb_id=kb_id
            )
            
            print(f"Chat ID: {chat_id}")
            print(f"Status Code: {response.status_code}")
            print(f"Response Text: {response.text}")
            
            # Vérifier que l'accès est refusé pour les apps sans rôle KB
            assert response.status_code in [401, 403], f"App {app_id}: Expected 401/403 for non-KB app, got {response.status_code}"
            
            print(f"✅ Access correctly denied for non-KB app {app_id}")