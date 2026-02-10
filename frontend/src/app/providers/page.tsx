'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/layout/Layout';

export default function ProvidersPage() {
  const [providers, setProviders] = useState<any[]>([]);
  const [filter, setFilter] = useState('all');
  const [sortBy, setSortBy] = useState('score');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // TODO: Fetch from API
    const mockProviders = [
      {
        id: 'prov-1',
        name: 'Cloud9 Solutions',
        description: 'High-performance cloud infrastructure for AI workloads',
        region: 'us-east-1',
        cpu_price_per_cpu_hour: 5.5,
        memory_price_per_gib_month: 1.2,
        storage_price_per_gib_month: 0.05,
        active_deployments: 42,
        score: 92,
        uptime: '99.9%',
        features: ['GPU Support', 'NVMe Storage', 'DDoS Protection']
      },
      {
        id: 'prov-2',
        name: 'Akash Prime',
        description: 'Decentralized cloud with competitive pricing',
        region: 'eu-west-1',
        cpu_price_per_cpu_hour: 4.8,
        memory_price_per_gib_month: 0.9,
        storage_price_per_gib_month: 0.04,
        active_deployments: 128,
        score: 95,
        uptime: '99.95%',
        features: ['Decentralized', 'Auto-scaling', 'Global CDN']
      },
      {
        id: 'prov-3',
        name: 'Titan Compute',
        description: 'Enterprise-grade computing power',
        region: 'us-west-2',
        cpu_price_per_cpu_hour: 6.2,
        memory_price_per_gib_month: 1.5,
        storage_price_per_gib_month: 0.06,
        active_deployments: 89,
        score: 88,
        uptime: '99.8%',
        features: ['GPU Clusters', 'Custom Hardware', '24/7 Support']
      },
      {
        id: 'prov-4',
        name: 'Nebula Cloud',
        description: 'Lightning-fast edge computing',
        region: 'ap-southeast-1',
        cpu_price_per_cpu_hour: 5.0,
        memory_price_per_gib_month: 1.0,
        storage_price_per_gib_month: 0.045,
        active_deployments: 67,
        score: 90,
        uptime: '99.85%',
        features: ['Edge Locations', 'Low Latency', 'Serverless']
      }
    ];
    
    setProviders(mockProviders);
    setIsLoading(false);
  }, []);

  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-500';
    if (score >= 80) return 'text-yellow-500';
    return 'text-red-500';
  };

  const filteredProviders = filter === 'all' 
    ? providers 
    : providers.filter(p => p.region === filter);

  const sortedProviders = [...filteredProviders].sort((a, b) => {
    switch (sortBy) {
      case 'score': return b.score - a.score;
      case 'price': return a.cpu_price_per_cpu_hour - b.cpu_price_per_cpu_hour;
      case 'deployments': return b.active_deployments - a.active_deployments;
      default: return 0;
    }
  });

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
            Providers
          </h1>
          <p className="mt-2 text-gray-600 dark:text-gray-400">
            Browse and select cloud providers for your deployments
          </p>
        </div>

        {/* Filters and Sort */}
        <div className="mb-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-4">
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
              Region:
            </span>
            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => setFilter('all')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  filter === 'all'
                    ? 'bg-brand-500 text-white'
                    : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                All
              </button>
              <button
                onClick={() => setFilter('us-east-1')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  filter === 'us-east-1'
                    ? 'bg-brand-500 text-white'
                    : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                US East
              </button>
              <button
                onClick={() => setFilter('eu-west-1')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  filter === 'eu-west-1'
                    ? 'bg-brand-500 text-white'
                    : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                EU West
              </button>
              <button
                onClick={() => setFilter('us-west-2')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  filter === 'us-west-2'
                    ? 'bg-brand-500 text-white'
                    : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                US West
              </button>
              <button
                onClick={() => setFilter('ap-southeast-1')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  filter === 'ap-southeast-1'
                    ? 'bg-brand-500 text-white'
                    : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                Asia Pacific
              </button>
            </div>
          </div>

          <div className="flex items-center space-x-2">
            <label className="text-sm font-medium text-gray-700 dark:text-gray-300">
              Sort by:
            </label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="px-3 py-1.5 border border-gray-300 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            >
              <option value="score">Score</option>
              <option value="price">Price (CPU)</option>
              <option value="deployments">Active Deployments</option>
            </select>
          </div>
        </div>

        {/* Providers Grid */}
        {isLoading ? (
          <div className="text-center py-12 text-gray-500 dark:text-gray-400">
            Loading providers...
          </div>
        ) : sortedProviders.length === 0 ? (
          <div className="text-center py-12 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <p className="text-gray-600 dark:text-gray-400">No providers found</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {sortedProviders.map((provider) => (
              <div
                key={provider.id}
                className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6 hover:shadow-md transition-shadow"
              >
                {/* Header */}
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-1">
                      {provider.name}
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                      {provider.region}
                    </p>
                  </div>
                  <div className={`text-3xl font-bold ${getScoreColor(provider.score)}`}>
                    {provider.score}
                  </div>
                </div>

                {/* Description */}
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-4 line-clamp-2">
                  {provider.description}
                </p>

                {/* Features */}
                <div className="mb-4 flex flex-wrap gap-2">
                  {provider.features.map((feature: string, idx: number) => (
                    <span
                      key={idx}
                      className="px-2 py-1 bg-brand-50 dark:bg-brand-900/20 text-brand-700 dark:text-brand-300 rounded text-xs"
                    >
                      {feature}
                    </span>
                  ))}
                </div>

                {/* Pricing */}
                <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 mb-4">
                  <div className="grid grid-cols-3 gap-4 text-center">
                    <div>
                      <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">CPU/hr</p>
                      <p className="text-lg font-bold text-gray-900 dark:text-white">
                        ${provider.cpu_price_per_cpu_hour}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">RAM/mo</p>
                      <p className="text-lg font-bold text-gray-900 dark:text-white">
                        ${provider.memory_price_per_gib_month}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Storage/mo</p>
                      <p className="text-lg font-bold text-gray-900 dark:text-white">
                        ${provider.storage_price_per_gib_month}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Stats */}
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500 dark:text-gray-400">Deployments</span>
                    <span className="font-medium text-gray-900 dark:text-white">
                      {provider.active_deployments}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500 dark:text-gray-400">Uptime</span>
                    <span className="font-medium text-green-600 dark:text-green-400">
                      {provider.uptime}
                    </span>
                  </div>
                </div>

                {/* Select Button */}
                <button className="w-full py-2 bg-brand-500 text-white rounded-lg hover:bg-brand-600 transition-colors">
                  Select Provider
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
}
