import React, { useState, useEffect } from 'react';
import api from '../services/api';
import { FileText, ArrowRightLeft, CheckCircle, FileWarning, AlertTriangle } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

export default function Compare() {
  const [documents, setDocuments] = useState([]);
  const [doc1, setDoc1] = useState('');
  const [doc2, setDoc2] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchDocuments = async () => {
      try {
        const response = await api.get('/documents/');
        // Only allow comparing ready documents
        setDocuments(response.data.filter(d => d.status === 'ready'));
      } catch (error) {
        console.error('Failed to fetch documents for comparison', error);
      }
    };
    fetchDocuments();
  }, []);

  const handleCompare = async () => {
    if (!doc1 || !doc2) return;
    if (doc1 === doc2) {
      setError("Please select two different documents to compare.");
      return;
    }
    
    setError('');
    setLoading(true);
    setResult(null);
    
    try {
      const response = await api.post('/compare/', {
        document_id_1: doc1,
        document_id_2: doc2
      });
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Comparison failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 max-w-6xl mx-auto space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">Compare Documents</h1>
        <p className="text-slate-500 dark:text-slate-400">Select two documents to analyze their similarities and differences.</p>
      </div>

      <div className="glass-card p-6 flex flex-col md:flex-row items-center gap-6">
        <div className="flex-1 w-full">
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Source Document (V1)</label>
          <select 
            className="w-full p-3 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary-500 text-slate-900 dark:text-white"
            value={doc1}
            onChange={(e) => setDoc1(e.target.value)}
          >
            <option value="">-- Select a document --</option>
            {documents.map(d => <option key={d.id} value={d.id}>{d.filename}</option>)}
          </select>
        </div>
        
        <div className="hidden md:flex p-4 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-400 mt-6">
          <ArrowRightLeft size={24} />
        </div>
        
        <div className="flex-1 w-full">
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Target Document (V2)</label>
          <select 
            className="w-full p-3 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary-500 text-slate-900 dark:text-white"
            value={doc2}
            onChange={(e) => setDoc2(e.target.value)}
          >
            <option value="">-- Select a document --</option>
            {documents.map(d => <option key={d.id} value={d.id}>{d.filename}</option>)}
          </select>
        </div>
      </div>
      
      <div className="flex justify-end">
        <button 
          onClick={handleCompare}
          disabled={!doc1 || !doc2 || loading}
          className="px-6 py-3 bg-gradient-to-r from-primary-600 to-cyan-600 hover:from-primary-700 hover:to-cyan-700 text-white rounded-xl font-medium transition-all shadow-lg disabled:opacity-50 disabled:shadow-none flex items-center"
        >
          {loading ? (
            <><div className="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full mr-2"></div> Comparing...</>
          ) : 'Run Analysis'}
        </button>
      </div>
      
      {error && (
        <div className="p-4 bg-red-100 text-red-700 rounded-lg flex items-center">
          <AlertTriangle size={20} className="mr-2" /> {error}
        </div>
      )}

      {result && (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="glass-card p-6 md:col-span-1 text-center flex flex-col justify-center items-center">
              <h3 className="text-sm font-bold uppercase text-slate-500 mb-2">Similarity Score</h3>
              <div className="relative w-32 h-32 flex items-center justify-center">
                <svg className="w-full h-full transform -rotate-90">
                  <circle cx="64" cy="64" r="60" fill="transparent" stroke="currentColor" strokeWidth="8" className="text-slate-200 dark:text-slate-800" />
                  <circle cx="64" cy="64" r="60" fill="transparent" stroke="currentColor" strokeWidth="8" 
                    className={result.similarity_score > 0.7 ? "text-green-500" : result.similarity_score > 0.4 ? "text-yellow-500" : "text-red-500"} 
                    strokeDasharray={2 * Math.PI * 60} 
                    strokeDashoffset={2 * Math.PI * 60 * (1 - result.similarity_score)} 
                    strokeLinecap="round" 
                  />
                </svg>
                <span className="absolute text-3xl font-bold text-slate-800 dark:text-white">
                  {Math.round(result.similarity_score * 100)}%
                </span>
              </div>
            </div>
            
            <div className="glass-card p-6 md:col-span-2">
              <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-3">AI Summary of Differences</h3>
              <p className="text-slate-700 dark:text-slate-300 leading-relaxed">{result.summary}</p>
            </div>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="glass-card p-6 border-t-4 border-green-500">
              <h3 className="font-bold text-green-700 dark:text-green-400 mb-4 flex items-center">
                <CheckCircle size={18} className="mr-2" /> Added in V2
              </h3>
              <ul className="space-y-3">
                {result.differences.added_info?.length > 0 ? (
                  result.differences.added_info.map((item, i) => (
                    <li key={i} className="flex items-start text-sm text-slate-700 dark:text-slate-300 bg-green-50 dark:bg-green-900/10 p-3 rounded-lg">
                      <span className="text-green-500 mr-2 mt-0.5">+</span> {item}
                    </li>
                  ))
                ) : <p className="text-sm text-slate-500 italic">No additions detected.</p>}
              </ul>
            </div>
            
            <div className="glass-card p-6 border-t-4 border-red-500">
              <h3 className="font-bold text-red-700 dark:text-red-400 mb-4 flex items-center">
                <FileWarning size={18} className="mr-2" /> Removed in V2
              </h3>
              <ul className="space-y-3">
                {result.differences.removed_info?.length > 0 ? (
                  result.differences.removed_info.map((item, i) => (
                    <li key={i} className="flex items-start text-sm text-slate-700 dark:text-slate-300 bg-red-50 dark:bg-red-900/10 p-3 rounded-lg">
                      <span className="text-red-500 mr-2 mt-0.5">-</span> {item}
                    </li>
                  ))
                ) : <p className="text-sm text-slate-500 italic">No deletions detected.</p>}
              </ul>
            </div>
            
            <div className="glass-card p-6 md:col-span-2 border-t-4 border-blue-500">
              <h3 className="font-bold text-blue-700 dark:text-blue-400 mb-4 flex items-center">
                <FileText size={18} className="mr-2" /> Modified Content
              </h3>
              <ul className="space-y-3">
                {result.differences.changed_info?.length > 0 ? (
                  result.differences.changed_info.map((item, i) => (
                    <li key={i} className="flex items-start text-sm text-slate-700 dark:text-slate-300 bg-blue-50 dark:bg-blue-900/10 p-3 rounded-lg">
                      <span className="text-blue-500 mr-2 mt-0.5">•</span> {item}
                    </li>
                  ))
                ) : <p className="text-sm text-slate-500 italic">No modifications detected.</p>}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
