import { motion } from 'framer-motion';
import { FileDown, FileText, FileJson, ExternalLink, Loader2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { useState } from 'react';
import { cn } from '@/lib/utils';

export interface DownloadPanelProps {
  onDownload: (format: 'pptx' | 'pdf' | 'json') => Promise<void>;
  sessionId: string | null;
  hasPdf?: boolean;
}

export function DownloadPanel({ onDownload, sessionId, hasPdf = true }: DownloadPanelProps) {
  const [downloading, setDownloading] = useState<string | null>(null);

  const handleDownload = async (format: 'pptx' | 'pdf' | 'json') => {
    if (!sessionId) return;
    setDownloading(format);
    try {
      await onDownload(format);
    } finally {
      setDownloading(null);
    }
  };

  const downloads = [
    {
      type: 'pptx' as const,
      name: 'PowerPoint',
      description: 'Executive presentation deck',
      icon: FileDown,
      color: 'from-orange-500 to-red-500',
    },
    {
      type: 'pdf' as const,
      name: 'PDF Report',
      description: 'Printable PDF document',
      icon: FileText,
      color: 'from-red-500 to-pink-500',
      disabled: !hasPdf,
    },
    {
      type: 'json' as const,
      name: 'Evidence Bundle',
      description: 'JSON with all data & evidence',
      icon: FileJson,
      color: 'from-blue-500 to-cyan-500',
    },
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <FileDown className="h-5 w-5" />
          Download Reports
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {downloads.map((download, index) => {
            const isDownloading = downloading === download.type;
            const isDisabled = download.disabled || !sessionId || isDownloading;

            return (
              <motion.div
                key={download.type}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <button
                  onClick={() => handleDownload(download.type)}
                  disabled={isDisabled}
                  className={cn(
                    'w-full text-left p-4 rounded-xl border-2 transition-all duration-200',
                    isDisabled
                      ? 'opacity-50 cursor-not-allowed'
                      : 'hover:border-primary hover:shadow-md cursor-pointer'
                  )}
                >
                  <div
                    className={`w-12 h-12 rounded-lg bg-gradient-to-br ${download.color} flex items-center justify-center mb-3`}
                  >
                    {isDownloading ? (
                      <Loader2 className="h-6 w-6 text-white animate-spin" />
                    ) : (
                      <download.icon className="h-6 w-6 text-white" />
                    )}
                  </div>
                  <h4 className="font-semibold mb-1">{download.name}</h4>
                  <p className="text-sm text-muted-foreground">
                    {download.description}
                  </p>
                  {!isDisabled && (
                    <div className="flex items-center gap-1 text-primary text-sm mt-2">
                      <span>{isDownloading ? 'Downloading...' : 'Download'}</span>
                      {!isDownloading && <ExternalLink className="h-3 w-3" />}
                    </div>
                  )}
                </button>
              </motion.div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
