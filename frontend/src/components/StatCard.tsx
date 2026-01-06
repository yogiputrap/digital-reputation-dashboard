import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';
import { ReactNode } from 'react';

interface StatCardProps {
    title: string;
    value: string | number;
    subtitle?: string;
    icon?: ReactNode;
    trend?: {
        value: number;
        isPositive: boolean;
    };
    accentColor?: 'primary' | 'accent' | 'green' | 'yellow' | 'red';
}

export function StatCard({
    title,
    value,
    subtitle,
    icon,
    trend,
    accentColor = 'primary',
}: StatCardProps) {
    const accentClasses = {
        primary: 'bg-primary text-white',
        accent: 'bg-accent text-white',
        green: 'bg-green-500 text-white',
        yellow: 'bg-yellow-500 text-white',
        red: 'bg-red-500 text-white',
    };

    return (
        <Card className="hover:shadow-md transition-all duration-200">
            <CardContent className="p-6">
                <div className="flex items-start justify-between">
                    <div className="flex-1">
                        <p className="text-sm font-medium text-muted-foreground">{title}</p>
                        <p className="mt-2 text-3xl font-bold text-primary">{value}</p>
                        {subtitle && <p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>}
                        {trend && (
                            <div className="mt-2 flex items-center">
                                <span
                                    className={cn(
                                        'text-sm font-medium',
                                        trend.isPositive ? 'text-green-600' : 'text-red-600'
                                    )}
                                >
                                    {trend.isPositive ? '↑' : '↓'} {Math.abs(trend.value)}%
                                </span>
                                <span className="ml-1 text-xs text-muted-foreground">vs yesterday</span>
                            </div>
                        )}
                    </div>
                    {icon && (
                        <div
                            className={cn(
                                'w-12 h-12 rounded-lg flex items-center justify-center shadow-sm',
                                accentClasses[accentColor]
                            )}
                        >
                            {icon}
                        </div>
                    )}
                </div>
            </CardContent>
        </Card>
    );
}
