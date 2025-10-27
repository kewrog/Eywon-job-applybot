import { Link } from 'react-router-dom'

export default function Terms() {
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link to="/" className="text-primary-600 hover:text-primary-500 mb-6 inline-block">
          ← Back to Home
        </Link>
        
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Terms of Service</h1>
        
        <div className="bg-white rounded-lg shadow p-8 space-y-6 text-gray-700">
          <section>
            <p className="text-sm text-gray-500 mb-4">Last updated: October 27, 2025</p>
            <p>
              Welcome to JobPilot AI. By accessing or using our services, you agree to be bound by these Terms of Service.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">1. Acceptance of Terms</h2>
            <p>
              By creating an account and using JobPilot AI, you agree to comply with these Terms of Service and all applicable laws and regulations.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">2. Description of Service</h2>
            <p>
              JobPilot AI is an automated job application platform that uses AI to discover jobs, tailor resumes, and submit applications on your behalf. We do not guarantee job offers or interview invitations.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">3. User Responsibilities</h2>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li>Provide accurate and truthful information</li>
              <li>Maintain the confidentiality of your account credentials</li>
              <li>Review and approve AI-generated content before submission</li>
              <li>Comply with job board and employer terms of service</li>
              <li>Not use the service for fraudulent or illegal purposes</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">4. Subscription and Billing</h2>
            <p>
              Paid plans are billed monthly or annually. You may cancel at any time, but refunds are not provided for partial billing periods unless required by law.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">5. Intellectual Property</h2>
            <p>
              You retain ownership of your resume, cover letters, and personal data. We retain rights to our platform, algorithms, and AI models.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">6. Limitation of Liability</h2>
            <p>
              JobPilot AI is provided "as is" without warranties. We are not liable for job application outcomes, technical issues, or indirect damages.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">7. Termination</h2>
            <p>
              We may suspend or terminate your account for violations of these terms or fraudulent activity. You may delete your account at any time.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">8. Changes to Terms</h2>
            <p>
              We may modify these terms at any time. Continued use after changes constitutes acceptance of the new terms.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">9. Contact</h2>
            <p>
              For questions about these Terms, contact us at <a href="mailto:legal@jobpilot.ai" className="text-primary-600 hover:underline">legal@jobpilot.ai</a>
            </p>
          </section>
        </div>
      </div>
    </div>
  )
}
