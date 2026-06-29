import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';
import ChatPanel from '../components/Chat/ChatPanel';
import { FileText, Download, Trash2, ChevronLeft, Calendar, File, AlertTriangle, CheckCircle } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

export default function DocumentDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [doc, setDoc] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('summary');

  useEffect(() => {
    const fetchDoc = async () => {
      try {
        const response = await api.get(`/documents/${id}`);
        setDoc(response.data);
      } catch (error) {
        console.error('Failed to fetch document', error);
      } finally {
        setLoading(false);
      }
    };
    fetchDoc();
  }, [id]);

  const handleDelete = async () => {
    if (window.confirm('Are you sure you want to delete this document?')) {
      try {
        await api.delete(`/documents/${id}`);
        navigate('/');
      } catch (error) {
        console.error('Failed to delete document', error);
      }
    }
  };

  const handleDownloadReport = async (format) => {
    try {
      const response = await api.post(`/reports/${id}`, { format }, {
        responseType: format === 'pdf' ? 'blob' : 'json'
      });
      
      if (format === 'pdf') {
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `report_${doc.filename}.pdf`);
        document.body.appendChild(link);
        link.click();
      } else {
        // Just show json
        console.log(response.data);
      }
    } catch (error) {
      console.error('Failed to download report', error);
    }
  };

  if (loading) {
    return <div className="flex justify-center p-20"><div className="animate-spin w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full"></div></div>;
  }

  if (!doc) {
    return <div className="p-8 text-center text-slate-500">Document not found</div>;
  }

  return (
    <div className="flex flex-col lg:flex-row h-full">
      {/* Left Content Area */}
      <div className="flex-1 overflow-y-auto flex flex-col">
        {/* Header */}
        <div className="bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 p-6">
          <button 
            onClick={() => navigate('/')} 
            className="flex items-center text-sm font-medium text-slate-500 hover:text-primary-600 mb-4 transition-colors"
          >
            <ChevronLeft size={16} className="mr-1" /> Back to Dashboard
          </button>
          
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-2xl font-bold text-slate-900 dark:text-white mb-2 flex items-center">
                <FileText className="mr-3 text-primary-500" size={28} />
                {doc.filename}
              </h1>
              <div className="flex items-center space-x-4 text-sm text-slate-500 dark:text-slate-400">
                <span className="flex items-center"><Calendar size={14} className="mr-1"/> {new Date(doc.upload_date).toLocaleDateString()}</span>
                <span className="flex items-center"><File size={14} className="mr-1"/> {doc.file_type}</span>
                <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${doc.status === 'ready' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'}`}>
                  {doc.status}
                </span>
              </div>
            </div>
            
            <div className="flex space-x-3">
              <button onClick={() => handleDownloadReport('pdf')} className="flex items-center px-4 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-sm font-medium text-slate-700 dark:text-slate-300 hover:bg-slate-50 transition-colors shadow-sm">
                <Download size={16} className="mr-2" /> Report
              </button>
              <button onClick={handleDelete} className="flex items-center px-4 py-2 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded-lg text-sm font-medium hover:bg-red-100 transition-colors">
                <Trash2 size={16} className="mr-2" /> Delete
              </button>
            </div>
          </div>
        </div>
        
        {/* Tabs */}
        <div className="bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 px-6">
          <nav className="flex space-x-6">
            {['summary', 'entities', 'text', 'anomalies'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`py-4 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === tab
                    ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                    : 'border-transparent text-slate-500 hover:text-slate-700 dark:hover:text-slate-300'
                }`}
              >
                {tab.charAt(0).toUpperCase() + tab.slice(1)}
              </button>
            ))}
          </nav>
        </div>

        {/* Tab Content */}
        <div className="p-6 flex-1">
          {activeTab === 'summary' && (
            <div className="glass-card p-6 prose prose-slate dark:prose-invert max-w-none">
              {doc.summary ? <ReactMarkdown>{doc.summary}</ReactMarkdown> : <p className="text-slate-500">No summary available.</p>}
            </div>
          )}
          
          {activeTab === 'entities' && (
            <div className="glass-card p-6">
              {doc.entities ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {Object.entries(doc.entities).map(([category, items]) => (
                    <div key={category} className="border border-slate-200 dark:border-slate-700 rounded-lg p-4 bg-slate-50/50 dark:bg-slate-900/50">
                      <h3 className="text-sm font-bold text-slate-900 dark:text-white uppercase mb-3 border-b border-slate-200 dark:border-slate-700 pb-2">
                        {category}
                      </h3>
                      <ul className="space-y-1">
                        {Array.isArray(items) ? items.map((item, i) => (
                          <li key={i} className="text-sm text-slate-700 dark:text-slate-300 flex items-start">
                            <span className="mr-2 text-primary-500">•</span> {item}
                          </li>
                        )) : <li className="text-sm text-slate-500">None</li>}
                      </ul>
                    </div>
                  ))}
                </div>
              ) : <p className="text-slate-500">No entities extracted.</p>}
            </div>
          )}
          
          {activeTab === 'text' && (
            <div className="glass-card p-6">
              <div className="bg-slate-50 dark:bg-slate-950 rounded-lg p-4 font-mono text-sm text-slate-700 dark:text-slate-300 whitespace-pre-wrap overflow-auto max-h-[600px]">
                {doc.extracted_text || 'No text extracted.'}
              </div>
            </div>
          )}
          
          {activeTab === 'anomalies' && (
            <div className="glass-card p-6">
              {doc.anomalies?.anomalies_found ? (
                <div className="space-y-4">
                  <div className="flex items-center p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                    <AlertTriangle className="text-yellow-600 mr-3" />
                    <p className="text-yellow-800 font-medium">Anomalies were detected in this document.</p>
                  </div>
                  {doc.anomalies.anomaly_list?.map((anomaly, i) => (
                    <div key={i} className="p-4 border border-slate-200 dark:border-slate-700 rounded-lg">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-bold text-slate-900 dark:text-white uppercase">{anomaly.type}</span>
                        <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                          anomaly.severity === 'high' ? 'bg-red-100 text-red-700' :
                          anomaly.severity === 'medium' ? 'bg-orange-100 text-orange-700' : 'bg-blue-100 text-blue-700'
                        }`}>
                          {anomaly.severity}
                        </span>
                      </div>
                      <p className="text-sm text-slate-600 dark:text-slate-400">{anomaly.description}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-8 text-center">
                  <CheckCircle className="mx-auto text-green-500 mb-3" size={48} />
                  <h3 className="text-lg font-medium text-slate-900 dark:text-white">All Clear</h3>
                  <p className="text-slate-500 dark:text-slate-400">No anomalies were detected in this document.</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Right Chat Panel */}
      <div className="w-full lg:w-[400px] h-[600px] lg:h-auto flex-shrink-0 border-t lg:border-t-0 lg:border-l border-slate-200 dark:border-slate-800">
        <ChatPanel documentId={doc.id} />
      </div>
    </div>
  );
}
