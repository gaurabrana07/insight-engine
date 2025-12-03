import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Upload,
  FileSpreadsheet,
  FileJson,
  FileText,
  X,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';
import { cn, formatNumber } from '@/lib/utils';
import { Button } from './ui/button';
import { Progress } from './ui/progress';

export interface FileUploadProps {
  onFileSelect: (file: File) => void;
  selectedFile?: File | null;
  isUploading?: boolean;
  uploadProgress?: number;
  uploadedFile?: {
    name: string;
    size: number;
    rows?: number;
    columns?: number;
  } | null;
  onRemove?: () => void;
  error?: string | null;
}

const ACCEPTED_FORMATS = {
  'text/csv': ['.csv'],
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
  'application/vnd.ms-excel': ['.xls'],
  'application/json': ['.json'],
  'application/x-yaml': ['.yaml', '.yml'],
};

export function FileUpload({
  onFileSelect,
  selectedFile,
  isUploading = false,
  uploadProgress = 0,
  uploadedFile,
  onRemove,
  error,
}: FileUploadProps) {
  const [isDragActive, setIsDragActive] = useState(false);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        onFileSelect(acceptedFiles[0]);
      }
    },
    [onFileSelect]
  );

  const { getRootProps, getInputProps, isDragReject } = useDropzone({
    onDrop,
    accept: ACCEPTED_FORMATS,
    maxFiles: 1,
    disabled: isUploading,
    onDragEnter: () => setIsDragActive(true),
    onDragLeave: () => setIsDragActive(false),
  });

  const getFileIcon = (filename: string) => {
    const ext = filename.split('.').pop()?.toLowerCase();
    switch (ext) {
      case 'csv':
        return <FileSpreadsheet className="h-8 w-8 text-green-500" />;
      case 'xlsx':
      case 'xls':
        return <FileSpreadsheet className="h-8 w-8 text-emerald-500" />;
      case 'json':
        return <FileJson className="h-8 w-8 text-yellow-500" />;
      case 'yaml':
      case 'yml':
        return <FileText className="h-8 w-8 text-purple-500" />;
      default:
        return <FileText className="h-8 w-8 text-blue-500" />;
    }
  };

  // Show selected file card
  if (selectedFile && !isUploading) {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="border-2 border-green-500/50 bg-green-50 dark:bg-green-900/20 rounded-xl p-6"
      >
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-white dark:bg-background rounded-lg shadow-sm">
              {getFileIcon(selectedFile.name)}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="h-5 w-5 text-green-500" />
                <span className="font-semibold">{selectedFile.name}</span>
              </div>
              <div className="text-sm text-muted-foreground mt-1">
                {(selectedFile.size / 1024).toFixed(1)} KB
                {uploadedFile?.rows && (
                  <span className="ml-2">• {formatNumber(uploadedFile.rows)} rows</span>
                )}
                {uploadedFile?.columns && (
                  <span className="ml-2">• {uploadedFile.columns} columns</span>
                )}
              </div>
            </div>
          </div>
          {onRemove && (
            <Button
              variant="ghost"
              size="icon"
              onClick={onRemove}
              className="text-muted-foreground hover:text-destructive"
            >
              <X className="h-5 w-5" />
            </Button>
          )}
        </div>
      </motion.div>
    );
  }

  return (
    <div className="space-y-4">
      <div
        {...getRootProps()}
        className={cn(
          'border-2 border-dashed rounded-xl p-8 md:p-12 text-center cursor-pointer transition-all duration-200',
          isDragActive && !isDragReject && 'border-primary bg-primary/5 scale-[1.02]',
          isDragReject && 'border-destructive bg-destructive/5',
          !isDragActive && !isDragReject && 'border-muted-foreground/25 hover:border-primary/50 hover:bg-muted/50',
          isUploading && 'pointer-events-none opacity-60'
        )}
      >
        <input {...getInputProps()} />

        <AnimatePresence mode="wait">
          {isUploading ? (
            <motion.div
              key="uploading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-4"
            >
              <div className="flex justify-center">
                <div className="relative">
                  <div className="w-16 h-16 border-4 border-primary/20 rounded-full" />
                  <div className="absolute inset-0 w-16 h-16 border-4 border-primary border-t-transparent rounded-full animate-spin" />
                </div>
              </div>
              <div className="space-y-2">
                <p className="font-medium">Uploading & Processing...</p>
                <Progress value={uploadProgress} className="max-w-xs mx-auto" />
                <p className="text-sm text-muted-foreground">{uploadProgress}%</p>
              </div>
            </motion.div>
          ) : isDragActive && !isDragReject ? (
            <motion.div
              key="drag-active"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
            >
              <Upload className="h-16 w-16 mx-auto mb-4 text-primary animate-bounce" />
              <p className="text-lg font-semibold text-primary">Drop your file here!</p>
            </motion.div>
          ) : isDragReject ? (
            <motion.div
              key="drag-reject"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <AlertCircle className="h-16 w-16 mx-auto mb-4 text-destructive" />
              <p className="text-lg font-semibold text-destructive">File type not supported</p>
            </motion.div>
          ) : (
            <motion.div
              key="default"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <div className="mb-4 flex justify-center">
                <div className="p-4 rounded-full bg-gradient-to-br from-blue-500/10 to-purple-500/10">
                  <Upload className="h-10 w-10 text-primary" />
                </div>
              </div>
              <p className="text-lg font-semibold mb-2">
                Drop your data file here, or{' '}
                <span className="text-primary">browse</span>
              </p>
              <p className="text-sm text-muted-foreground mb-4">
                Supports CSV, Excel (.xlsx), JSON, and YAML files
              </p>
              <div className="flex flex-wrap justify-center gap-2">
                {['.csv', '.xlsx', '.json', '.yaml'].map((ext) => (
                  <span
                    key={ext}
                    className="px-2 py-1 text-xs bg-muted rounded-md font-mono"
                  >
                    {ext}
                  </span>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {error && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center gap-2 text-destructive text-sm"
        >
          <AlertCircle className="h-4 w-4" />
          {error}
        </motion.div>
      )}
    </div>
  );
}
