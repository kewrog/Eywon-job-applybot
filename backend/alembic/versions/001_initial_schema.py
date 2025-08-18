"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('is_verified', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)

    # Create profiles table
    op.create_table('profiles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('experience_years', sa.Integer(), nullable=True),
        sa.Column('current_role', sa.String(length=255), nullable=True),
        sa.Column('desired_role', sa.String(length=255), nullable=True),
        sa.Column('desired_salary_min', sa.Float(), nullable=True),
        sa.Column('desired_salary_max', sa.Float(), nullable=True),
        sa.Column('preferred_locations', sa.Text(), nullable=True),  # JSON array
        sa.Column('remote_preference', sa.String(length=50), nullable=True),
        sa.Column('visa_status', sa.String(length=50), nullable=True),
        sa.Column('resume_file_path', sa.String(length=500), nullable=True),
        sa.Column('linkedin_url', sa.String(length=500), nullable=True),
        sa.Column('github_url', sa.String(length=500), nullable=True),
        sa.Column('portfolio_url', sa.String(length=500), nullable=True),
        sa.Column('auto_submit_enabled', sa.Boolean(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_profiles_id'), 'profiles', ['id'], unique=False)

    # Create skills table
    op.create_table('skills',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('profile_id', sa.Integer(), nullable=False),
        sa.Column('skill_name', sa.String(length=255), nullable=False),
        sa.Column('skill_level', sa.String(length=50), nullable=True),  # beginner, intermediate, advanced, expert
        sa.Column('years_experience', sa.Integer(), nullable=True),
        sa.Column('is_certified', sa.Boolean(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['profile_id'], ['profiles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_skills_id'), 'skills', ['id'], unique=False)

    # Create projects table
    op.create_table('projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('profile_id', sa.Integer(), nullable=False),
        sa.Column('project_name', sa.String(length=255), nullable=False),
        sa.Column('project_description', sa.Text(), nullable=True),
        sa.Column('technologies_used', sa.Text(), nullable=True),  # JSON array
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_current', sa.Boolean(), nullable=True),
        sa.Column('project_url', sa.String(length=500), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['profile_id'], ['profiles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_projects_id'), 'projects', ['id'], unique=False)

    # Create certifications table
    op.create_table('certifications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('profile_id', sa.Integer(), nullable=False),
        sa.Column('certification_name', sa.String(length=255), nullable=False),
        sa.Column('issuing_organization', sa.String(length=255), nullable=True),
        sa.Column('issue_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expiry_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('credential_id', sa.String(length=255), nullable=True),
        sa.Column('credential_url', sa.String(length=500), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['profile_id'], ['profiles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_certifications_id'), 'certifications', ['id'], unique=False)

    # Create saved_searches table
    op.create_table('saved_searches',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('keywords', sa.Text(), nullable=True),  # JSON array
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('salary_min', sa.Float(), nullable=True),
        sa.Column('salary_max', sa.Float(), nullable=True),
        sa.Column('job_type', sa.String(length=50), nullable=True),  # full-time, part-time, contract, internship, temporary
        sa.Column('remote_preference', sa.String(length=50), nullable=True),  # remote_only, hybrid, on_site, any
        sa.Column('visa_sponsorship_required', sa.Boolean(), nullable=True),
        sa.Column('company_blacklist', sa.Text(), nullable=True),  # comma-separated company names
        sa.Column('company_whitelist', sa.Text(), nullable=True),  # comma-separated company names
        sa.Column('sources', sa.Text(), nullable=True),  # JSON array: ["linkedin", "indeed", "greenhouse", "lever"]
        sa.Column('schedule', sa.String(length=100), nullable=True),  # cron expression for automated runs
        sa.Column('is_active', sa.Boolean(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_saved_searches_id'), 'saved_searches', ['id'], unique=False)

    # Create jobs_raw table
    op.create_table('jobs_raw',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source', sa.String(length=50), nullable=False),
        sa.Column('source_url', sa.String(length=1000), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('company', sa.String(length=255), nullable=False),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('raw_html', sa.Text(), nullable=True),
        sa.Column('posted_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('salary_range', sa.String(length=255), nullable=True),
        sa.Column('job_type', sa.String(length=50), nullable=True),
        sa.Column('remote_option', sa.String(length=50), nullable=True),
        sa.Column('visa_sponsorship', sa.Boolean(), nullable=True),
    sa.Column('is_processed', sa.Boolean(), nullable=True),
    sa.Column('processing_error', sa.Text(), nullable=True),
    sa.Column('scraped_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_jobs_raw_id'), 'jobs_raw', ['id'], unique=False)

    # Create jobs_clean table
    op.create_table('jobs_clean',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('job_raw_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('company', sa.String(length=255), nullable=False),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('application_url', sa.String(length=1000), nullable=True),
        sa.Column('posted_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('salary_range', sa.String(length=255), nullable=True),
        sa.Column('job_type', sa.String(length=50), nullable=True),
        sa.Column('remote_option', sa.String(length=50), nullable=True),
        sa.Column('visa_sponsorship', sa.Boolean(), nullable=True),
        sa.Column('source', sa.String(length=50), nullable=True),  # Copy from job_raw for easier querying
    sa.Column('requirements', sa.Text(), nullable=True),
    sa.Column('benefits', sa.Text(), nullable=True),
    sa.Column('application_deadline', sa.DateTime(timezone=True), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['job_raw_id'], ['jobs_raw.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_jobs_clean_id'), 'jobs_clean', ['id'], unique=False)

    # Create parsed_jobs table
    op.create_table('parsed_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('job_clean_id', sa.Integer(), nullable=False),
        sa.Column('must_have_skills', sa.Text(), nullable=True),  # JSON array
        sa.Column('preferred_skills', sa.Text(), nullable=True),  # JSON array
        sa.Column('keywords', sa.Text(), nullable=True),  # JSON array
        sa.Column('experience_requirements', sa.Text(), nullable=True),  # JSON object
        sa.Column('education_requirements', sa.Text(), nullable=True),  # JSON object
        sa.Column('role_summary', sa.Text(), nullable=True),
        sa.Column('responsibilities', sa.Text(), nullable=True),  # JSON array
        sa.Column('benefits', sa.Text(), nullable=True),  # JSON array
        sa.Column('company_culture', sa.Text(), nullable=True),
        sa.Column('team_size', sa.String(length=100), nullable=True),
        sa.Column('tech_stack', sa.Text(), nullable=True),  # JSON array
        sa.Column('parsing_confidence', sa.Float(), nullable=True),
        sa.Column('parsing_model', sa.String(length=100), nullable=True),
        sa.Column('parsing_metadata', sa.Text(), nullable=True),  # JSON object
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['job_clean_id'], ['jobs_clean.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_parsed_jobs_id'), 'parsed_jobs', ['id'], unique=False)

    # Create job_fit table
    op.create_table('job_fit',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('parsed_job_id', sa.Integer(), nullable=False),
        sa.Column('profile_id', sa.Integer(), nullable=False),
        sa.Column('overall_fit_score', sa.Float(), nullable=False),
        sa.Column('skills_match_score', sa.Float(), nullable=False),
        sa.Column('experience_match_score', sa.Float(), nullable=False),
        sa.Column('location_match_score', sa.Float(), nullable=False),
        sa.Column('salary_match_score', sa.Float(), nullable=False),
        sa.Column('matching_skills', sa.Text(), nullable=True),  # JSON array
        sa.Column('missing_skills', sa.Text(), nullable=True),  # JSON array
        sa.Column('recommendations', sa.Text(), nullable=True),  # JSON array
        sa.Column('fit_calculation_metadata', sa.Text(), nullable=True),  # JSON object
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['parsed_job_id'], ['parsed_jobs.id'], ),
        sa.ForeignKeyConstraint(['profile_id'], ['profiles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_job_fit_id'), 'job_fit', ['id'], unique=False)

    # Create applications table
    op.create_table('applications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('job_clean_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=True),  # sourced, applied, interview, offer, rejected
        sa.Column('application_url', sa.String(length=1000), nullable=True),
        sa.Column('tailored_resume_path', sa.String(length=500), nullable=True),
        sa.Column('tailored_cover_letter_path', sa.String(length=500), nullable=True),
        sa.Column('is_auto_submitted', sa.Boolean(), nullable=True),
        sa.Column('automation_logs', sa.Text(), nullable=True),  # JSON object
        sa.Column('follow_up_notes', sa.Text(), nullable=True),
        sa.Column('interview_scheduled', sa.DateTime(timezone=True), nullable=True),
    sa.Column('status_updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['job_clean_id'], ['jobs_clean.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_applications_id'), 'applications', ['id'], unique=False)

    # Create application_steps table
    op.create_table('application_steps',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('application_id', sa.Integer(), nullable=False),
        sa.Column('step_name', sa.String(length=255), nullable=False),
        sa.Column('step_status', sa.String(length=50), nullable=True),  # pending, completed, failed, skipped
        sa.Column('step_order', sa.Integer(), nullable=True),
        sa.Column('automation_screenshot_path', sa.String(length=500), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('step_data', sa.Text(), nullable=True),  # JSON object
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['application_id'], ['applications.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_application_steps_id'), 'application_steps', ['id'], unique=False)

    # Create artifacts table
    op.create_table('artifacts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('application_id', sa.Integer(), nullable=False),
        sa.Column('artifact_type', sa.String(length=100), nullable=False),  # resume, cover_letter, screenshot, etc.
        sa.Column('file_path', sa.String(length=500), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('mime_type', sa.String(length=100), nullable=True),
        sa.Column('metadata', sa.Text(), nullable=True),  # JSON object
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['application_id'], ['applications.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_artifacts_id'), 'artifacts', ['id'], unique=False)

    # Create embeddings_profile table
    op.create_table('embeddings_profile',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('profile_id', sa.Integer(), nullable=False),
        sa.Column('embedding_type', sa.String(length=100), nullable=False),  # skills, experience, summary
        sa.Column('embedding_model', sa.String(length=100), nullable=False),
        sa.Column('embedding_vector', sa.Text(), nullable=False),  # JSON array of floats
        sa.Column('text_content', sa.Text(), nullable=True),  # Original text that was embedded
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['profile_id'], ['profiles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_embeddings_profile_id'), 'embeddings_profile', ['id'], unique=False)

    # Create embeddings_jobs table
    op.create_table('embeddings_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('parsed_job_id', sa.Integer(), nullable=False),
        sa.Column('embedding_type', sa.String(length=100), nullable=False),  # requirements, description, skills
        sa.Column('embedding_model', sa.String(length=100), nullable=False),
        sa.Column('embedding_vector', sa.Text(), nullable=False),  # JSON array of floats
        sa.Column('text_content', sa.Text(), nullable=True),  # Original text that was embedded
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['parsed_job_id'], ['parsed_jobs.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_embeddings_jobs_id'), 'embeddings_jobs', ['id'], unique=False)

    # Create llm_usage table
    op.create_table('llm_usage',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.String(length=50), nullable=False),  # openai, anthropic, ollama
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('operation', sa.String(length=100), nullable=False),  # job_parsing, fit_calculation, etc.
        sa.Column('input_tokens', sa.Integer(), nullable=True),
        sa.Column('output_tokens', sa.Integer(), nullable=True),
        sa.Column('total_tokens', sa.Integer(), nullable=True),
        sa.Column('input_cost', sa.Float(), nullable=True),
        sa.Column('output_cost', sa.Float(), nullable=True),
        sa.Column('total_cost', sa.Float(), nullable=True),
        sa.Column('job_id', sa.Integer(), nullable=True),
        sa.Column('application_id', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['application_id'], ['applications.id'], ),
        sa.ForeignKeyConstraint(['job_id'], ['jobs_clean.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_llm_usage_id'), 'llm_usage', ['id'], unique=False)

    # Create events table
    op.create_table('events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('event_type', sa.String(length=100), nullable=False),
        sa.Column('event_level', sa.String(length=20), nullable=True),  # info, warning, error, debug
        sa.Column('event_source', sa.String(length=100), nullable=False),  # job_fetcher, job_filter, etc.
        sa.Column('event_data', sa.Text(), nullable=True),  # JSON object
        sa.Column('event_message', sa.Text(), nullable=True),
        sa.Column('session_id', sa.String(length=255), nullable=True),
        sa.Column('request_id', sa.String(length=255), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.Column('job_id', sa.Integer(), nullable=True),
        sa.Column('application_id', sa.Integer(), nullable=True),
        sa.Column('search_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['application_id'], ['applications.id'], ),
        sa.ForeignKeyConstraint(['job_id'], ['jobs_clean.id'], ),
        sa.ForeignKeyConstraint(['search_id'], ['saved_searches.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_events_id'), 'events', ['id'], unique=False)



def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index(op.f('ix_events_id'), table_name='events')
    op.drop_table('events')
    
    op.drop_index(op.f('ix_llm_usage_id'), table_name='llm_usage')
    op.drop_table('llm_usage')
    
    op.drop_index(op.f('ix_embeddings_jobs_id'), table_name='embeddings_jobs')
    op.drop_table('embeddings_jobs')
    
    op.drop_index(op.f('ix_embeddings_profile_id'), table_name='embeddings_profile')
    op.drop_table('embeddings_profile')
    
    op.drop_index(op.f('ix_artifacts_id'), table_name='artifacts')
    op.drop_table('artifacts')
    
    op.drop_index(op.f('ix_application_steps_id'), table_name='application_steps')
    op.drop_table('application_steps')
    
    op.drop_index(op.f('ix_applications_id'), table_name='applications')
    op.drop_table('applications')
    
    op.drop_index(op.f('ix_job_fit_id'), table_name='job_fit')
    op.drop_table('job_fit')
    
    op.drop_index(op.f('ix_parsed_jobs_id'), table_name='parsed_jobs')
    op.drop_table('parsed_jobs')
    
    op.drop_index(op.f('ix_jobs_clean_id'), table_name='jobs_clean')
    op.drop_table('jobs_clean')
    
    op.drop_index(op.f('ix_jobs_raw_id'), table_name='jobs_raw')
    op.drop_table('jobs_raw')
    
    op.drop_index(op.f('ix_saved_searches_id'), table_name='saved_searches')
    op.drop_table('saved_searches')
    
    op.drop_index(op.f('ix_certifications_id'), table_name='certifications')
    op.drop_table('certifications')
    
    op.drop_index(op.f('ix_projects_id'), table_name='projects')
    op.drop_table('projects')
    
    op.drop_index(op.f('ix_skills_id'), table_name='skills')
    op.drop_table('skills')
    
    op.drop_index(op.f('ix_profiles_id'), table_name='profiles')
    op.drop_table('profiles')
    
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')

