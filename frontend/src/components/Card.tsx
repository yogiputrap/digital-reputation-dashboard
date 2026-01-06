import { ReactNode } from 'react';

interface CardProps {
    children: ReactNode;
    className?: string;
    hover?: boolean;
}

export function Card({ children, className = '', hover = false }: CardProps) {
    return (
        <div
            className={`bg-white rounded-xl shadow-sm border border-gray-100 ${hover ? 'card-hover cursor-pointer' : ''
                } ${className}`}
        >
            {children}
        </div>
    );
}

interface CardHeaderProps {
    title: string;
    subtitle?: string;
    action?: ReactNode;
}

export function CardHeader({ title, subtitle, action }: CardHeaderProps) {
    return (
        <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
            <div>
                <h3 className="text-lg font-semibold text-primary">{title}</h3>
                {subtitle && <p className="text-sm text-gray-500 mt-0.5">{subtitle}</p>}
            </div>
            {action && <div>{action}</div>}
        </div>
    );
}

interface CardContentProps {
    children: ReactNode;
    className?: string;
}

export function CardContent({ children, className = '' }: CardContentProps) {
    return <div className={`p-6 ${className}`}>{children}</div>;
}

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
        <Card hover>
            <CardContent>
                <div className="flex items-start justify-between">
                    <div>
                        <p className="text-sm font-medium text-gray-500">{title}</p>
                        <p className="mt-2 text-3xl font-bold text-primary">{value}</p>
                        {subtitle && <p className="mt-1 text-sm text-gray-500">{subtitle}</p>}
                        {trend && (
                            <div className="mt-2 flex items-center">
                                <span
                                    className={`text-sm font-medium ${trend.isPositive ? 'text-green-600' : 'text-red-600'
                                        }`}
                                >
                                    {trend.isPositive ? '↑' : '↓'} {Math.abs(trend.value)}%
                                </span>
                                <span className="ml-1 text-xs text-gray-500">vs yesterday</span>
                            </div>
                        )}
                    </div>
                    {icon && (
                        <div
                            className={`w-12 h-12 rounded-lg flex items-center justify-center ${accentClasses[accentColor]}`}
                        >
                            {icon}
                        </div>
                    )}
                </div>
            </CardContent>
        </Card>
    );
}
