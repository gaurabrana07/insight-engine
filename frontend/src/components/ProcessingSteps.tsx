import { motion } from 'framer-motion';
import {
  Database,
  BarChart3,
  Lightbulb,
  PieChart,
  FileText,
  CheckCircle2,
  Loader2,
  XCircle,
} from 'lucide-react';
import { cn } from '@/lib/utils';

// Export the ProcessingStep interface
export interface ProcessingStep {
  id: string;
  title: string;
  status: 'pending' | 'in-progress' | 'completed' | 'error';
}

const stepIcons: Record<string, React.ElementType> = {
  ingest: Database,
  analyze: BarChart3,
  insights: Lightbulb,
  generate: PieChart,
  finalize: FileText,
};

interface ProcessingStepsProps {
  steps: ProcessingStep[];
}

export function ProcessingSteps({ steps }: ProcessingStepsProps) {
  return (
    <div className="space-y-4">
      {steps.map((step, index) => {
        const Icon = stepIcons[step.id] || FileText;

        return (
          <motion.div
            key={step.id}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className={cn(
              'flex items-center gap-4 p-4 rounded-xl border transition-all duration-300',
              step.status === 'completed' && 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800',
              step.status === 'in-progress' && 'bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800',
              step.status === 'error' && 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800',
              step.status === 'pending' && 'bg-muted/50 border-muted'
            )}
          >
            <div
              className={cn(
                'w-10 h-10 rounded-lg flex items-center justify-center transition-colors',
                step.status === 'completed' && 'bg-green-500',
                step.status === 'in-progress' && 'bg-blue-500',
                step.status === 'error' && 'bg-red-500',
                step.status === 'pending' && 'bg-muted-foreground/20'
              )}
            >
              {step.status === 'completed' ? (
                <CheckCircle2 className="h-5 w-5 text-white" />
              ) : step.status === 'in-progress' ? (
                <Loader2 className="h-5 w-5 text-white animate-spin" />
              ) : step.status === 'error' ? (
                <XCircle className="h-5 w-5 text-white" />
              ) : (
                <Icon
                  className={cn(
                    'h-5 w-5',
                    step.status === 'pending' && 'text-muted-foreground'
                  )}
                />
              )}
            </div>

            <div className="flex-1">
              <h4
                className={cn(
                  'font-medium',
                  step.status === 'pending' && 'text-muted-foreground'
                )}
              >
                {step.title}
              </h4>
              <p
                className={cn(
                  'text-sm',
                  step.status === 'completed' && 'text-green-600 dark:text-green-400',
                  step.status === 'in-progress' && 'text-blue-600 dark:text-blue-400',
                  step.status === 'error' && 'text-red-600 dark:text-red-400',
                  step.status === 'pending' && 'text-muted-foreground'
                )}
              >
                {step.status === 'completed'
                  ? 'Completed'
                  : step.status === 'in-progress'
                  ? 'Processing...'
                  : step.status === 'error'
                  ? 'Failed'
                  : 'Waiting'}
              </p>
            </div>

            {step.status === 'in-progress' && (
              <div className="flex gap-1">
                {[0, 1, 2].map((i) => (
                  <motion.div
                    key={i}
                    className="w-2 h-2 rounded-full bg-blue-500"
                    animate={{ opacity: [0.3, 1, 0.3] }}
                    transition={{
                      duration: 1,
                      repeat: Infinity,
                      delay: i * 0.2,
                    }}
                  />
                ))}
              </div>
            )}
          </motion.div>
        );
      })}
    </div>
  );
}
