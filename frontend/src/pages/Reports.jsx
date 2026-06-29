import React, { useState, useEffect } from 'react';
import api from '../services/api';
import { FileText, Download, FileWarning } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function Reports() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDocuments = async () => {
      try {
        const response = await api.get('/documents/');
        setDocuments(response.data.filter(d => d.status === 'ready'));
      } catch (error) {
        console.error('Failed to fetch documents', error);
      } finally {
        setLoading(false);
      }
    };
    fetchDocuments();
  }, []);

  const handleDownloadReport = async (id, filename) => {
    try {
      const response = await api.post(`/reports/${id}`, { format: 'pdf' }, {
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `report_${filename}.pdf`);
      document.body.appendChild(link);
      link.click();
    } catch (error) {
      console.error('Failed to download report', error);
    }
  };

  return (
    <div className="p-8 max-w-6xl mx-auto space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">Reports Studio</h1>
        <p className="text-slate-500 dark:text-slate-400">Generate comprehensive PDF reports for any processed document.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {loading ? (
          <div className="col-span-full flex justify-center py-20">
            <div className="animate-spin w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full"></div>
          </div>
        ) : documents.length === 0 ? (
          <div className="col-span-full glass-card p-12 text-center">
            <h3 className="text-lg font-medium text-slate-900 dark:text-white mb-1">No documents available</h3>
            <p className="text-slate-500 dark:text-slate-400">Upload documents in the Dashboard to generate reports.</p>
          </div>
        ) : (
          documents.map((doc) => (
            <div key={doc.id} className="glass-card p-6 flex flex-col h-full group hover:shadow-2xl hover:-translate-y-1 transition-all duration-300">
              <div className="flex items-start justify-between mb-4">
                <div className="p-3 bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400 rounded-xl">
                  <FileText size={24} />
                </div>
                {doc.anomalies?.anomalies_found && (
                  <div className="px-2 py-1 bg-red-100 text-red-600 rounded text-xs font-bold flex items-center" title="Anomalies detected">
                    <FileWarning size={12} className="mr-1" /> Flagged
                  </div>
                )}
              </div>
              
              <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-1 line-clamp-1" title={doc.filename}>{doc.filename}</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">{new Date(doc.upload_date).toLocaleDateString()} • {Math.round((doc.file_size || 0)/1024)} KB</p>
              
              <div className="text-sm text-slate-600 dark:text-slate-400 mb-6 flex-1 line-clamp-3">
                {doc.summary || "No summary generated yet."}
              </div>
              
              <div className="grid grid-cols-2 gap-3 mt-auto">
                <Link 
                  to={`/document/${doc.id}`}
                  className="py-2.5 text-center bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 rounded-lg text-sm font-medium transition-colors"
                >
                  View Details
                </Link>
                <button 
                  onClick={() => handleDownloadReport(doc.id, doc.filename)}
                  className="py-2.5 flex items-center justify-center bg-primary-600 hover:bg-primary-700 text-white rounded-lg text-sm font-medium transition-colors shadow-lg shadow-primary-500/20"
                >
                  <Download size={16} className="mr-1.5" /> PDF
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
