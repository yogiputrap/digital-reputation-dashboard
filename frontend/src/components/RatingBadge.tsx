import { Badge } from '@/components/ui/badge';
import { Star } from 'lucide-react';
import { cn } from '@/lib/utils';

interface RatingStarsProps {
    rating: number;
    size?: 'sm' | 'md' | 'lg';
    showNumber?: boolean;
}

export function RatingStars({ rating, size = 'md', showNumber = true }: RatingStarsProps) {
    const sizeClasses = {
        sm: 'text-xs',
        md: 'text-sm',
        lg: 'text-base',
    };

    const starSizes = {
        sm: 'h-3 w-3',
        md: 'h-4 w-4',
        lg: 'h-5 w-5',
    };

    const fullStars = Math.floor(rating);
    const partialStar = rating % 1;
    const emptyStars = 5 - Math.ceil(rating);

    return (
        <div className="flex items-center gap-1">
            <div className="flex items-center">
                {Array.from({ length: fullStars }).map((_, i) => (
                    <Star
                        key={`full-${i}`}
                        className={cn(starSizes[size], 'fill-yellow-400 text-yellow-400')}
                    />
                ))}
                {partialStar > 0 && (
                    <div className="relative">
                        <Star className={cn(starSizes[size], 'text-gray-300')} />
                        <div
                            className="absolute top-0 left-0 overflow-hidden"
                            style={{ width: `${partialStar * 100}%` }}
                        >
                            <Star className={cn(starSizes[size], 'fill-yellow-400 text-yellow-400')} />
                        </div>
                    </div>
                )}
                {Array.from({ length: emptyStars }).map((_, i) => (
                    <Star
                        key={`empty-${i}`}
                        className={cn(starSizes[size], 'text-gray-300')}
                    />
                ))}
            </div>
            {showNumber && (
                <span className={cn('font-medium text-gray-700', sizeClasses[size])}>
                    {rating.toFixed(1)}
                </span>
            )}
        </div>
    );
}

interface RatingBadgeProps {
    rating: number;
}

export function RatingBadge({ rating }: RatingBadgeProps) {
    let variant: 'success' | 'warning' | 'destructive' = 'success';

    if (rating < 3) {
        variant = 'destructive';
    } else if (rating < 4) {
        variant = 'warning';
    }

    return (
        <Badge variant={variant} className="font-semibold">
            ⭐ {rating.toFixed(1)}
        </Badge>
    );
}
