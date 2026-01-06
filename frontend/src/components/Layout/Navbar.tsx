'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

export default function Navbar() {
    const pathname = usePathname();

    const navLinks = [
        { href: '/', label: 'Overview' },
        { href: '/outlets', label: 'Outlets' },
        { href: '/discover', label: 'Discover' },
    ];

    return (
        <nav className="bg-primary text-white shadow-lg">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-16">
                    {/* Logo and Brand */}
                    <div className="flex items-center space-x-3">
                        <div className="flex-shrink-0">
                            <div className="w-10 h-10 bg-accent rounded-lg flex items-center justify-center">
                                <span className="text-white font-bold text-lg">D</span>
                            </div>
                        </div>
                        <div>
                            <Link href="/" className="flex flex-col">
                                <span className="text-xl font-bold tracking-tight">DIGIRE</span>
                                <span className="text-xs text-primary-100 -mt-1">Digital Reputation</span>
                            </Link>
                        </div>
                    </div>

                    {/* Navigation Links */}
                    <div className="hidden md:block">
                        <div className="ml-10 flex items-baseline space-x-4">
                            {navLinks.map((link) => {
                                const isActive = pathname === link.href;
                                return (
                                    <Link
                                        key={link.href}
                                        href={link.href}
                                        className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${isActive
                                            ? 'bg-white/20 text-white'
                                            : 'text-primary-100 hover:bg-white/10 hover:text-white'
                                            }`}
                                    >
                                        {link.label}
                                    </Link>
                                );
                            })}
                        </div>
                    </div>

                    {/* Right side - City indicator */}
                    <div className="flex items-center">
                        <div className="bg-white/10 px-4 py-1.5 rounded-full">
                            <span className="text-sm font-medium">📍 Bandung</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Mobile Navigation */}
            <div className="md:hidden border-t border-white/10">
                <div className="px-2 pt-2 pb-3 space-y-1">
                    {navLinks.map((link) => {
                        const isActive = pathname === link.href;
                        return (
                            <Link
                                key={link.href}
                                href={link.href}
                                className={`block px-3 py-2 rounded-md text-base font-medium ${isActive
                                    ? 'bg-white/20 text-white'
                                    : 'text-primary-100 hover:bg-white/10 hover:text-white'
                                    }`}
                            >
                                {link.label}
                            </Link>
                        );
                    })}
                </div>
            </div>
        </nav>
    );
}
