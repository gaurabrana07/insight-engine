import { motion } from 'framer-motion';
import {
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  CheckCircle2,
  Lightbulb,
} from 'lucide-react';
import { Card, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { cn, getConfidenceColor } from '@/lib/utils';

export interface InsightCardProps {
  title: string;
  description: string;
  confidence: number;
  impact: 'high' | 'medium' | 'low' | 'positive' | 'negative' | 'warning' | 'neutral' | string;
  actions?: string[];
  metric?: string;
  index?: number;
}

export function InsightCard({ 
  title, 
  description, 
  confidence, 
  impact, 
  actions = [],
  metric,
  index = 0 
}: InsightCardProps) {
  const getImpactIcon = () => {
    const impactLower = impact?.toLowerCase() || '';
    if (impactLower === 'positive' || impactLower === 'high') {
      return <TrendingUp className="h-5 w-5 text-green-500" />;
    } else if (impactLower === 'negative' || impactLower === 'low') {
      return <TrendingDown className="h-5 w-5 text-red-500" />;
    } else if (impactLower === 'warning' || impactLower === 'medium') {
      return <AlertTriangle className="h-5 w-5 text-yellow-500" />;
    }
    return <CheckCircle2 className="h-5 w-5 text-blue-500" />;
  };

  const getImpactBadge = () => {
    const impactLower = impact?.toLowerCase() || '';
    if (impactLower === 'positive' || impactLower === 'high') {
      return <Badge variant="success">High Impact</Badge>;
    } else if (impactLower === 'negative' || impactLower === 'low') {
      return <Badge variant="danger">Low Impact</Badge>;
    } else if (impactLower === 'warning' || impactLower === 'medium') {
      return <Badge variant="warning">Medium Impact</Badge>;
    }
    return <Badge variant="info">Neutral</Badge>;
  };

  const getImpactColor = () => {
    const impactLower = impact?.toLowerCase() || '';
    if (impactLower === 'positive' || impactLower === 'high') return 'bg-green-500';
    if (impactLower === 'negative' || impactLower === 'low') return 'bg-red-500';
    if (impactLower === 'warning' || impactLower === 'medium') return 'bg-yellow-500';
    return 'bg-blue-500';
  };

  // Convert confidence to percentage if it's 0-1 range
  const confidencePercent = confidence > 1 ? confidence : Math.round(confidence * 100);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
    >
      <Card className="hover:shadow-lg transition-shadow duration-200 overflow-hidden">
        <CardContent className="p-0">
          <div className={cn('h-1', getImpactColor())} />
          <div className="p-5">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-muted">{getImpactIcon()}</div>
                <div>
                  <h4 className="font-semibold">{title}</h4>
                  {metric && (
                    <span className="text-xs text-muted-foreground uppercase tracking-wide">
                      {metric}
                    </span>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2">
                {getImpactBadge()}
                <div
                  className={cn(
                    'text-sm font-semibold',
                    getConfidenceColor(confidencePercent)
                  )}
                >
                  {confidencePercent}%
                </div>
              </div>
            </div>

            <p className="text-sm text-muted-foreground mb-4">{description}</p>

            {actions && actions.length > 0 && (
              <div className="space-y-2">
                {actions.map((action, i) => (
                  <div 
                    key={i}
                    className="flex items-start gap-2 p-3 rounded-lg bg-primary/5 border border-primary/10"
                  >
                    <Lightbulb className="h-4 w-4 text-primary mt-0.5 shrink-0" />
                    <p className="text-sm text-primary">{action}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}
