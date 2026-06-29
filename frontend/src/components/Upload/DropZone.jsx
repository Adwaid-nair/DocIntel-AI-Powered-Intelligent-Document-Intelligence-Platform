import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { UploadCloud, File, X, CheckCircle, AlertCircle } from 'lucide-react';
import api from '../../services/api';

export default function DropZone({ onUploadSuccess }) {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  
  const onDrop = useCallback(async (acceptedFiles) => {
    if (acceptedFiles.length === 0) return;
    
    setUploading(true);
    setError(null);
    
    const file = acceptedFiles[0];
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const response = await api.post('/documents/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      if (onUploadSuccess) {
        onUploadSuccess(response.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Error uploading file');
    } finally {
      setUploading(false);
    }
  }, [onUploadSuccess]);

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'image/*': ['.png', '.jpg', '.jpeg']
    },
    maxFiles: 1
  });

  return (
    <div 
      {...getRootProps()} 
      className={`relative w-full rounded-2xl border-2 border-dashed p-6 md:p-10 text-center transition-all cursor-pointer flex flex-col items-center justify-center min-h-[250px]
        ${isDragActive ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/10' : 'border-slate-300 dark:border-slate-700 bg-slate-50/50 dark:bg-slate-900/50 hover:bg-slate-100 dark:hover:bg-slate-800'}
        ${isDragReject ? 'border-red-500 bg-red-50 dark:bg-red-900/10' : ''}
        ${uploading ? 'pointer-events-none opacity-70' : ''}
      `}
    >
      <input {...getInputProps()} />
      
      {uploading ? (
        <div className="flex flex-col items-center">
          <div className="w-16 h-16 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin mb-4"></div>
          <p className="text-lg font-medium text-slate-700 dark:text-slate-300">Uploading document...</p>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Please wait while we process the file</p>
        </div>
      ) : (
        <>
          <div className={`p-4 rounded-full mb-4 ${isDragActive ? 'bg-primary-100 text-primary-600 dark:bg-primary-900/30 dark:text-primary-400' : 'bg-slate-200 text-slate-500 dark:bg-slate-800 dark:text-slate-400'}`}>
            <UploadCloud size={32} />
          </div>
          <h3 className="text-xl font-semibold text-slate-800 dark:text-slate-200 mb-2">
            {isDragActive ? 'Drop your file here' : 'Drag & drop a document'}
          </h3>
          <p className="text-slate-500 dark:text-slate-400 mb-6 max-w-sm">
            Support for PDF, JPG, and PNG files. Max file size 50MB.
          </p>
          <button className="px-6 py-2.5 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg font-medium text-slate-700 dark:text-slate-300 shadow-sm hover:bg-slate-50 dark:hover:bg-slate-700 transition-colors">
            Browse Files
          </button>
        </>
      )}
      
      {error && (
        <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2 flex items-center text-red-600 bg-red-100 dark:bg-red-900/30 px-4 py-2 rounded-lg text-sm font-medium">
          <AlertCircle size={16} className="mr-2" />
          {error}
        </div>
      )}
    </div>
  );
}
