'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import Layout from '@/components/layout/Layout';

export default function NewDeploymentPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [isDeploying, setIsDeploying] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    agentType: 'conversation',
    resourceProfile: 'medium',
    capabilities: []
  });

  const handleChange = (field: string, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleCapabilityToggle = (capability: string) => {
    setFormData(prev => ({
      ...prev,
      capabilities: prev.capabilities.includes(capability)
        ? prev.capabilities.filter(c => c !== capability)
        : [...prev.capabilities, capability]
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsDeploying(true);

    try {
      // TODO: Integrate with backend API
      // const response = await fetch('/api/deployments', {
      //   method: 'POST',
      //   headers: { 'Content-Type': 'application/json' },
      //   body: JSON.stringify(formData)
      // });
      
      // Mock deployment for MVP
      await new Promise(resolve => setTimeout(resolve, 2000));
      router.push('/deployments');
    } catch (error) {
      console.error('Deployment failed:', error);
      setIsDeploying(false);
    }
  };

  const resourceProfiles = {
    light: {
      name: 'Light',
      cpu: '0.5 vCPU',
      memory: '1Gi RAM',
      storage: '5Gi Storage',
      price: '$8/mo',
      description: 'Perfect for simple chatbots and small tasks'
    },
    medium: {
      name: 'Medium',
      cpu: '1.0 vCPU',
      memory: '2Gi RAM',
      storage: '10Gi Storage',
      price: '$24/mo',
      description: 'Great for data analysis and moderate workloads'
    },
    heavy: {
      name: 'Heavy',
      cpu: '2.0 vCPU',
      memory: '4Gi RAM',
      storage: '20Gi Storage',
      price: '$79/mo',
      description: 'For intensive processing and large models'
    }
  };

  const agentTypes = [
    { value: 'conversation', label: 'Conversation', icon: '💬', description: 'Chatbots, assistants, Q&A' },
    { value: 'code_review', label: 'Code Review', icon: '🔍', description: 'Code analysis, PR reviews' },
    { value: 'data_processing', label: 'Data Processing', icon: '📊', description: 'ETL, data transformation' },
    { value: 'document_processing', label: 'Document Processing', icon: '📄', description: 'Summarization, extraction' },
    { value: 'automation', label: 'Automation', icon: '⚡', description: 'Workflows, task automation' }
  ];

  const capabilities = [
    'Web Browsing',
    'File Processing',
    'API Integration',
    'Database Access',
    'Image Generation',
    'Code Execution'
  ];

  return (
    <Layout>
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <Link
            href="/deployments"
            className="inline-flex items-center text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white mb-4"
          >
            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
            Back to Deployments
          </Link>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
            Deploy New Agent
          </h1>
          <p className="mt-2 text-gray-600 dark:text-gray-400">
            Create and deploy your AI agent in under 60 seconds
          </p>
        </div>

        {/* Progress Steps */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            {[1, 2, 3].map((s) => (
              <div key={s} className="flex items-center">
                <div className={`flex items-center justify-center w-10 h-10 rounded-full border-2 font-semibold ${
                  step >= s
                    ? 'border-brand-500 text-brand-500 bg-brand-50 dark:bg-brand-900/20'
                    : 'border-gray-300 dark:border-gray-700 text-gray-400'
                }`}>
                  {step > s ? '✓' : s}
                </div>
                {s < 3 && (
                  <div className={`w-full h-1 mx-4 ${
                    step > s ? 'bg-brand-500' : 'bg-gray-300 dark:bg-gray-700'
                  }`} />
                )}
              </div>
            ))}
          </div>
          <div className="flex justify-between mt-2 text-sm">
            <span className={step >= 1 ? 'text-brand-500 font-medium' : 'text-gray-500'}>
              Agent Details
            </span>
            <span className={step >= 2 ? 'text-brand-500 font-medium' : 'text-gray-500'}>
              Configuration
            </span>
            <span className={step >= 3 ? 'text-brand-500 font-medium' : 'text-gray-500'}
              Review
            </span>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit}>
          {/* Step 1: Agent Details */}
          {step === 1 && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">
                Agent Details
              </h2>

              {/* Name */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Agent Name *
                </label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => handleChange('name', e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-brand-500"
                  placeholder="e.g., Customer Support Bot"
                />
              </div>

              {/* Description */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Description (Optional)
                </label>
                <textarea
                  value={formData.description}
                  onChange={(e) => handleChange('description', e.target.value)}
                  rows={3}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-brand-500"
                  placeholder="Describe what your agent does..."
                />
              </div>

              {/* Agent Type */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                  Agent Type *
                </label>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {agentTypes.map((type) => (
                    <button
                      key={type.value}
                      type="button"
                      onClick={() => handleChange('agentType', type.value)}
                      className={`p-4 rounded-lg border-2 text-left transition-colors ${
                        formData.agentType === type.value
                          ? 'border-brand-500 bg-brand-50 dark:bg-brand-900/20'
                          : 'border-gray-300 dark:border-gray-700 hover:border-brand-500'
                      }`}
                    >
                      <div className="flex items-center mb-2">
                        <span className="text-2xl mr-2">{type.icon}</span>
                        <span className="font-medium text-gray-900 dark:text-white">
                          {type.label}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 dark:text-gray-400">
                        {type.description}
                      </p>
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex justify-end">
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  disabled={!formData.name}
                  className="px-6 py-3 bg-brand-500 text-white rounded-lg hover:bg-brand-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  Continue
                </button>
              </div>
            </div>
          )}

          {/* Step 2: Configuration */}
          {step === 2 && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">
                Configuration
              </h2>

              {/* Resource Profile */}
              <div className="mb-8">
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                  Resource Profile *
                </label>
                <div className="space-y-4">
                  {Object.entries(resourceProfiles).map(([key, profile]) => (
                    <button
                      key={key}
                      type="button"
                      onClick={() => handleChange('resourceProfile', key)}
                      className={`w-full p-4 rounded-lg border-2 text-left transition-colors ${
                        formData.resourceProfile === key
                          ? 'border-brand-500 bg-brand-50 dark:bg-brand-900/20'
                          : 'border-gray-300 dark:border-gray-700 hover:border-brand-500'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-semibold text-gray-900 dark:text-white">
                          {profile.name}
                        </span>
                        <span className="text-lg font-bold text-brand-500">
                          {profile.price}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
                        {profile.description}
                      </p>
                      <div className="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-500">
                        <span>🖥️ {profile.cpu}</span>
                        <span>💾 {profile.memory}</span>
                        <span>💿 {profile.storage}</span>
                      </div>
                    </button>
                  ))}
                </div>
              </div>

              {/* Capabilities */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                  Capabilities (Optional)
                </label>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                  {capabilities.map((capability) => (
                    <button
                      key={capability}
                      type="button"
                      onClick={() => handleCapabilityToggle(capability)}
                      className={`p-3 rounded-lg border-2 text-sm font-medium transition-colors ${
                        formData.capabilities.includes(capability)
                          ? 'border-brand-500 bg-brand-50 dark:bg-brand-900/20 text-brand-700 dark:text-brand-300'
                          : 'border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-brand-500'
                      }`}
                    >
                      {formData.capabilities.includes(capability) ? '✓ ' : ''}{capability}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex justify-between">
                <button
                  type="button"
                  onClick={() => setStep(1)}
                  className="px-6 py-3 border border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                >
                  Back
                </button>
                <button
                  type="button"
                  onClick={() => setStep(3)}
                  className="px-6 py-3 bg-brand-500 text-white rounded-lg hover:bg-brand-600 transition-colors"
                >
                  Continue
                </button>
              </div>
            </div>
          )}

          {/* Step 3: Review */}
          {step === 3 && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6">
                Review & Deploy
              </h2>

              {/* Summary */}
              <div className="space-y-6 mb-8">
                {/* Agent Details */}
                <div>
                  <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 uppercase mb-3">
                    Agent Details
                  </h3>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-600 dark:text-gray-400">Name</span>
                      <span className="text-gray-900 dark:text-white font-medium">
                        {formData.name}
                      </span>
                    </div>
                    {formData.description && (
                      <div className="flex justify-between">
                        <span className="text-gray-600 dark:text-gray-400">Description</span>
                        <span className="text-gray-900 dark:text-white font-medium">
                          {formData.description}
                        </span>
                      </div>
                    )}
                    <div className="flex justify-between">
                      <span className="text-gray-600 dark:text-gray-400">Type</span>
                      <span className="text-gray-900 dark:text-white font-medium capitalize">
                        {formData.agentType.replace('_', ' ')}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Resource Profile */}
                <div>
                  <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 uppercase mb-3">
                    Resources
                  </h3>
                  <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-4">
                    <div className="flex justify-between items-center mb-3">
                      <span className="text-gray-900 dark:text-white font-semibold">
                        {resourceProfiles[formData.resourceProfile as keyof typeof resourceProfiles].name}
                      </span>
                      <span className="text-xl font-bold text-brand-500">
                        {resourceProfiles[formData.resourceProfile as keyof typeof resourceProfiles].price}
                      </span>
                    </div>
                    <div className="grid grid-cols-3 gap-4 text-sm">
                      <div className="text-center">
                        <p className="text-gray-500 dark:text-gray-400">CPU</p>
                        <p className="text-gray-900 dark:text-white font-medium">
                          {resourceProfiles[formData.resourceProfile as keyof typeof resourceProfiles].cpu}
                        </p>
                      </div>
                      <div className="text-center">
                        <p className="text-gray-500 dark:text-gray-400">Memory</p>
                        <p className="text-gray-900 dark:text-white font-medium">
                          {resourceProfiles[formData.resourceProfile as keyof typeof resourceProfiles].memory}
                        </p>
                      </div>
                      <div className="text-center">
                        <p className="text-gray-500 dark:text-gray-400">Storage</p>
                        <p className="text-gray-900 dark:text-white font-medium">
                          {resourceProfiles[formData.resourceProfile as keyof typeof resourceProfiles].storage}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Capabilities */}
                {formData.capabilities.length > 0 && (
                  <div>
                    <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 uppercase mb-3">
                      Capabilities
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {formData.capabilities.map((cap) => (
                        <span
                          key={cap}
                          className="px-3 py-1 bg-brand-50 dark:bg-brand-900/20 text-brand-700 dark:text-brand-300 rounded-full text-sm"
                        >
                          {cap}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Estimated Cost */}
                <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
                  <div className="flex items-center mb-2">
                    <svg className="w-5 h-5 text-blue-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <span className="text-blue-800 dark:text-blue-200 font-semibold">
                      Estimated Monthly Cost
                    </span>
                  </div>
                  <p className="text-2xl font-bold text-blue-900 dark:text-blue-100">
                    {resourceProfiles[formData.resourceProfile as keyof typeof resourceProfiles].price}
                  </p>
                  <p className="text-sm text-blue-700 dark:text-blue-300 mt-1">
                    60-85% cheaper than AWS
                  </p>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex justify-between">
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  disabled={isDeploying}
                  className="px-6 py-3 border border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  Back
                </button>
                <button
                  type="submit"
                  disabled={isDeploying}
                  className="px-8 py-3 bg-brand-500 text-white rounded-lg hover:bg-brand-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
                >
                  {isDeploying ? (
                    <>
                      <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                      </svg>
                      Deploying...
                    </>
                  ) : (
                    <>
                      <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                      </svg>
                      Deploy Now
                    </>
                  )}
                </button>
              </div>
            </div>
          )}
        </form>
      </div>
    </Layout>
  );
}
