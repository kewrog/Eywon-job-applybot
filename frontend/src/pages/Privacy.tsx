import { Link } from 'react-router-dom'

export default function Privacy() {
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link to="/" className="text-primary-600 hover:text-primary-500 mb-6 inline-block">
          ← Back to Home
        </Link>
        
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Privacy Policy</h1>
        
        <div className="bg-white rounded-lg shadow p-8 space-y-6 text-gray-700">
          <section>
            <p className="text-sm text-gray-500 mb-4">Last updated: October 27, 2025</p>
            <p className="mb-3">
              JobPilot AI ("we", "our", or "us") is committed to protecting your privacy. This Privacy Policy explains how we collect, use, disclose, and safeguard your information when you use our job application automation platform.
            </p>
            <div className="bg-gray-50 p-4 rounded border border-gray-200">
              <p className="font-semibold text-gray-900 mb-2">Data Controller:</p>
              <p className="text-sm">
                JobPilot AI, Inc.<br />
                123 Tech Street, Suite 400<br />
                San Francisco, CA 94105<br />
                United States<br />
                Email: <a href="mailto:legal@jobpilot.ai" className="text-primary-600 hover:underline">legal@jobpilot.ai</a>
              </p>
              <p className="font-semibold text-gray-900 mt-3 mb-2">EU Representative (GDPR Article 27):</p>
              <p className="text-sm">
                Privacy Services EU Ltd<br />
                Email: <a href="mailto:eu-rep@jobpilot.ai" className="text-primary-600 hover:underline">eu-rep@jobpilot.ai</a>
              </p>
            </div>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">1. Information We Collect</h2>
            <h3 className="text-lg font-medium text-gray-900 mb-2">1.1 Personal Information</h3>
            <p className="mb-3">We collect information that you provide directly to us:</p>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li>Name, email address, and contact information</li>
              <li>Resume, cover letters, and professional credentials</li>
              <li>Job preferences, skills, and career objectives</li>
              <li>Login credentials (securely hashed)</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">2. How We Use Your Information</h2>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li>Provide and maintain our job application automation services</li>
              <li>Tailor resumes and cover letters using AI</li>
              <li>Submit job applications on your behalf</li>
              <li>Track and manage your applications</li>
              <li>Improve our services through analytics</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">3. Data Security</h2>
            <p>We implement industry-standard security measures including encryption in transit and at rest, secure password hashing, and regular security audits.</p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">4. Lawful Basis for Processing (GDPR)</h2>
            <p className="mb-2">We process your personal data under the following legal bases:</p>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li><strong>Contract</strong>: To provide our job application services</li>
              <li><strong>Consent</strong>: For marketing communications (you may opt-out)</li>
              <li><strong>Legitimate Interest</strong>: To improve our services and prevent fraud</li>
              <li><strong>Legal Obligation</strong>: To comply with tax, accounting, and legal requirements</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">5. Data Retention</h2>
            <p className="mb-2">We retain your data for the following periods:</p>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li><strong>Active accounts</strong>: As long as your account is active</li>
              <li><strong>After account deletion</strong>: 30 days (for recovery), then permanently deleted</li>
              <li><strong>Billing records</strong>: 7 years (legal requirement)</li>
              <li><strong>Anonymized analytics</strong>: Indefinitely</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">6. Your Rights (GDPR Compliance)</h2>
            <p className="mb-2">You have the following rights under GDPR:</p>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li><strong>Right to Access</strong>: Request a copy of your personal data</li>
              <li><strong>Right to Rectification</strong>: Correct inaccurate information</li>
              <li><strong>Right to Erasure</strong>: Request deletion ("right to be forgotten")</li>
              <li><strong>Right to Data Portability</strong>: Export data in JSON format</li>
              <li><strong>Right to Restriction</strong>: Limit how we process your data</li>
              <li><strong>Right to Object</strong>: Opt-out of certain processing activities</li>
              <li><strong>Right to Withdraw Consent</strong>: Revoke consent at any time</li>
            </ul>
            <p className="mt-3">
              To exercise these rights, email <a href="mailto:privacy@jobpilot.ai" className="text-primary-600 hover:underline">privacy@jobpilot.ai</a> with "GDPR Request" in the subject. We will respond within 30 days.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">7. Data Processors and Subprocessors</h2>
            <p className="mb-2">We use the following third-party processors:</p>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li><strong>Replit</strong>: Hosting and database (US) - <a href="https://replit.com/site/privacy" target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">DPA</a></li>
              <li><strong>OpenAI</strong>: AI model processing (US) - <a href="https://openai.com/policies/data-processing-addendum" target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">DPA with SCCs</a></li>
              <li><strong>Anthropic</strong>: AI model processing (US) - <a href="https://www.anthropic.com/legal/privacy" target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">DPA with SCCs</a></li>
              <li><strong>Stripe</strong>: Payment processing (US/EU) - <a href="https://stripe.com/privacy" target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline">GDPR compliant</a></li>
            </ul>
            <p className="mt-2">All processors are bound by Data Processing Agreements (DPA) with Standard Contractual Clauses (SCCs) approved by the EU Commission. You may request copies of these agreements by contacting <a href="mailto:dpo@jobpilot.ai" className="text-primary-600 hover:underline">dpo@jobpilot.ai</a>.</p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">8. International Data Transfers</h2>
            <p>
              Your data may be transferred to and processed in the United States. We ensure adequate protection through:
            </p>
            <ul className="list-disc list-inside space-y-1 ml-4 mt-2">
              <li>Standard Contractual Clauses (SCCs) approved by the EU Commission</li>
              <li>Data Processing Agreements with all processors</li>
              <li>Encryption in transit and at rest</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">9. Data Subject Request Process</h2>
            <p className="mb-2">To submit a data subject request:</p>
            <ol className="list-decimal list-inside space-y-1 ml-4">
              <li>Email <a href="mailto:privacy@jobpilot.ai" className="text-primary-600 hover:underline">privacy@jobpilot.ai</a></li>
              <li>Include "GDPR Request" in subject line</li>
              <li>Specify your request type (access, deletion, portability, etc.)</li>
              <li>Provide proof of identity (for security)</li>
              <li>We will respond within 30 days</li>
            </ol>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-gray-900 mb-3">10. Contact Us & DPO</h2>
            <p className="mb-2">For privacy questions or GDPR requests:</p>
            <ul className="space-y-1">
              <li><strong>Email</strong>: <a href="mailto:privacy@jobpilot.ai" className="text-primary-600 hover:underline">privacy@jobpilot.ai</a></li>
              <li><strong>Data Protection Officer</strong>: <a href="mailto:dpo@jobpilot.ai" className="text-primary-600 hover:underline">dpo@jobpilot.ai</a></li>
              <li><strong>Supervisory Authority</strong>: You have the right to lodge a complaint with your local data protection authority</li>
            </ul>
          </section>
        </div>
      </div>
    </div>
  )
}
