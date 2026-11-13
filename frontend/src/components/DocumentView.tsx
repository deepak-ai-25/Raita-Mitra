import React, { useState } from 'react';
import { FileText, Upload, Sparkles, CheckCircle2, Layers } from 'lucide-react';
import { Language, UploadedDocument } from '../types';
import { translations } from '../i18n/translations';
import { uploadDocument } from '../services/api';

interface DocumentViewProps {
  language: Language;
}

export const DocumentView: React.FC<DocumentViewProps> = ({ language }) => {
  const t = translations[language];
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [category, setCategory] = useState('Soil Health Card');
  const [isUploading, setIsUploading] = useState(false);
  const [documentResult, setDocumentResult] = useState<UploadedDocument | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;

    setIsUploading(true);
    try {
      const result = await uploadDocument(selectedFile, category, language);
      setDocumentResult(result);
    } catch (err) {
      alert("Document processing failed. Please check backend connection.");
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white p-6 rounded-2xl border border-stone-200 shadow-sm flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-12 h-12 rounded-xl bg-krishi-100 flex items-center justify-center text-krishi-800">
            <FileText className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-stone-900">{t.documents.title}</h2>
            <p className="text-sm text-stone-500">{t.documents.subtitle}</p>
          </div>
        </div>
      </div>

      {/* Upload Box */}
      <form onSubmit={handleUpload} className="bg-white p-6 rounded-2xl border border-stone-200 shadow-sm space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-stone-600 mb-1">ದಾಖಲೆಯ ಪ್ರಕಾರ (Document Type)</label>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="w-full px-3 py-2 bg-stone-50 border border-stone-200 rounded-xl text-sm"
            >
              <option value="Soil Health Card">Soil Health Card (ಮಣ್ಣು ಆರೋಗ್ಯ ಪತ್ರಿಕೆ)</option>
              <option value="Pahani / RTC (7/12)">Pahani / RTC (ಪಹಣಿ ಭೂದಾಖಲೆ)</option>
              <option value="Scheme Sanction Letter">Scheme Sanction Letter (ಯೋಜನಾ ಪತ್ರ)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-stone-600 mb-1">{t.documents.uploadPrompt}</label>
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              onChange={handleFileChange}
              className="w-full px-3 py-1.5 bg-stone-50 border border-stone-200 rounded-xl text-xs file:mr-3 file:py-1.5 file:px-3 file:rounded-md file:border-0 file:text-xs file:font-semibold file:bg-krishi-100 file:text-krishi-800"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={!selectedFile || isUploading}
          className="w-full bg-krishi-700 hover:bg-krishi-800 disabled:opacity-50 text-white font-medium py-2.5 rounded-xl text-sm transition shadow-xs flex items-center justify-center space-x-2"
        >
          <Upload className="w-4 h-4" />
          <span>{isUploading ? 'ದಾಖಲೆಯನ್ನು ವಿಶ್ಲೇಷಿಸಲಾಗುತ್ತಿದೆ...' : t.documents.uploadBtn}</span>
        </button>
      </form>

      {/* Analysis Results */}
      {documentResult && (
        <div className="bg-white rounded-2xl border border-stone-200 shadow-sm p-6 space-y-5">
          <div className="flex items-center justify-between pb-3 border-b border-stone-100">
            <div>
              <h3 className="font-bold text-base text-stone-900">{documentResult.file_name}</h3>
              <p className="text-xs text-stone-500">
                ಪ್ರವರ್ಗ: {documentResult.document_category} • ಸ್ಥಿತಿ: {documentResult.ocr_status}
              </p>
            </div>
            <span className="text-xs bg-emerald-100 text-emerald-800 font-bold px-3 py-1 rounded-full border border-emerald-300 flex items-center space-x-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>OCR ಯಶಸ್ವಿ</span>
            </span>
          </div>

          {/* Structured Nutrients */}
          {documentResult.structured_data && Object.keys(documentResult.structured_data).length > 0 && (
            <div>
              <h4 className="text-xs font-bold text-stone-800 uppercase tracking-wider mb-2 flex items-center">
                <Layers className="w-3.5 h-3.5 mr-1 text-krishi-600" />
                {t.documents.extractedTitle}
              </h4>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {Object.entries(documentResult.structured_data).map(([key, val]) => (
                  <div key={key} className="bg-stone-50 p-2.5 rounded-lg border border-stone-200 text-xs">
                    <span className="text-stone-500 block truncate capitalize">{key.replace(/_/g, ' ')}</span>
                    <span className="text-sm font-bold text-stone-900 font-mono">{String(val)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* AI Explanation & Fertilizer Recommendation */}
          {documentResult.plain_explanation && (
            <div className="bg-krishi-50/60 border border-krishi-200 p-4 rounded-xl">
              <h4 className="text-xs font-bold text-krishi-900 mb-1.5 flex items-center">
                <Sparkles className="w-3.5 h-3.5 mr-1 text-krishi-600" />
                {t.documents.explanationTitle}
              </h4>
              <div className="text-xs text-stone-800 whitespace-pre-wrap leading-relaxed">
                {documentResult.plain_explanation}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
