'use client';

import { useState } from 'react';
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import Sidebar from '@/components/Layout/Sidebar';
import MobileHeader from '@/components/Layout/MobileHeader';

const inter = Inter({ subsets: ['latin'] });

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

    return (
        <html lang="id">
            <head>
                <title>DIGIRE - Digital Reputation Dashboard</title>
                <meta name="description" content="Digital Reputation monitoring for Pos Indonesia - Track Google Maps ratings and reviews for Kantor Pos outlets." />
                <meta name="keywords" content="Pos Indonesia, Digital Reputation, Google Reviews, Kantor Pos, Bandung" />
            </head>
            <body className={inter.className}>
                <div className="min-h-screen bg-gray-50">
                    {/* Desktop Sidebar */}
                    <Sidebar />

                    {/* Mobile Sidebar */}
                    <Sidebar
                        isOpen={mobileMenuOpen}
                        onClose={() => setMobileMenuOpen(false)}
                        isMobile={true}
                    />

                    {/* Mobile Header */}
                    <MobileHeader onMenuClick={() => setMobileMenuOpen(true)} />

                    {/* Main Content */}
                    <main className="lg:pl-72">
                        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                            {children}
                        </div>
                    </main>

                    {/* Footer */}
                    <footer className="lg:pl-72 bg-white border-t border-gray-200 mt-auto">
                        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
                            <p className="text-center text-sm text-gray-500">
                                © {new Date().getFullYear()} DIGIRE - Digital Reputation. Pos Indonesia.
                            </p>
                        </div>
                    </footer>
                </div>
            </body>
        </html>
    );
}
