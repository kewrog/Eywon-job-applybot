from __future__ import annotations


def test_phase3_parse_and_fit(client):
    # Register/login
    r = client.post('/api/v1/auth/register', json={'email': 'p3@example.com', 'password': 'Passw0rd!'})
    assert r.status_code in (200, 400)
    r = client.post('/api/v1/auth/login', data={'username': 'p3@example.com', 'password': 'Passw0rd!'}, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    assert r.status_code == 200
    token = r.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    # Create minimal profile
    prof = {
        'first_name': 'Test',
        'last_name': 'User',
        'summary': 'Python backend engineer with FastAPI and SQLAlchemy.',
    }
    r = client.post('/api/v1/profiles/me', headers=headers, json=prof)
    if r.status_code == 400:  # already exists
        pass
    else:
        assert r.status_code == 200

    # Create a search and run pipeline (mock fetcher)
    body = {
        'name': 'Phase3',
        'keywords': '["python","fastapi"]',
        'location': 'Remote',
        'job_type': 'full-time',
        'sources': '["linkedin"]',
    }
    r = client.post('/api/v1/searches/', headers=headers, json=body)
    assert r.status_code == 200
    search_id = r.json()['id']

    r = client.post(f'/api/v1/searches/{search_id}/run', headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data['clean_jobs'] >= 1

    # Get a job
    r = client.get('/api/v1/jobs/', headers=headers)
    assert r.status_code == 200
    jobs = r.json()
    assert len(jobs) >= 1
    job_id = jobs[0]['id']

    # Parse JD
    r = client.post('/api/v1/jd/parse', headers=headers, params={'job_id': job_id})
    assert r.status_code == 200
    parsed_job_id = r.json()['parsed_job_id']
    assert isinstance(parsed_job_id, int)

    # Calculate fit
    r = client.post(f'/api/v1/jobs/{job_id}/fit', headers=headers)
    assert r.status_code == 200
    fit = r.json()
    assert fit['overall_fit_score'] >= 0
    assert fit['skills_match_score'] >= 0


def test_phase4_tailoring_artifacts(client):
    # Register/login
    r = client.post('/api/v1/auth/register', json={'email': 'p4@example.com', 'password': 'Passw0rd!'})
    assert r.status_code in (200, 400)
    r = client.post('/api/v1/auth/login', data={'username': 'p4@example.com', 'password': 'Passw0rd!'}, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    assert r.status_code == 200
    token = r.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    # Ensure profile exists
    prof = {
        'first_name': 'Tail',
        'last_name': 'Or',
        'summary': 'Engineer skilled in Python, FastAPI, SQL, and Docker.',
    }
    r = client.post('/api/v1/profiles/me', headers=headers, json=prof)
    if r.status_code == 400:
        pass
    else:
        assert r.status_code == 200

    # Run pipeline to get a job
    body = {
        'name': 'Phase4',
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

    r = client.get('/api/v1/jobs/', headers=headers)
    assert r.status_code == 200
    job_id = r.json()[0]['id']

    # Parse before tailoring (tailoring expects ParsedJob exists)
    r = client.post('/api/v1/jd/parse', headers=headers, params={'job_id': job_id})
    assert r.status_code == 200

    # Tailor
    r = client.post('/api/v1/tailor/', headers=headers, params={'job_id': job_id})
    assert r.status_code == 200
    data = r.json()
    assert 'application_id' in data
    assert 'resume_bullets_path' in data and data['resume_bullets_path']
    assert 'cover_letter_path' in data and data['cover_letter_path']
