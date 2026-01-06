'use client';

import { Menu } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface MobileHeaderProps {
    onMenuClick: () => void;
}

export default function MobileHeader({ onMenuClick }: MobileHeaderProps) {
    return (
        <header className="lg:hidden sticky top-0 z-30 glass-effect-strong shadow-sm">
            <div className="flex items-center justify-between px-4 py-3">
                <div className="flex items-center space-x-3">
                    <Button
                        variant="ghost"
                        size="icon"
                        onClick={onMenuClick}
                        className="lg:hidden"
                    >
                        <Menu className="h-6 w-6 text-primary" />
                        <span className="sr-only">Open menu</span>
                    </Button>
                    <div className="flex items-center space-x-2">
                        <div className="w-8 h-8 bg-gradient-to-br from-primary to-primary-400 rounded-lg flex items-center justify-center">
                            <span className="text-white font-bold text-sm">D</span>
                        </div>
                        <span className="text-lg font-bold text-primary">DIGIRE</span>
                    </div>
                </div>
                <div className="flex items-center space-x-2 px-3 py-1.5 rounded-full bg-primary/10">
                    <span className="text-sm">📍</span>
                    <span className="text-xs font-medium text-primary">Bandung</span>
                </div>
            </div>
        </header>
    );
}
