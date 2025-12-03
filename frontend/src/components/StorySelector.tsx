import { motion } from 'framer-motion';
import { TrendingUp, AlertTriangle, Target, Check } from 'lucide-react';
import { cn } from '@/lib/utils';

// Export the type for use in other components
export type StoryType = 'growth' | 'risk' | 'optimization';

interface StoryTypeConfig {
  id: StoryType;
  name: string;
  description: string;
  icon: React.ElementType;
  color: string;
  gradient: string;
}

const storyTypes: StoryTypeConfig[] = [
  {
    id: 'growth',
    name: 'Growth',
    description: 'Focus on opportunities & wins',
    icon: TrendingUp,
    color: 'text-green-500',
    gradient: 'from-green-500/20 to-emerald-500/20',
  },
  {
    id: 'risk',
    name: 'Risk',
    description: 'Highlight issues & concerns',
    icon: AlertTriangle,
    color: 'text-red-500',
    gradient: 'from-red-500/20 to-orange-500/20',
  },
  {
    id: 'optimization',
    name: 'Optimization',
    description: 'Action-oriented recommendations',
    icon: Target,
    color: 'text-blue-500',
    gradient: 'from-blue-500/20 to-purple-500/20',
  },
];

interface StorySelectorProps {
  selected: StoryType;
  onSelect: (story: StoryType) => void;
  disabled?: boolean;
}

export function StorySelector({ selected, onSelect, disabled }: StorySelectorProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {storyTypes.map((story) => {
        const isSelected = selected === story.id;
        const Icon = story.icon;

        return (
          <motion.button
            key={story.id}
            onClick={() => !disabled && onSelect(story.id)}
            disabled={disabled}
            whileHover={{ scale: disabled ? 1 : 1.02 }}
            whileTap={{ scale: disabled ? 1 : 0.98 }}
            className={cn(
              'relative p-6 rounded-xl border-2 text-left transition-all duration-200',
              isSelected
                ? 'border-primary bg-gradient-to-br ' + story.gradient
                : 'border-muted hover:border-primary/50 hover:bg-muted/50',
              disabled && 'opacity-60 cursor-not-allowed'
            )}
          >
            {isSelected && (
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                className="absolute top-3 right-3"
              >
                <div className="w-6 h-6 rounded-full bg-primary flex items-center justify-center">
                  <Check className="h-4 w-4 text-primary-foreground" />
                </div>
              </motion.div>
            )}

            <Icon className={cn('h-8 w-8 mb-3', story.color)} />
            <h3 className="font-semibold text-lg mb-1">{story.name}</h3>
            <p className="text-sm text-muted-foreground">{story.description}</p>
          </motion.button>
        );
      })}
    </div>
  );
}
