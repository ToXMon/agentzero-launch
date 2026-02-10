'use client';

import { useState, useEffect } from 'react';
import Layout from '@/components/layout/Layout';

export default function BillingPage() {
  const [billingData, setBillingData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // TODO: Fetch from API
    const mockBillingData = {
      current_month: {
        month: 'February 2026',
        total_cost: 76.50,
        cpu_cost: 45.20,
        memory_cost: 24.48,
        storage_cost: 6.82,
        deployments: 3,
        cpu_hours: 145.5,
        storage_used: 2.3
      },
      payment_method: {
        type: 'card',
        last_4: '4242',
        brand: 'Visa',
        expires: '12/27'
      },
      usage_history: [
        { month: 'January 2026', cost: 68.20, cpu_hours: 128.3 },
        { month: 'December 2025', cost: 54.10, cpu_hours: 102.4 },
        { month: 'November 2025', cost: 42.80, cpu_hours: 89.1 },
        { month: 'October 2025', cost: 38.50, cpu_hours: 76.8 },
        { month: 'September 2025', cost: 28.90, cpu_hours: 62.3 },
        { month: 'August 2025', cost: 24.00, cpu_hours: 48.5 },
      ],
      cost_comparison: {
        akash: 76.50,
        aws: 382.50,
        savings: 306.00,
        savings_percent: 80
      }
    };
    
    setBillingData(mockBillingData);
    setIsLoading(false);
  }, []);

  if (isLoading) {
    return (
      <Layout>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center py-12 text-gray-500 dark:text-gray-400">
            Loading billing information...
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
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
            Billing & Usage
          </h1>
          <p className="mt-2 text-gray-600 dark:text-gray-400">
            Monitor your costs and resource usage
          </p>
        </div>

        {/* Cost Comparison Card */}
        <div className="bg-gradient-to-r from-green-50 to-emerald-50 dark:from-green-900/20 dark:to-emerald-900/20 rounded-lg p-6 mb-8 border border-green-200 dark:border-green-800">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-green-800 dark:text-green-200 font-medium mb-1">
                💰 You're saving money on Akash!
              </p>
              <p className="text-2xl font-bold text-green-900 dark:text-green-100">
                ${billingData.cost_comparison.savings} saved this month
              </p>
              <p className="text-sm text-green-700 dark:text-green-300 mt-1">
                {billingData.cost_comparison.savings_percent}% cheaper than AWS
              </p>
            </div>
            <div className="text-right">
              <div className="space-y-2">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-green-700 dark:text-green-300">Akash</span>
                  <span className="font-bold text-green-900 dark:text-green-100">
                    ${billingData.cost_comparison.akash}
                  </span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-500 dark:text-gray-400 line-through">AWS</span>
                  <span className="font-bold text-gray-400 dark:text-gray-500 line-through">
                    ${billingData.cost_comparison.aws}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <p className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
              Current Month
            </p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white">
              ${billingData.current_month.total_cost.toFixed(2)}
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
              {billingData.current_month.month}
            </p>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <p className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
              CPU Hours Used
            </p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white">
              {billingData.current_month.cpu_hours}
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
              Across {billingData.current_month.deployments} deployments
            </p>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <p className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
              Storage Used
            </p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white">
              {billingData.current_month.storage_used}Gi
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
              Persistent storage
            </p>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <p className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
              Avg Cost/Deployment
            </p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white">
              ${(billingData.current_month.total_cost / billingData.current_month.deployments).toFixed(2)}
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
              Per active deployment
            </p>
          </div>
        </div>

        {/* Current Month Breakdown */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Cost Breakdown */}
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              Cost Breakdown
            </h2>
            <div className="space-y-4">
              <div className="flex items-center justify-between p-3 bg-brand-50 dark:bg-brand-900/20 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-purple-500 rounded-full" />
                  <div>
                    <p className="font-medium text-gray-900 dark:text-white">CPU</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Compute resources</p>
                  </div>
                </div>
                <p className="font-bold text-gray-900 dark:text-white">
                  ${billingData.current_month.cpu_cost.toFixed(2)}
                </p>
              </div>

              <div className="flex items-center justify-between p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-blue-500 rounded-full" />
                  <div>
                    <p className="font-medium text-gray-900 dark:text-white">Memory</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">RAM allocation</p>
                  </div>
                </div>
                <p className="font-bold text-gray-900 dark:text-white">
                  ${billingData.current_month.memory_cost.toFixed(2)}
                </p>
              </div>

              <div className="flex items-center justify-between p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-green-500 rounded-full" />
                  <div>
                    <p className="font-medium text-gray-900 dark:text-white">Storage</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Disk space</p>
                  </div>
                </div>
                <p className="font-bold text-gray-900 dark:text-white">
                  ${billingData.current_month.storage_cost.toFixed(2)}
                </p>
              </div>
            </div>
          </div>

          {/* Payment Method */}
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Payment Method
              </h2>
              <button className="text-sm text-brand-500 hover:text-brand-600 font-medium">
                Update
              </button>
            </div>
            <div className="flex items-center space-x-4 p-4 bg-gray-50 dark:bg-gray-900 rounded-lg">
              <div className="w-12 h-8 bg-gradient-to-r from-blue-600 to-blue-400 rounded flex items-center justify-center">
                <span className="text-white text-xs font-bold">VISA</span>
              </div>
              <div>
                <p className="font-medium text-gray-900 dark:text-white">
                  Visa ending in {billingData.payment_method.last_4}
                </p>
                <p className="text-sm text-gray-500 dark:text-gray-400">
                  Expires {billingData.payment_method.expires}
                </p>
              </div>
            </div>

            <div className="mt-6 space-y-3">
              <button className="w-full py-2 border border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors text-sm">
                Download Invoice
              </button>
              <button className="w-full py-2 border border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors text-sm">
                View All Invoices
              </button>
            </div>
          </div>
        </div>

        {/* Usage History */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="p-6 border-b border-gray-200 dark:border-gray-700">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
              Usage History
            </h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 dark:bg-gray-900">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Month
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Cost
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    CPU Hours
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                {billingData.usage_history.map((item: any, idx: number) => (
                  <tr key={idx} className="hover:bg-gray-50 dark:hover:bg-gray-700/30">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 dark:text-white">
                      {item.month}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 dark:text-gray-300">
                      ${item.cost.toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 dark:text-gray-300">
                      {item.cpu_hours}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <button className="text-brand-500 hover:text-brand-600 font-medium">
                        View Invoice
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </Layout>
  );
}
