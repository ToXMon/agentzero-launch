'use client';

import Link from 'next/link';
import Layout from '@/components/layout/Layout';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white dark:bg-gray-900">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-brand-50 to-blue-50 dark:from-gray-900 dark:to-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 sm:py-32">
          <div className="text-center">
            <h1 className="text-5xl sm:text-6xl font-extrabold text-gray-900 dark:text-white tracking-tight">
              Deploy AI Agents in{' '}
              <span className="text-brand-500">under 60 seconds</span>
            </h1>
            <p className="mt-6 text-xl text-gray-600 dark:text-gray-400 max-w-3xl mx-auto">
              One-click deployment platform for AI agents on Akash Network. 
              60-85% cheaper than AWS with enterprise-grade security.
            </p>
            <div className="mt-10 flex justify-center gap-4">
              <Link
                href="/register"
                className="px-8 py-4 bg-brand-500 text-white text-lg font-semibold rounded-lg hover:bg-brand-600 transition-colors shadow-lg"
              >
                Start Free Trial
              </Link>
              <Link
                href="/login"
                className="px-8 py-4 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 text-lg font-semibold rounded-lg border border-gray-300 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
              >
                Sign In
              </Link>
            </div>
            <p className="mt-4 text-sm text-gray-500 dark:text-gray-400">
              No credit card required • Free tier available
            </p>
          </div>

          {/* Stats */}
          <div className="mt-16 grid grid-cols-1 sm:grid-cols-3 gap-8">
            <div className="text-center">
              <p className="text-4xl font-bold text-gray-900 dark:text-white">60s</p>
              <p className="mt-2 text-gray-600 dark:text-gray-400">Average deployment time</p>
            </div>
            <div className="text-center">
              <p className="text-4xl font-bold text-green-500">80%</p>
              <p className="mt-2 text-gray-600 dark:text-gray-400">Cost savings vs AWS</p>
            </div>
            <div className="text-center">
              <p className="text-4xl font-bold text-gray-900 dark:text-white">99.9%</p>
              <p className="mt-2 text-gray-600 dark:text-gray-400">Uptime SLA</p>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 bg-white dark:bg-gray-900">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
              Everything you need to deploy AI agents
            </h2>
            <p className="mt-4 text-xl text-gray-600 dark:text-gray-400">
              Built for developers, optimized for speed and cost
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <FeatureCard
              icon="🚀"
              title="One-Click Deployment"
              description="Deploy any AI agent in under 60 seconds. No manual configuration required."
            />
            <FeatureCard
              icon="💰"
              title="60-85% Cost Savings"
              description="Leverage Akash Network's decentralized cloud for massive cost reductions."
            />
            <FeatureCard
              icon="🔒"
              title="Enterprise Security"
              description="Isolated tenants, seccomp profiles, and automatic lease renewal."
            />
            <FeatureCard
              icon="🤖"
              title="Pre-built Agents"
              description="Deploy conversation bots, code reviewers, data processors, and more."
            />
            <FeatureCard
              icon="📊"
              title="Real-time Monitoring"
              description="Track costs, usage, and deployment health with comprehensive dashboards."
            />
            <FeatureCard
              icon="🌍"
              title="Global Providers"
              description="Choose from multiple cloud providers across different regions."
            />
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section className="py-24 bg-gray-50 dark:bg-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
              Simple, transparent pricing
            </h2>
            <p className="mt-4 text-xl text-gray-600 dark:text-gray-400">
              Pay only for what you use. No hidden fees.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            <PricingCard
              name="Starter"
              price="$8"
              description="For small projects and testing"
              features={['0.5 vCPU', '1Gi RAM', '5Gi Storage', 'Basic Support']}
              cta="Start Free"
              highlighted={false}
            />
            <PricingCard
              name="Professional"
              price="$24"
              description="For production workloads"
              features={['1 vCPU', '2Gi RAM', '10Gi Storage', 'Priority Support', 'Auto-scaling']}
              cta="Get Started"
              highlighted={true}
            />
            <PricingCard
              name="Enterprise"
              price="$79"
              description="For high-scale applications"
              features={['2 vCPU', '4Gi RAM', '20Gi Storage', '24/7 Support', 'Custom SLA', 'Dedicated resources']}
              cta="Contact Sales"
              highlighted={false}
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 bg-brand-500">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-bold text-white mb-4">
            Ready to deploy your first AI agent?
          </h2>
          <p className="text-xl text-brand-100 mb-8 max-w-2xl mx-auto">
            Join thousands of developers building on Akash Network with AgentZero Launch.
          </p>
          <Link
            href="/register"
            className="inline-block px-8 py-4 bg-white text-brand-500 text-lg font-semibold rounded-lg hover:bg-gray-100 transition-colors shadow-lg"
          >
            Start Building Today
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div>
              <h3 className="text-white font-semibold mb-4">AgentZero Launch</h3>
              <p className="text-sm">
                One-click AI agent deployment on Akash Network.
              </p>
            </div>
            <div>
              <h3 className="text-white font-semibold mb-4">Product</h3>
              <ul className="space-y-2 text-sm">
                <li><Link href="/features" className="hover:text-white">Features</Link></li>
                <li><Link href="/pricing" className="hover:text-white">Pricing</Link></li>
                <li><Link href="/docs" className="hover:text-white">Documentation</Link></li>
              </ul>
            </div>
            <div>
              <h3 className="text-white font-semibold mb-4">Company</h3>
              <ul className="space-y-2 text-sm">
                <li><Link href="/about" className="hover:text-white">About</Link></li>
                <li><Link href="/blog" className="hover:text-white">Blog</Link></li>
                <li><Link href="/careers" className="hover:text-white">Careers</Link></li>
              </ul>
            </div>
            <div>
              <h3 className="text-white font-semibold mb-4">Legal</h3>
              <ul className="space-y-2 text-sm">
                <li><Link href="/privacy" className="hover:text-white">Privacy Policy</Link></li>
                <li><Link href="/terms" className="hover:text-white">Terms of Service</Link></li>
              </ul>
            </div>
          </div>
          <div className="mt-8 pt-8 border-t border-gray-800 text-center text-sm">
            <p>&copy; 2026 AgentZero Launch. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

function FeatureCard({ icon, title, description }: { icon: string; title: string; description: string }) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6 hover:shadow-md transition-shadow">
      <div className="text-4xl mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
        {title}
      </h3>
      <p className="text-gray-600 dark:text-gray-400">
        {description}
      </p>
    </div>
  );
}

function PricingCard({ name, price, description, features, cta, highlighted }: any) {
  return (
    <div className={`bg-white dark:bg-gray-800 rounded-lg shadow-sm border-2 p-8 ${
      highlighted ? 'border-brand-500 transform scale-105' : 'border-gray-200 dark:border-gray-700'
    }`}>
      {highlighted && (
        <div className="text-center mb-4">
          <span className="px-3 py-1 bg-brand-500 text-white text-sm font-semibold rounded-full">
            Most Popular
          </span>
        </div>
      )}
      <div className="text-center mb-6">
        <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
          {name}
        </h3>
        <div className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
          {price}<span className="text-lg text-gray-500 dark:text-gray-400">/mo</span>
        </div>
        <p className="text-gray-600 dark:text-gray-400">{description}</p>
      </div>
      <ul className="space-y-3 mb-8">
        {features.map((feature: string, idx: number) => (
          <li key={idx} className="flex items-center text-gray-700 dark:text-gray-300">
            <svg className="w-5 h-5 mr-2 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            {feature}
          </li>
        ))}
      </ul>
      <button className={`w-full py-3 rounded-lg font-semibold transition-colors ${
        highlighted
          ? 'bg-brand-500 text-white hover:bg-brand-600'
          : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white hover:bg-gray-200 dark:hover:bg-gray-600'
      }`}>
        {cta}
      </button>
    </div>
  );
}
