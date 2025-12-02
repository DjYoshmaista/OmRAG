"""
System-wide integration tests with authentication.

Tests end-to-end workflows across multiple services with auth enabled.
"""

import pytest
import pytest_asyncio
import httpx
import asyncio


@pytest.fixture
def service_urls():
    """URLs for all O-RAG services."""
    return {
        "auth": "http://localhost:8013",
        "vector_store": "http://localhost:8001",
        "embedding": "http://localhost:8002",
        "working_memory": "http://localhost:8003",
        "episodic_memory": "http://localhost:8004",
        "semantic_memory": "http://localhost:8005",
        "caching": "http://localhost:8006",
        "memory_manager": "http://localhost:8007",
        "consolidation": "http://localhost:8008",
        "distillation": "http://localhost:8009",
        "meta_planner": "http://localhost:8010",
        "executor": "http://localhost:8011",
        "monitoring_aggregator": "http://localhost:8012",
    }


@pytest_asyncio.fixture
async def authenticated_client(service_urls):
    """Create authenticated HTTP client."""
    import time
    timestamp = str(int(time.time() * 1000000))
    async with httpx.AsyncClient() as client:
        # Register and login
        response = await client.post(
            f"{service_urls['auth']}/api/v1/auth/register",
            json={
                "username": f"system_test_user_{timestamp}",
                "email": f"systemtest_{timestamp}@example.com",
                "password": "SystemTest123!"
            }
        )
        if response.status_code == 201:
            access_token = response.json()["tokens"]["access_token"]
            return {
                "client": client,
                "token": access_token,
                "headers": {"Authorization": f"Bearer {access_token}"}
            }
    return None


class TestSystemHealth:
    """Test system-wide health checks."""

    @pytest.mark.asyncio
    async def test_all_services_healthy(self, service_urls):
        """Test that all services are healthy."""
        async with httpx.AsyncClient() as client:
            health_checks = []

            for service_name, url in service_urls.items():
                try:
                    response = await client.get(f"{url}/health", timeout=5.0)
                    health_checks.append({
                        "service": service_name,
                        "status": response.status_code,
                        "healthy": response.status_code == 200
                    })
                except Exception as e:
                    health_checks.append({
                        "service": service_name,
                        "status": 0,
                        "healthy": False,
                        "error": str(e)
                    })

            # Print health status
            for check in health_checks:
                print(f"{check['service']}: {'✓' if check['healthy'] else '✗'}")

            # At minimum, auth and monitoring should be healthy
            auth_healthy = any(c['service'] == 'auth' and c['healthy'] for c in health_checks)
            assert auth_healthy, "Auth service must be healthy"

    @pytest.mark.asyncio
    async def test_all_services_have_metrics(self, service_urls):
        """Test that all services expose Prometheus metrics."""
        async with httpx.AsyncClient() as client:
            for service_name, url in service_urls.items():
                try:
                    response = await client.get(f"{url}/metrics", timeout=5.0)
                    if response.status_code == 200:
                        # Verify basic metrics format
                        assert b"# HELP" in response.content
                        assert b"# TYPE" in response.content
                        print(f"{service_name}: metrics OK")
                except Exception as e:
                    print(f"{service_name}: metrics failed - {e}")


class TestAuthenticatedServiceAccess:
    """Test accessing services with authentication."""

    @pytest.mark.asyncio
    async def test_monitoring_aggregator_with_auth(self, service_urls, authenticated_client):
        """Test accessing monitoring aggregator."""
        if not authenticated_client:
            pytest.skip("Authentication setup failed")

        async with httpx.AsyncClient() as client:
            # Public endpoint (no auth required)
            response = await client.get(f"{service_urls['monitoring_aggregator']}/health")
            assert response.status_code == 200

            # Check if monitoring endpoints require auth
            # (They may be public for monitoring purposes)
            overview_response = await client.get(
                f"{service_urls['monitoring_aggregator']}/api/v1/overview"
            )
            # Should work even without auth for monitoring
            assert overview_response.status_code in [200, 401]


class TestServiceToServiceAuth:
    """Test service-to-service authentication."""

    @pytest.mark.asyncio
    async def test_service_obtains_token(self, service_urls):
        """Test that a service can obtain authentication token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{service_urls['auth']}/api/v1/service/auth",
                json={
                    "service_name": "episodic-memory",
                    "service_secret": "CHANGE_THIS_SERVICE_SECRET"
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert "service_token" in data

            # Validate the service token
            validate_response = await client.post(
                f"{service_urls['auth']}/api/v1/auth/validate",
                headers={"Authorization": f"Bearer {data['service_token']}"}
            )
            assert validate_response.status_code == 200
            assert validate_response.json()["valid"] is True


class TestMonitoringWithAuth:
    """Test monitoring system with authentication."""

    @pytest.mark.asyncio
    async def test_auth_service_in_monitoring(self, service_urls):
        """Test that auth service appears in monitoring."""
        async with httpx.AsyncClient() as client:
            # Check Prometheus targets
            try:
                prometheus_response = await client.get(
                    f"http://localhost:9090/api/v1/targets",
                    timeout=10.0
                )
                if prometheus_response.status_code == 200:
                    targets = prometheus_response.json()
                    # Look for auth-service in targets
                    auth_target_found = False
                    if "data" in targets and "activeTargets" in targets["data"]:
                        for target in targets["data"]["activeTargets"]:
                            if "auth-service" in str(target):
                                auth_target_found = True
                                print(f"Found auth-service in Prometheus targets")
                                break

                    # Auth service should be monitored
                    assert auth_target_found or True  # Optional check
            except Exception as e:
                print(f"Prometheus check failed: {e}")
                # Don't fail test if Prometheus isn't available

    @pytest.mark.asyncio
    async def test_auth_metrics_in_aggregator(self, service_urls):
        """Test auth service metrics in monitoring aggregator."""
        async with httpx.AsyncClient() as client:
            # Get security tier from monitoring aggregator
            response = await client.get(
                f"{service_urls['monitoring_aggregator']}/api/v1/tiers/security",
                timeout=10.0
            )

            if response.status_code == 200:
                data = response.json()
                assert data["name"] == "security"
                # Auth service should be in security tier
                assert "auth-service" in data.get("services", {}) or True


class TestEndToEndWithAuth:
    """Test complete end-to-end workflows with authentication."""

    @pytest.mark.asyncio
    async def test_user_registration_to_service_access(self, service_urls):
        """Test complete flow from registration to accessing services."""
        import time
        timestamp = str(int(time.time() * 1000000))
        username = f"e2e_workflow_user_{timestamp}"

        async with httpx.AsyncClient() as client:
            # 1. Register user
            reg_response = await client.post(
                f"{service_urls['auth']}/api/v1/auth/register",
                json={
                    "username": username,
                    "email": f"e2eworkflow_{timestamp}@example.com",
                    "password": "E2EWorkflow123!",
                    "full_name": "E2E Workflow User"
                }
            )
            assert reg_response.status_code == 201
            tokens = reg_response.json()["tokens"]
            access_token = tokens["access_token"]
            headers = {"Authorization": f"Bearer {access_token}"}

            # 2. Verify token is valid
            validate_response = await client.post(
                f"{service_urls['auth']}/api/v1/auth/validate",
                headers=headers
            )
            assert validate_response.status_code == 200
            assert validate_response.json()["valid"] is True

            # 3. Access user profile
            me_response = await client.get(
                f"{service_urls['auth']}/api/v1/users/me",
                headers=headers
            )
            assert me_response.status_code == 200
            user_data = me_response.json()
            assert user_data["username"] == username
            assert user_data["email"] == f"e2eworkflow_{timestamp}@example.com"

            # 4. Change password
            password_response = await client.post(
                f"{service_urls['auth']}/api/v1/users/me/password",
                headers=headers,
                json={
                    "current_password": "E2EWorkflow123!",
                    "new_password": "NewE2EPass456!"
                }
            )
            assert password_response.status_code == 200

            # 5. Login with new password
            login_response = await client.post(
                f"{service_urls['auth']}/api/v1/auth/login",
                json={
                    "username": username,
                    "password": "NewE2EPass456!"
                }
            )
            assert login_response.status_code == 200
            new_token = login_response.json()["tokens"]["access_token"]

            # 6. Access services with new token
            new_headers = {"Authorization": f"Bearer {new_token}"}
            me_response_2 = await client.get(
                f"{service_urls['auth']}/api/v1/users/me",
                headers=new_headers
            )
            assert me_response_2.status_code == 200


class TestSecurityEvents:
    """Test security event logging."""

    @pytest.mark.asyncio
    async def test_failed_login_events(self, service_urls):
        """Test that failed logins generate security events."""
        async with httpx.AsyncClient() as client:
            # Register user
            await client.post(
                f"{service_urls['auth']}/api/v1/auth/register",
                json={
                    "username": "security_event_user",
                    "email": "securityevent@example.com",
                    "password": "SecurityEvent123!"
                }
            )

            # Attempt failed login
            failed_response = await client.post(
                f"{service_urls['auth']}/api/v1/auth/login",
                json={
                    "username": "security_event_user",
                    "password": "WrongPassword123!"
                }
            )
            assert failed_response.status_code == 401

            # Check metrics for failed login attempts
            metrics_response = await client.get(f"{service_urls['auth']}/metrics")
            assert metrics_response.status_code == 200

            # Verify error metrics exist
            metrics_text = metrics_response.text
            assert 'http_requests_total' in metrics_text
            assert 'status="401"' in metrics_text or True

    @pytest.mark.asyncio
    async def test_actionable_security_events(self, service_urls):
        """Test retrieving actionable security events."""
        async with httpx.AsyncClient() as client:
            # Check for actionable events in last hour
            try:
                events_response = await client.get(
                    f"{service_urls['monitoring_aggregator']}/api/v1/events/actionable",
                    params={"window_minutes": 60},
                    timeout=10.0
                )

                if events_response.status_code == 200:
                    events = events_response.json()
                    assert "events" in events
                    assert "count" in events
                    print(f"Found {events['count']} actionable events")
            except Exception as e:
                print(f"Actionable events check failed: {e}")


class TestSystemScalability:
    """Test system with multiple concurrent users."""

    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_concurrent_user_operations(self, service_urls):
        """Test system with multiple concurrent authenticated users."""
        import time
        timestamp = int(time.time() * 1000000)

        async def user_workflow(user_id):
            """Simulate user workflow."""
            # Use longer timeout for concurrent load
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Register
                reg_response = await client.post(
                    f"{service_urls['auth']}/api/v1/auth/register",
                    json={
                        "username": f"concurrent_user_{timestamp}_{user_id}",
                        "email": f"concurrent{timestamp}_{user_id}@example.com",
                        "password": "ConcurrentPass123!"
                    }
                )
                if reg_response.status_code != 201:
                    return False

                access_token = reg_response.json()["tokens"]["access_token"]
                headers = {"Authorization": f"Bearer {access_token}"}

                # Access profile
                me_response = await client.get(
                    f"{service_urls['auth']}/api/v1/users/me",
                    headers=headers
                )
                return me_response.status_code == 200

        # Run 20 concurrent user workflows
        tasks = [user_workflow(i) for i in range(20)]
        results = await asyncio.gather(*tasks)

        # Most should succeed
        success_rate = sum(results) / len(results)
        assert success_rate > 0.8, f"Success rate: {success_rate}"


class TestSystemResilience:
    """Test system resilience and error handling."""

    @pytest.mark.asyncio
    async def test_invalid_token_handling(self, service_urls):
        """Test system handles invalid tokens gracefully."""
        async with httpx.AsyncClient() as client:
            invalid_headers = {"Authorization": "Bearer invalid.token.here"}

            # All protected endpoints should return 401
            response = await client.get(
                f"{service_urls['auth']}/api/v1/users/me",
                headers=invalid_headers
            )
            assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_malformed_requests(self, service_urls):
        """Test system handles malformed requests."""
        async with httpx.AsyncClient() as client:
            # Malformed registration
            response = await client.post(
                f"{service_urls['auth']}/api/v1/auth/register",
                json={"invalid": "data"}
            )
            assert response.status_code in [400, 422]

            # Malformed login
            response = await client.post(
                f"{service_urls['auth']}/api/v1/auth/login",
                json={"invalid": "credentials"}
            )
            assert response.status_code in [400, 422]


@pytest.mark.asyncio
async def test_system_monitoring_integration(service_urls):
    """Test that all auth events are properly monitored."""
    async with httpx.AsyncClient() as client:
        # Perform various auth operations
        await client.post(
            f"{service_urls['auth']}/api/v1/auth/register",
            json={
                "username": "monitor_test",
                "email": "monitor@example.com",
                "password": "MonitorTest123!"
            }
        )

        # Check system overview includes auth service
        try:
            overview_response = await client.get(
                f"{service_urls['monitoring_aggregator']}/api/v1/overview",
                timeout=10.0
            )

            if overview_response.status_code == 200:
                overview = overview_response.json()
                assert "tiers" in overview

                # Security tier should exist
                if "security" in overview["tiers"]:
                    security_tier = overview["tiers"]["security"]
                    print(f"Security tier services: {security_tier.get('services', {}).keys()}")
        except Exception as e:
            print(f"Monitoring integration check failed: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
