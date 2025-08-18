from __future__ import annotations


def test_applications_flow(client):
    # Register/login
    r = client.post('/api/v1/auth/register', json={'email': 'apps@example.com', 'password': 'Passw0rd!'})
    assert r.status_code in (200, 400)
    r = client.post('/api/v1/auth/login', data={'username': 'apps@example.com', 'password': 'Passw0rd!'}, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    assert r.status_code == 200
    token = r.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    # Ensure profile exists
    prof = {
        'first_name': 'App',
        'last_name': 'User',
        'summary': 'Python developer experienced in FastAPI and SQLAlchemy.'
    }
    r = client.post('/api/v1/profiles/me', headers=headers, json=prof)
    if r.status_code == 400:
        pass
    else:
        assert r.status_code == 200

    # Run pipeline to get a job
    body = {
        'name': 'AppsFlow',
        'keywords': '["python","api"]',
        'location': 'Remote',
        'job_type': 'full-time',
        'sources': '["indeed"]',
    }
    r = client.post('/api/v1/searches/', headers=headers, json=body)
    assert r.status_code == 200
    search_id = r.json()['id']

    r = client.post(f'/api/v1/searches/{search_id}/run', headers=headers)
    assert r.status_code == 200
    assert r.json()['clean_jobs'] >= 1

    # Pick a job
    r = client.get('/api/v1/jobs/', headers=headers)
    assert r.status_code == 200
    jobs = r.json()
    assert len(jobs) >= 1
    job_id = jobs[0]['id']

    # Ensure parsed job exists
    r = client.post('/api/v1/jd/parse', headers=headers, params={'job_id': job_id})
    assert r.status_code == 200

    # Tailor to create application
    r = client.post('/api/v1/tailor/', headers=headers, params={'job_id': job_id})
    assert r.status_code == 200
    data = r.json()
    assert 'application_id' in data
    app_id = data['application_id']

    # List applications
    r = client.get('/api/v1/applications/', headers=headers)
    assert r.status_code == 200
    apps = r.json()
    assert any(a['id'] == app_id for a in apps)

    # List artifacts for application
    r = client.get(f'/api/v1/applications/{app_id}/artifacts', headers=headers)
    assert r.status_code == 200
    artifacts = r.json()
    assert isinstance(artifacts, list) and len(artifacts) >= 2

    # Update application status to applied
    r = client.put(f'/api/v1/applications/{app_id}/status', headers=headers, params={'status': 'applied'})
    assert r.status_code == 200

    # Verify updated status via list
    r = client.get('/api/v1/applications/', headers=headers)
    assert r.status_code == 200
    apps = r.json()
    found = next(a for a in apps if a['id'] == app_id)
    assert found['status'] in ("applied", None) or found['status'] == 'applied'
