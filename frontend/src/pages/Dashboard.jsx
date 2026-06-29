import React, { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import DropZone from '../components/Upload/DropZone';
import api from '../services/api';
import { FileText, Clock, FileWarning, CheckCircle, RefreshCw, Trash2, SearchX } from 'lucide-react';

export default function Dashboard() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q') || '';

  const fetchDocuments = async () => {
    try {
      const response = await api.get('/documents/');
      setDocuments(response.data);
    } catch (error) {
      console.error('Failed to fetch documents', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (docId) => {
    if (!window.confirm("Are you sure you want to delete this document?")) return;
    try {
      await api.delete(`/documents/${docId}`);
      fetchDocuments();
    } catch (error) {
      console.error('Failed to delete document', error);
      alert('Failed to delete document');
    }
  };

  useEffect(() => {
    fetchDocuments();
    // Poll every 10 seconds for updates on processing documents
    const interval = setInterval(() => {
      fetchDocuments();
    }, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleUploadSuccess = () => {
    fetchDocuments();
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'ready':
        return <CheckCircle className="text-green-500" size={16} />;
      case 'processing':
        return <RefreshCw className="text-blue-500 animate-spin" size={16} />;
      case 'error':
        return <FileWarning className="text-red-500" size={16} />;
      default:
        return <Clock className="text-slate-500" size={16} />;
    }
  };

  const stats = [
    { label: 'Total Documents', value: documents.length },
    { label: 'Processing', value: documents.filter(d => d.status === 'processing').length },
    { label: 'Ready', value: documents.filter(d => d.status === 'ready').length }
  ];

  return (
    <div className="p-4 md:p-8 max-w-6xl mx-auto space-y-6 md:space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">Dashboard</h1>
        <p className="text-slate-500 dark:text-slate-400">Upload and manage your intelligent documents.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {stats.map((stat, i) => (
          <div key={i} className="glass-card p-6">
            <h3 className="text-slate-500 dark:text-slate-400 text-sm font-medium mb-1">{stat.label}</h3>
            <p className="text-3xl font-bold text-slate-900 dark:text-white">{stat.value}</p>
          </div>
        ))}
      </div>

      <div className="glass-card p-1">
        <DropZone onUploadSuccess={handleUploadSuccess} />
      </div>

      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-slate-800 dark:text-white">Recent Documents</h2>
          <button onClick={fetchDocuments} className="text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center">
            <RefreshCw size={14} className="mr-1" /> Refresh
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center p-12">
            <div className="animate-spin w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full"></div>
          </div>
        ) : documents.length === 0 ? (
          <div className="glass-card p-12 text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-slate-100 dark:bg-slate-800 mb-4 text-slate-400">
              <FileText size={24} />
            </div>
            <h3 className="text-lg font-medium text-slate-900 dark:text-white mb-1">No documents yet</h3>
            <p className="text-slate-500 dark:text-slate-400">Upload your first document above to get started.</p>
          </div>
        ) : (
          <div className="glass-card overflow-x-auto">
            <table className="w-full text-left border-collapse min-w-[600px]">
              <thead>
                <tr className="bg-slate-50 dark:bg-slate-900/50 border-b border-slate-200 dark:border-slate-800 text-slate-500 dark:text-slate-400 text-sm">
                  <th className="px-6 py-4 font-medium">Document Name</th>
                  <th className="px-6 py-4 font-medium">Date Uploaded</th>
                  <th className="px-6 py-4 font-medium">Status</th>
                  <th className="px-6 py-4 font-medium text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                {documents.filter(doc => doc.filename.toLowerCase().includes(query.toLowerCase())).length === 0 ? (
                  <tr>
                    <td colSpan="4" className="px-6 py-8 text-center text-slate-500">
                      No documents found matching "{query}"
                    </td>
                  </tr>
                ) : documents.filter(doc => doc.filename.toLowerCase().includes(query.toLowerCase())).map((doc) => (
                  <tr key={doc.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors">
                    <td className="px-6 py-4">
                      <div className="flex items-center">
                        <FileText className="text-slate-400 mr-3" size={20} />
                        <span className="font-medium text-slate-900 dark:text-white">{doc.filename}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-slate-500 dark:text-slate-400 text-sm">
                      {new Date(doc.upload_date).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center space-x-2">
                        {getStatusIcon(doc.status)}
                        <span className="capitalize text-sm font-medium text-slate-700 dark:text-slate-300">{doc.status}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center justify-end space-x-4">
                        {doc.status === 'ready' ? (
                          <Link to={`/document/${doc.id}`} className="text-primary-600 hover:text-primary-700 font-medium text-sm">
                            View Details
                          </Link>
                        ) : doc.status === 'error' ? (
                          <span className="text-red-400 text-sm">Failed</span>
                        ) : (
                          <span className="text-slate-400 text-sm">Processing...</span>
                        )}
                        
                        <button 
                          onClick={() => handleDelete(doc.id)} 
                          className="text-slate-400 hover:text-red-500 transition-colors"
                          title="Delete Document"
                        >
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
