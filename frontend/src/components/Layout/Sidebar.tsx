'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Home, Building2, Search, X } from 'lucide-react';
import { cn } from '@/lib/utils';

interface SidebarProps {
    isOpen?: boolean;
    onClose?: () => void;
    isMobile?: boolean;
}

const navigation = [
    { name: 'Overview', href: '/', icon: Home },
    { name: 'Outlets', href: '/outlets', icon: Building2 },
    { name: 'Discover', href: '/discover', icon: Search },
];

export default function Sidebar({ isOpen = true, onClose, isMobile = false }: SidebarProps) {
    const pathname = usePathname();

    const sidebarContent = (
        <div className="flex h-full flex-col">
            {/* Logo and Brand */}
            <div className="flex items-center justify-between p-6 border-b border-gray-200">
                <Link href="/" className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-gradient-to-br from-primary to-primary-400 rounded-lg flex items-center justify-center shadow-md">
                        <span className="text-white font-bold text-lg">D</span>
                    </div>
                    <div className="flex flex-col">
                        <span className="text-xl font-bold text-primary tracking-tight">DIGIRE</span>
                        <span className="text-xs text-muted-foreground -mt-1">Digital Reputation</span>
                    </div>
                </Link>
                {isMobile && onClose && (
                    <button
                        onClick={onClose}
                        className="lg:hidden p-2 rounded-md hover:bg-gray-100 transition-colors"
                    >
                        <X className="h-5 w-5 text-gray-600" />
                    </button>
                )}
            </div>

            {/* Navigation Links */}
            <nav className="flex-1 px-4 py-6 space-y-2">
                {navigation.map((item) => {
                    const isActive = pathname === item.href;
                    const Icon = item.icon;
                    return (
                        <Link
                            key={item.name}
                            href={item.href}
                            onClick={isMobile ? onClose : undefined}
                            className={cn(
                                'flex items-center space-x-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200',
                                isActive
                                    ? 'bg-primary text-white shadow-md'
                                    : 'text-gray-700 hover:bg-gray-100 hover:text-primary'
                            )}
                        >
                            <Icon className={cn('h-5 w-5', isActive ? 'text-white' : 'text-gray-500')} />
                            <span>{item.name}</span>
                        </Link>
                    );
                })}
            </nav>

            {/* Footer - Location */}
            <div className="p-6 border-t border-gray-200">
                <div className="flex items-center justify-center space-x-2 px-4 py-2 rounded-lg bg-gradient-to-r from-primary/10 to-accent/10">
                    <span className="text-lg">📍</span>
                    <span className="text-sm font-medium text-primary">Bandung</span>
                </div>
            </div>
        </div>
    );

    if (isMobile) {
        return (
            <>
                {/* Overlay */}
                {isOpen && (
                    <div
                        className="fixed inset-0 bg-black/50 z-40 lg:hidden"
                        onClick={onClose}
                    />
                )}

                {/* Mobile Sidebar */}
                <aside
                    className={cn(
                        'fixed top-0 left-0 z-50 h-full w-72 bg-white shadow-2xl transform transition-transform duration-300 ease-in-out lg:hidden',
                        isOpen ? 'translate-x-0' : '-translate-x-full'
                    )}
                >
                    {sidebarContent}
                </aside>
            </>
        );
    }

    // Desktop Sidebar
    return (
        <aside className="hidden lg:flex lg:flex-col lg:w-72 lg:fixed lg:inset-y-0 glass-sidebar shadow-xl z-30">
            {sidebarContent}
        </aside>
    );
}
