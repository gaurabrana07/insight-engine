import { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Header } from '@/components/Header';
import { Footer } from '@/components/Footer';
import { FileUpload } from '@/components/FileUpload';
import { StorySelector, type StoryType } from '@/components/StorySelector';
import { ProcessingSteps, type ProcessingStep } from '@/components/ProcessingSteps';
import { InsightCard } from '@/components/InsightCard';
import { DownloadPanel } from '@/components/DownloadPanel';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { api, type Insight, type GenerateResponse } from '@/lib/api';
import {
  ArrowRight,
  RefreshCw,
  AlertTriangle,
  CheckCircle2,
  FileText,
  BarChart3,
  Sparkles,
  History,
  Loader2,
} from 'lucide-react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';

type AppState = 'upload' | 'configure' | 'processing' | 'results';

// Sample chart data for visualization
const sampleMetricData = [
  { name: 'Jan', value: 4000, prev: 2400 },
  { name: 'Feb', value: 3000, prev: 1398 },
  { name: 'Mar', value: 2000, prev: 9800 },
  { name: 'Apr', value: 2780, prev: 3908 },
  { name: 'May', value: 1890, prev: 4800 },
  { name: 'Jun', value: 2390, prev: 3800 },
];

const CHART_COLORS = ['#3b82f6', '#8b5cf6', '#ec4899', '#10b981', '#f59e0b'];

export function DashboardPage() {
  const [appState, setAppState] = useState<AppState>('upload');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [storyType, setStoryType] = useState<StoryType>('growth');
  const [processingSteps, setProcessingSteps] = useState<ProcessingStep[]>([
    { id: 'ingest', title: 'Data Ingestion', status: 'pending' },
    { id: 'analyze', title: 'KPI Analysis', status: 'pending' },
    { id: 'insights', title: 'Insight Generation', status: 'pending' },
    { id: 'generate', title: 'Report Generation', status: 'pending' },
    { id: 'finalize', title: 'Finalization', status: 'pending' },
  ]);
  const [results, setResults] = useState<GenerateResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [overallProgress, setOverallProgress] = useState(0);

  const handleFileSelect = useCallback((file: File) => {
    setSelectedFile(file);
    setError(null);
  }, []);

  const handleUpload = useCallback(async () => {
    if (!selectedFile) return;

    try {
      setError(null);
      setAppState('processing');
      
      // Step 1: Upload file
      updateStep('ingest', 'in-progress');
      setOverallProgress(10);
      
      const uploadResponse = await api.uploadFile(selectedFile);
      setSessionId(uploadResponse.session_id);
      
      updateStep('ingest', 'completed');
      setOverallProgress(25);
      
      // Step 2: Analyze
      updateStep('analyze', 'in-progress');
      setOverallProgress(40);
      await new Promise(resolve => setTimeout(resolve, 800)); // Simulate analysis time
      updateStep('analyze', 'completed');
      
      // Step 3: Generate insights
      updateStep('insights', 'in-progress');
      setOverallProgress(55);
      await new Promise(resolve => setTimeout(resolve, 600));
      updateStep('insights', 'completed');
      
      // Step 4: Generate reports
      updateStep('generate', 'in-progress');
      setOverallProgress(75);
      
      const generateResponse = await api.generateReport(
        uploadResponse.session_id,
        storyType
      );
      
      updateStep('generate', 'completed');
      setOverallProgress(90);
      
      // Step 5: Finalize
      updateStep('finalize', 'in-progress');
      await new Promise(resolve => setTimeout(resolve, 400));
      updateStep('finalize', 'completed');
      setOverallProgress(100);
      
      setResults(generateResponse);
      setAppState('results');
    } catch (err) {
      console.error('Error:', err);
      setError(err instanceof Error ? err.message : 'An error occurred');
      // Mark current in-progress step as error
      setProcessingSteps(steps =>
        steps.map(s => (s.status === 'in-progress' ? { ...s, status: 'error' } : s))
      );
    }
  }, [selectedFile, storyType]);

  const updateStep = (id: string, status: ProcessingStep['status']) => {
    setProcessingSteps(steps =>
      steps.map(s => (s.id === id ? { ...s, status } : s))
    );
  };

  const handleStartOver = () => {
    setAppState('upload');
    setSelectedFile(null);
    setSessionId(null);
    setResults(null);
    setError(null);
    setOverallProgress(0);
    setProcessingSteps(steps => steps.map(s => ({ ...s, status: 'pending' })));
  };

  const handleDownload = async (format: 'pptx' | 'pdf' | 'json') => {
    if (!sessionId) return;
    
    try {
      const blob = await api.downloadFile(sessionId, format);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `insight_report.${format}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Download error:', err);
      setError(`Failed to download ${format.toUpperCase()} file`);
    }
  };

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <Header />
      
      <main className="flex-1 pt-20">
        <div className="container mx-auto px-4 py-8 md:py-12">
          {/* Header */}
          <div className="mb-8">
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div>
                <h1 className="text-3xl md:text-4xl font-bold mb-2">
                  Insight Engine
                </h1>
                <p className="text-muted-foreground">
                  Transform your data into actionable insights
                </p>
              </div>
              {appState !== 'upload' && (
                <Button variant="outline" onClick={handleStartOver}>
                  <RefreshCw className="mr-2 h-4 w-4" />
                  Start Over
                </Button>
              )}
            </div>
          </div>

          {/* Progress Indicator */}
          <div className="mb-8">
            <div className="flex items-center justify-between text-sm mb-2">
              <span className="text-muted-foreground">
                {appState === 'upload' && 'Step 1: Upload Data'}
                {appState === 'configure' && 'Step 2: Configure'}
                {appState === 'processing' && 'Step 3: Processing'}
                {appState === 'results' && 'Complete'}
              </span>
              <span className="font-medium">
                {appState === 'upload' && '25%'}
                {appState === 'configure' && '50%'}
                {appState === 'processing' && `${overallProgress}%`}
                {appState === 'results' && '100%'}
              </span>
            </div>
            <Progress
              value={
                appState === 'upload'
                  ? 25
                  : appState === 'configure'
                  ? 50
                  : appState === 'processing'
                  ? overallProgress
                  : 100
              }
              className="h-2"
            />
          </div>

          {/* Error Display */}
          <AnimatePresence>
            {error && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="mb-6"
              >
                <Card className="border-destructive bg-destructive/10">
                  <CardContent className="flex items-center gap-3 py-4">
                    <AlertTriangle className="h-5 w-5 text-destructive shrink-0" />
                    <div className="flex-1">
                      <p className="font-medium text-destructive">Error</p>
                      <p className="text-sm text-muted-foreground">{error}</p>
                    </div>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setError(null)}
                    >
                      Dismiss
                    </Button>
                  </CardContent>
                </Card>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Upload State */}
          <AnimatePresence mode="wait">
            {appState === 'upload' && (
              <motion.div
                key="upload"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                className="max-w-4xl mx-auto"
              >
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <FileText className="h-5 w-5" />
                      Upload Your Data
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <FileUpload
                      onFileSelect={handleFileSelect}
                      selectedFile={selectedFile}
                    />

                    {selectedFile && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        className="space-y-6"
                      >
                        <div className="border-t pt-6">
                          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                            <Sparkles className="h-5 w-5" />
                            Select Narrative Type
                          </h3>
                          <StorySelector
                            selected={storyType}
                            onSelect={setStoryType}
                          />
                        </div>

                        <div className="flex justify-end">
                          <Button
                            size="lg"
                            variant="gradient"
                            onClick={handleUpload}
                          >
                            Generate Insights
                            <ArrowRight className="ml-2 h-5 w-5" />
                          </Button>
                        </div>
                      </motion.div>
                    )}
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Processing State */}
            {appState === 'processing' && (
              <motion.div
                key="processing"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                className="max-w-2xl mx-auto"
              >
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Loader2 className="h-5 w-5 animate-spin" />
                      Generating Insights...
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ProcessingSteps steps={processingSteps} />
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Results State */}
            {appState === 'results' && results && (
              <motion.div
                key="results"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                className="space-y-8"
              >
                {/* Summary Cards */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <Card className="hover-lift">
                    <CardContent className="pt-6">
                      <div className="flex items-center gap-3">
                        <div className="p-2 rounded-lg bg-green-500/10">
                          <CheckCircle2 className="h-6 w-6 text-green-500" />
                        </div>
                        <div>
                          <p className="text-2xl font-bold">
                            {results.insights?.length || 0}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            Insights Found
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="hover-lift">
                    <CardContent className="pt-6">
                      <div className="flex items-center gap-3">
                        <div className="p-2 rounded-lg bg-blue-500/10">
                          <BarChart3 className="h-6 w-6 text-blue-500" />
                        </div>
                        <div>
                          <p className="text-2xl font-bold">
                            {results.kpis?.length || 0}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            KPIs Analyzed
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="hover-lift">
                    <CardContent className="pt-6">
                      <div className="flex items-center gap-3">
                        <div className="p-2 rounded-lg bg-purple-500/10">
                          <AlertTriangle className="h-6 w-6 text-purple-500" />
                        </div>
                        <div>
                          <p className="text-2xl font-bold">
                            {results.anomalies?.length || 0}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            Anomalies Detected
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="hover-lift">
                    <CardContent className="pt-6">
                      <div className="flex items-center gap-3">
                        <div className="p-2 rounded-lg bg-amber-500/10">
                          <History className="h-6 w-6 text-amber-500" />
                        </div>
                        <div>
                          <p className="text-2xl font-bold capitalize">
                            {storyType}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            Narrative Type
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>

                {/* Main Content Tabs */}
                <Tabs defaultValue="insights" className="space-y-6">
                  <TabsList className="grid w-full grid-cols-4 max-w-xl">
                    <TabsTrigger value="insights">Insights</TabsTrigger>
                    <TabsTrigger value="kpis">KPIs</TabsTrigger>
                    <TabsTrigger value="charts">Charts</TabsTrigger>
                    <TabsTrigger value="download">Download</TabsTrigger>
                  </TabsList>

                  {/* Insights Tab */}
                  <TabsContent value="insights" className="space-y-4">
                    <div className="grid gap-4">
                      {results.insights && results.insights.length > 0 ? (
                        results.insights.map((insight: Insight, index: number) => (
                          <InsightCard
                            key={index}
                            title={insight.narrative}
                            description={insight.evidence}
                            confidence={insight.confidence}
                            impact={
                              insight.confidence > 0.8
                                ? 'high'
                                : insight.confidence > 0.5
                                ? 'medium'
                                : 'low'
                            }
                            actions={insight.action ? [insight.action] : []}
                          />
                        ))
                      ) : (
                        <Card>
                          <CardContent className="py-12 text-center">
                            <Sparkles className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                            <p className="text-lg font-medium">
                              No insights generated
                            </p>
                            <p className="text-muted-foreground">
                              Try uploading a different dataset
                            </p>
                          </CardContent>
                        </Card>
                      )}
                    </div>
                  </TabsContent>

                  {/* KPIs Tab */}
                  <TabsContent value="kpis" className="space-y-4">
                    <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                      {results.kpis && results.kpis.length > 0 ? (
                        results.kpis.map((kpi: any, index: number) => (
                          <Card key={index} className="hover-lift">
                            <CardContent className="pt-6">
                              <div className="flex items-center justify-between mb-2">
                                <h4 className="font-medium text-sm text-muted-foreground">
                                  {kpi.name || kpi.metric || `KPI ${index + 1}`}
                                </h4>
                                <Badge
                                  variant={
                                    (kpi.trend || kpi.change || 0) > 0
                                      ? 'success'
                                      : 'destructive'
                                  }
                                >
                                  {(kpi.trend || kpi.change || 0) > 0 ? '+' : ''}
                                  {(kpi.trend || kpi.change || 0).toFixed(1)}%
                                </Badge>
                              </div>
                              <p className="text-2xl font-bold">
                                {typeof kpi.value === 'number'
                                  ? kpi.value.toLocaleString()
                                  : kpi.value || 'N/A'}
                              </p>
                              {kpi.description && (
                                <p className="text-sm text-muted-foreground mt-2">
                                  {kpi.description}
                                </p>
                              )}
                            </CardContent>
                          </Card>
                        ))
                      ) : (
                        <Card className="col-span-full">
                          <CardContent className="py-12 text-center">
                            <BarChart3 className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                            <p className="text-lg font-medium">No KPIs found</p>
                            <p className="text-muted-foreground">
                              Upload data with numeric columns to see KPIs
                            </p>
                          </CardContent>
                        </Card>
                      )}
                    </div>
                  </TabsContent>

                  {/* Charts Tab */}
                  <TabsContent value="charts" className="space-y-4">
                    <div className="grid lg:grid-cols-2 gap-6">
                      <Card>
                        <CardHeader>
                          <CardTitle className="text-lg">Trend Analysis</CardTitle>
                        </CardHeader>
                        <CardContent>
                          <ResponsiveContainer width="100%" height={300}>
                            <AreaChart data={sampleMetricData}>
                              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                              <XAxis dataKey="name" className="text-xs" />
                              <YAxis className="text-xs" />
                              <Tooltip
                                contentStyle={{
                                  backgroundColor: 'hsl(var(--card))',
                                  border: '1px solid hsl(var(--border))',
                                  borderRadius: '8px',
                                }}
                              />
                              <Legend />
                              <Area
                                type="monotone"
                                dataKey="value"
                                name="Current"
                                stroke={CHART_COLORS[0]}
                                fill={`${CHART_COLORS[0]}40`}
                              />
                              <Area
                                type="monotone"
                                dataKey="prev"
                                name="Previous"
                                stroke={CHART_COLORS[1]}
                                fill={`${CHART_COLORS[1]}40`}
                              />
                            </AreaChart>
                          </ResponsiveContainer>
                        </CardContent>
                      </Card>

                      <Card>
                        <CardHeader>
                          <CardTitle className="text-lg">Comparison</CardTitle>
                        </CardHeader>
                        <CardContent>
                          <ResponsiveContainer width="100%" height={300}>
                            <BarChart data={sampleMetricData}>
                              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                              <XAxis dataKey="name" className="text-xs" />
                              <YAxis className="text-xs" />
                              <Tooltip
                                contentStyle={{
                                  backgroundColor: 'hsl(var(--card))',
                                  border: '1px solid hsl(var(--border))',
                                  borderRadius: '8px',
                                }}
                              />
                              <Legend />
                              <Bar dataKey="value" name="Current" fill={CHART_COLORS[0]} radius={4} />
                              <Bar dataKey="prev" name="Previous" fill={CHART_COLORS[1]} radius={4} />
                            </BarChart>
                          </ResponsiveContainer>
                        </CardContent>
                      </Card>

                      <Card className="lg:col-span-2">
                        <CardHeader>
                          <CardTitle className="text-lg">Performance Over Time</CardTitle>
                        </CardHeader>
                        <CardContent>
                          <ResponsiveContainer width="100%" height={300}>
                            <LineChart data={sampleMetricData}>
                              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                              <XAxis dataKey="name" className="text-xs" />
                              <YAxis className="text-xs" />
                              <Tooltip
                                contentStyle={{
                                  backgroundColor: 'hsl(var(--card))',
                                  border: '1px solid hsl(var(--border))',
                                  borderRadius: '8px',
                                }}
                              />
                              <Legend />
                              <Line
                                type="monotone"
                                dataKey="value"
                                name="Current"
                                stroke={CHART_COLORS[0]}
                                strokeWidth={2}
                                dot={{ fill: CHART_COLORS[0] }}
                              />
                              <Line
                                type="monotone"
                                dataKey="prev"
                                name="Previous"
                                stroke={CHART_COLORS[1]}
                                strokeWidth={2}
                                dot={{ fill: CHART_COLORS[1] }}
                              />
                            </LineChart>
                          </ResponsiveContainer>
                        </CardContent>
                      </Card>
                    </div>
                  </TabsContent>

                  {/* Download Tab */}
                  <TabsContent value="download">
                    <DownloadPanel
                      onDownload={handleDownload}
                      sessionId={sessionId}
                    />
                  </TabsContent>
                </Tabs>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>

      <Footer />
    </div>
  );
}
