'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import Layout from '@/components/layout/Layout';

export default function DeploymentsPage() {
  const [deployments, setDeployments] = useState<any[]>([]);
  const [filter, setFilter] = useState('all');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // TODO: Fetch from API
    const mockDeployments = [
      {
        id: '1',
        name: 'Customer Support Bot',
        description: 'AI-powered customer service agent',
        agent_type: 'conversation',
        status: 'running',
        stage: 'running',
        cpu_units: 500,
        memory_mib: 1024,
        storage_mib: 5120,
        monthly_cost_usd: 24,
        endpoint_url: 'https://agent1.akash.network',
        created_at: '2026-02-09T10:00:00Z',
        uptime: '99.5%',
        cpu_hours: 45.2
      },
      {
        id: '2',
        name: 'Data Analysis Agent',
        description: 'Process and analyze large datasets',
        agent_type: 'data_processing',
        status: 'running',
        stage: 'running',
        cpu_units: 1000,
        memory_mib: 2048,
        storage_mib: 10240,
        monthly_cost_usd: 24,
        endpoint_url: 'https://agent2.akash.network',
        created_at: '2026-02-08T14:30:00Z',
        uptime: '98.8%',
        cpu_hours: 67.8
      },
      {
        id: '3',
        name: 'Code Reviewer',
        description: 'Automated code review and suggestions',
        agent_type: 'code_review',
        status: 'stopped',
        stage: 'stopped',
        cpu_units: 500,
        memory_mib: 1024,
        storage_mib: 5120,
        monthly_cost_usd: 8,
        endpoint_url: null,
        created_at: '2026-02-07T09:15:00Z',
        uptime: 'N/A',
        cpu_hours: 32.4
      },
      {
        id: '4',
        name: 'Document Summarizer',
        description: 'Summarize long documents quickly',
        agent_type: 'document_processing',
        status: 'deploying',
        stage: 'deploying',
        cpu_units: 1000,
        memory_mib: 2048,
        storage_mib: 10240,
        monthly_cost_usd: 24,
        endpoint_url: null,
        created_at: '2026-02-09T16:45:00Z',
        uptime: 'N/A',
        cpu_hours: 0
      }
    ];
    
    setDeployments(mockDeployments);
    setIsLoading(false);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running': return 'bg-green-500';
      case 'stopped': return 'bg-gray-500';
      case 'deploying': return 'bg-yellow-500';
      case 'error': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'running': return 'Running';
      case 'stopped': return 'Stopped';
      case 'deploying': return 'Deploying';
      case 'error': return 'Error';
      default: return 'Unknown';
    }
  };

  const filteredDeployments = filter === 'all' 
    ? deployments 
    : deployments.filter(d => d.status === filter);

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                Deployments
              </h1>
              <p className="mt-2 text-gray-600 dark:text-gray-400">
                Manage your AI agent deployments on Akash Network
              </p>
            </div>
            <Link
              href="/deployments/new"
              className="inline-flex items-center px-4 py-2 bg-brand-500 text-white rounded-lg hover:bg-brand-600 transition-colors"
            >
              <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              New Deployment
            </Link>
          </div>
        </div>

        {/* Filters */}
        <div className="mb-6 flex items-center space-x-4">
          <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
            Filter:
          </span>
          <div className="flex space-x-2">
            <button
              onClick={() => setFilter('all')}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                filter === 'all'
                  ? 'bg-brand-500 text-white'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
              }`}
            >
              All ({deployments.length})
            </button>
            <button
              onClick={() => setFilter('running')}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                filter === 'running'
                  ? 'bg-green-500 text-white'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
              }`}
            >
              Running ({deployments.filter(d => d.status === 'running').length})
            </button>
            <button
              onClick={() => setFilter('stopped')}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                filter === 'stopped'
                  ? 'bg-gray-500 text-white'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
              }`}
            >
              Stopped ({deployments.filter(d => d.status === 'stopped').length})
            </button>
          </div>
        </div>

        {/* Deployments Grid */}
        {isLoading ? (
          <div className="text-center py-12 text-gray-500 dark:text-gray-400">
            Loading deployments...
          </div>
        ) : filteredDeployments.length === 0 ? (
          <div className="text-center py-12 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <svg className="w-12 h-12 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
            </svg>
            <p className="text-gray-600 dark:text-gray-400">No deployments found</p>
            <Link
              href="/deployments/new"
              className="inline-block mt-4 px-4 py-2 bg-brand-500 text-white rounded-lg hover:bg-brand-600 transition-colors"
            >
              Create your first deployment
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredDeployments.map((deployment) => (
              <Link
                key={deployment.id}
                href={`/deployments/${deployment.id}`}
                className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 hover:shadow-md transition-shadow p-6"
              >
                {/* Header */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div className={`w-3 h-3 rounded-full ${getStatusColor(deployment.status)}`} />
                    <div>
                      <h3 className="font-semibold text-gray-900 dark:text-white">
                        {deployment.name}
                      </h3>
                      <p className="text-xs text-gray-500 dark:text-gray-400 capitalize">
                        {getStatusText(deployment.status)}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Description */}
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-4 line-clamp-2">
                  {deployment.description}
                </p>

                {/* Specs */}
                <div className="space-y-2 mb-4">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500 dark:text-gray-400">CPU</span>
                    <span className="text-gray-900 dark:text-white">{deployment.cpu_units / 1000} vCPU</span>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500 dark:text-gray-400">Memory</span>
                    <span className="text-gray-900 dark:text-white">{deployment.memory_mib / 1024}Gi</span>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500 dark:text-gray-400">Storage</span>
                    <span className="text-gray-900 dark:text-white">{deployment.storage_mib / 1024}Gi</span>
                  </div>
                </div>

                {/* Stats */}
                <div className="pt-4 border-t border-gray-200 dark:border-gray-700 space-y-2">
                  {deployment.status === 'running' && (
                    <>
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-gray-500 dark:text-gray-400">Uptime</span>
                        <span className="text-green-600 dark:text-green-400">{deployment.uptime}</span>
                      </div>
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-gray-500 dark:text-gray-400">CPU Hours</span>
                        <span className="text-gray-900 dark:text-white">{deployment.cpu_hours}</span>
                      </div>
                    </>
                  )}
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500 dark:text-gray-400">Monthly Cost</span>
                    <span className="text-gray-900 dark:text-white font-medium">
                      ${deployment.monthly_cost_usd}
                    </span>
                  </div>
                </div>

                {/* Endpoint */}
                {deployment.endpoint_url && (
                  <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                    <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Endpoint</p>
                    <p className="text-xs text-brand-500 dark:text-brand-400 truncate">
                      {deployment.endpoint_url}
                    </p>
                  </div>
                )}
              </Link>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
}
