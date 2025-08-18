def test_auth_search_run_jobs(client):
    # Register (ignore 400)
    r = client.post('/api/v1/auth/register', json={'email': 'ui@example.com', 'password': 'Passw0rd!'})
    assert r.status_code in (200, 400)

    # Login
    r = client.post('/api/v1/auth/login', data={'username': 'ui@example.com', 'password': 'Passw0rd!'}, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    assert r.status_code == 200
    token = r.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    # Create search
    body = {
        'name': 'UI Demo',
        'keywords': '["python","backend"]',
        'location': 'Remote',
        'job_type': 'full-time',
        'sources': '["linkedin","indeed"]',
    }
    r = client.post('/api/v1/searches/', headers=headers, json=body)
    assert r.status_code == 200
    search_id = r.json()['id']

    # Run pipeline
    r = client.post(f'/api/v1/searches/{search_id}/run', headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data['raw_jobs'] >= 1
    assert data['clean_jobs'] >= 1

    # List jobs
    r = client.get('/api/v1/jobs/', headers=headers)
    assert r.status_code == 200
    jobs = r.json()
    assert isinstance(jobs, list)
    assert len(jobs) >= 1
