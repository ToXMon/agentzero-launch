'use client';

import { useState, useEffect } from 'react';
import { useRouter, useParams } from 'next/navigation';
import Link from 'next/link';
import Layout from '@/components/layout/Layout';

export default function DeploymentDetailPage() {
  const router = useRouter();
  const params = useParams();
  const [deployment, setDeployment] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isActioning, setIsActioning] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');
  const [logs, setLogs] = useState<string[]>([]);

  useEffect(() => {
    // TODO: Fetch from API
    const mockDeployment = {
      id: params.id,
      name: 'Customer Support Bot',
      description: 'AI-powered customer service agent for handling customer queries',
      agent_type: 'conversation',
      status: 'running',
      stage: 'running',
      cpu_units: 500,
      memory_mib: 1024,
      storage_mib: 5120,
      monthly_cost_usd: 24,
      endpoint_url: 'https://agent1.akash.network',
      created_at: '2026-02-09T10:00:00Z',
      updated_at: '2026-02-09T16:45:00Z',
      uptime: '99.5%',
      cpu_hours: 45.2,
      provider: {
        id: 'prov-123',
        name: 'Cloud9 Solutions',
        region: 'us-east-1',
        cpu_price_per_cpu_hour: 5.5,
        memory_price_per_gib_month: 1.2
      },
      capabilities: ['Web Browsing', 'API Integration'],
      config: {
        image: 'ghcr.io/agentzero/conversation-agent:latest',
        env_vars: {
          'MODEL_NAME': 'claude-3-opus',
          'MAX_TOKENS': '4096',
          'TEMPERATURE': '0.7'
        }
      }
    };
    
    setDeployment(mockDeployment);
    
    // Mock logs
    const mockLogs = [
      `[${new Date().toISOString()}] INFO: Deployment initialized`,
      `[${new Date(Date.now() - 30000).toISOString()}] INFO: Container started successfully`,
      `[${new Date(Date.now() - 60000).toISOString()}] INFO: Agent loaded and ready`,
      `[${new Date(Date.now() - 90000).toISOString()}] INFO: Health check passed`,
      `[${new Date(Date.now() - 120000).toISOString()}] INFO: API server listening on port 8000`
    ];
    setLogs(mockLogs);
    
    setIsLoading(false);
  }, [params.id]);

  const handleAction = async (action: string) => {
    setIsActioning(true);
    try {
      // TODO: Call API
      await new Promise(resolve => setTimeout(resolve, 1000));
      // Refresh deployment data
    } catch (error) {
      console.error(`${action} failed:`, error);
    } finally {
      setIsActioning(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running': return 'bg-green-500';
      case 'stopped': return 'bg-gray-500';
      case 'deploying': return 'bg-yellow-500';
      case 'error': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  if (isLoading) {
    return (
      <Layout>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center py-12 text-gray-500 dark:text-gray-400">
            Loading deployment...
          </div>
        </div>
      </Layout>
    );
  }

  if (!deployment) {
    return (
      <Layout>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center py-12">
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
              Deployment Not Found
            </h1>
            <Link
              href="/deployments"
              className="text-brand-500 hover:text-brand-600"
            >
              Back to Deployments
            </Link>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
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
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className={`w-4 h-4 rounded-full ${getStatusColor(deployment.status)}`} />
              <div>
                <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                  {deployment.name}
                </h1>
                <p className="text-sm text-gray-500 dark:text-gray-400 capitalize">
                  {deployment.status} • Created {new Date(deployment.created_at).toLocaleDateString()}
                </p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              {deployment.status === 'running' && (
                <button
                  onClick={() => handleAction('stop')}
                  disabled={isActioning}
                  className="px-4 py-2 border border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  Stop
                </button>
              )}
              {deployment.status === 'stopped' && (
                <button
                  onClick={() => handleAction('start')}
                  disabled={isActioning}
                  className="px-4 py-2 bg-brand-500 text-white rounded-lg hover:bg-brand-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  Start
                </button>
              )}
              <button
                onClick={() => handleAction('restart')}
                disabled={isActioning || deployment.status !== 'running'}
                className="px-4 py-2 border border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Restart
              </button>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="mb-6 border-b border-gray-200 dark:border-gray-700">
          <nav className="flex space-x-8">
            {['overview', 'configuration', 'logs', 'metrics'].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === tab
                    ? 'border-brand-500 text-brand-500'
                    : 'border-transparent text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300'
                }`}
              >
                {tab.charAt(0).toUpperCase() + tab.slice(1)}
              </button>
            ))}
          </nav>
        </div>

        {/* Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Content */}
          <div className="lg:col-span-2">
            {/* Overview Tab */}
            {activeTab === 'overview' && (
              <div className="space-y-6">
                {/* Description */}
                <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                  <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                    Description
                  </h2>
                  <p className="text-gray-600 dark:text-gray-400">
                    {deployment.description || 'No description provided.'}
                  </p>
                </div>

                {/* Endpoint */}
                {deployment.endpoint_url && (
                  <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                      Endpoint
                    </h2>
                    <div className="flex items-center space-x-2">
                      <code className="flex-1 px-3 py-2 bg-gray-100 dark:bg-gray-900 rounded-lg text-sm text-gray-800 dark:text-gray-200">
                        {deployment.endpoint_url}
                      </code>
                      <button
                        onClick={() => navigator.clipboard.writeText(deployment.endpoint_url)}
                        className="px-3 py-2 bg-gray-100 dark:bg-gray-900 text-gray-600 dark:text-gray-400 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
                        title="Copy to clipboard"
                      >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                        </svg>
                      </button>
                      <a
                        href={deployment.endpoint_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="px-3 py-2 bg-brand-500 text-white rounded-lg hover:bg-brand-600 transition-colors"
                        title="Open in new tab"
                      >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                        </svg>
                      </a>
                    </div>
                  </div>
                )}

                {/* Capabilities */}
                <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                  <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                    Capabilities
                  </h2>
                  {deployment.capabilities && deployment.capabilities.length > 0 ? (
                    <div className="flex flex-wrap gap-2">
                      {deployment.capabilities.map((cap: string, idx: number) => (
                        <span
                          key={idx}
                          className="px-3 py-1 bg-brand-50 dark:bg-brand-900/20 text-brand-700 dark:text-brand-300 rounded-full text-sm"
                        >
                          {cap}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-500 dark:text-gray-400 text-sm">
                      No capabilities configured
                    </p>
                  )}
                </div>
              </div>
            )}

            {/* Configuration Tab */}
            {activeTab === 'configuration' && (
              <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  Configuration
                </h2>
                <div className="space-y-4">
                  {/* Image */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Container Image
                    </label>
                    <code className="block px-3 py-2 bg-gray-100 dark:bg-gray-900 rounded-lg text-sm text-gray-800 dark:text-gray-200">
                      {deployment.config?.image || 'N/A'}
                    </code>
                  </div>

                  {/* Environment Variables */}
                  {deployment.config?.env_vars && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Environment Variables
                      </label>
                      <div className="bg-gray-100 dark:bg-gray-900 rounded-lg p-4">
                        {Object.entries(deployment.config.env_vars).map(([key, value]) => (
                          <div key={key} className="flex justify-between py-2 border-b border-gray-200 dark:border-gray-800 last:border-0">
                            <span className="text-sm text-gray-600 dark:text-gray-400">{key}</span>
                            <span className="text-sm text-gray-800 dark:text-gray-200 font-mono">{String(value)}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Logs Tab */}
            {activeTab === 'logs' && (
              <div className="bg-gray-900 dark:bg-gray-950 rounded-lg p-6 border border-gray-700">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-lg font-semibold text-white">Logs</h2>
                  <button
                    onClick={() => setLogs([...logs, `[${new Date().toISOString()}] INFO: Refreshed logs`])}
                    className="px-3 py-1 text-sm text-gray-300 hover:text-white border border-gray-700 rounded-lg hover:bg-gray-800 transition-colors"
                  >
                    Refresh
                  </button>
                </div>
                <div className="h-96 overflow-y-auto font-mono text-sm">
                  {logs.map((log, idx) => (
                    <div key={idx} className="text-gray-300 py-1 border-b border-gray-800 last:border-0">
                      {log}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Metrics Tab */}
            {activeTab === 'metrics' && (
              <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  Metrics
                </h2>
                <div className="text-center py-8 text-gray-500 dark:text-gray-400">
                  <svg className="w-12 h-12 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  <p>Metrics coming soon</p>
                </div>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Stats Card */}
            <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                Deployment Stats
              </h3>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 dark:text-gray-400 text-sm">Status</span>
                  <div className="flex items-center space-x-2">
                    <div className={`w-2 h-2 rounded-full ${getStatusColor(deployment.status)}`} />
                    <span className="text-sm font-medium text-gray-900 dark:text-white capitalize">
                      {deployment.status}
                    </span>
                  </div>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 dark:text-gray-400 text-sm">Uptime</span>
                  <span className="text-sm font-medium text-green-600 dark:text-green-400">
                    {deployment.uptime}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 dark:text-gray-400 text-sm">CPU Hours</span>
                  <span className="text-sm font-medium text-gray-900 dark:text-white">
                    {deployment.cpu_hours}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 dark:text-gray-400 text-sm">Monthly Cost</span>
                  <span className="text-sm font-bold text-brand-500">
                    ${deployment.monthly_cost_usd}
                  </span>
                </div>
              </div>
            </div>

            {/* Resources Card */}
            <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                Resources
              </h3>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 dark:text-gray-400 text-sm">CPU</span>
                  <span className="text-sm font-medium text-gray-900 dark:text-white">
                    {deployment.cpu_units / 1000} vCPU
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 dark:text-gray-400 text-sm">Memory</span>
                  <span className="text-sm font-medium text-gray-900 dark:text-white">
                    {deployment.memory_mib / 1024}Gi
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600 dark:text-gray-400 text-sm">Storage</span>
                  <span className="text-sm font-medium text-gray-900 dark:text-white">
                    {deployment.storage_mib / 1024}Gi
                  </span>
                </div>
              </div>
            </div>

            {/* Provider Card */}
            <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                Provider
              </h3>
              <div className="space-y-3">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Name</p>
                  <p className="font-medium text-gray-900 dark:text-white">
                    {deployment.provider?.name || 'Unknown'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Region</p>
                  <p className="text-sm text-gray-900 dark:text-white">
                    {deployment.provider?.region || 'Unknown'}
                  </p>
                </div>
                {deployment.provider?.cpu_price_per_cpu_hour && (
                  <div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">CPU Price</p>
                    <p className="text-sm text-gray-900 dark:text-white">
                      ${deployment.provider.cpu_price_per_cpu_hour}/CPU/hr
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
