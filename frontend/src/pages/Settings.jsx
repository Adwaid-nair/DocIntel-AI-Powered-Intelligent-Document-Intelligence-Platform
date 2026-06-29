import React from 'react';
import { Settings as SettingsIcon, User, Bell, Shield, Database } from 'lucide-react';

export default function Settings() {
  const sections = [
    {
      title: 'Profile Settings',
      icon: User,
      description: 'Manage your account details and preferences.',
      content: 'Profile settings will be available in the next release.'
    },
    {
      title: 'Notifications',
      icon: Bell,
      description: 'Configure how you want to be alerted about your documents.',
      content: 'Notification preferences will be available soon.'
    },
    {
      title: 'Security',
      icon: Shield,
      description: 'Update your password and security settings.',
      content: 'Security settings are currently managed by your organization.'
    },
    {
      title: 'Data & Storage',
      icon: Database,
      description: 'Manage your data retention and storage limits.',
      content: 'You are currently on the Standard Plan.'
    }
  ];

  return (
    <div className="p-4 md:p-8 max-w-6xl mx-auto space-y-6 md:space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2 flex items-center">
          <SettingsIcon className="mr-3 text-primary-500" size={32} />
          Settings
        </h1>
        <p className="text-slate-500 dark:text-slate-400">Manage your account and application preferences.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {sections.map((section, idx) => (
          <div key={idx} className="glass-card p-6">
            <div className="flex items-center mb-4">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400 rounded-lg mr-4">
                <section.icon size={24} />
              </div>
              <div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white">{section.title}</h3>
                <p className="text-sm text-slate-500 dark:text-slate-400">{section.description}</p>
              </div>
            </div>
            <div className="bg-slate-50 dark:bg-slate-900/50 p-4 rounded-lg text-slate-600 dark:text-slate-400 text-sm">
              {section.content}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
