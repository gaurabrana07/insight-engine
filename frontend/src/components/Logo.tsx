import { Sparkles } from 'lucide-react';
import { cn } from '@/lib/utils';

interface LogoProps {
  className?: string;
  size?: 'sm' | 'md' | 'lg';
}

export function Logo({ className, size = 'md' }: LogoProps) {
  const sizes = {
    sm: { icon: 'h-6 w-6', text: 'text-lg' },
    md: { icon: 'h-8 w-8', text: 'text-xl' },
    lg: { icon: 'h-10 w-10', text: 'text-2xl' },
  };

  return (
    <div className={cn('flex items-center gap-2', className)}>
      <div
        className={cn(
          'rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center',
          sizes[size].icon
        )}
      >
        <Sparkles className="h-5 w-5 text-white" />
      </div>
      <span
        className={cn(
          'font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent',
          sizes[size].text
        )}
      >
        InsightEngine
      </span>
    </div>
  );
}
