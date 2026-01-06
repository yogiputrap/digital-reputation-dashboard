'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { StatCard } from '@/components/StatCard';
import { DataTable } from '@/components/DataTable';
import { LineChart } from '@/components/Charts/LineChart';
import { RatingStars } from '@/components/RatingBadge';
import {
    fetchOverviewDaily,
    fetchOverviewTrend,
    scanOutlets,
    refreshReviews,
    OverviewDaily,
    OverviewTrend,
} from '@/lib/api';
import { RefreshCw, Building2, MessageSquare, Star } from 'lucide-react';

export default function OverviewPage() {
    const [date, setDate] = useState<string>(new Date().toISOString().split('T')[0]);
    const [overview, setOverview] = useState<OverviewDaily | null>(null);
    const [trend, setTrend] = useState<OverviewTrend | null>(null);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        loadData();
    }, [date]);

    async function loadData() {
        setLoading(true);
        setError(null);
        try {
            const [overviewData, trendData] = await Promise.all([
                fetchOverviewDaily(date),
                fetchOverviewTrend(),
            ]);
            setOverview(overviewData);
            setTrend(trendData);
        } catch (err) {
            console.error('Failed to load data:', err);
            setError('Failed to load data. Make sure the backend is running.');
        } finally {
            setLoading(false);
        }
    }

    async function handleScan() {
        setRefreshing(true);
        try {
            await scanOutlets();
            await refreshReviews();
            await loadData();
            alert('Scan and refresh completed!');
        } catch (err) {
            console.error('Scan failed:', err);
            alert('Scan failed. Check console for details.');
        } finally {
            setRefreshing(false);
        }
    }

    if (error) {
        return (
            <div className="space-y-6 animate-fade-in">
                <Card className="border-red-200 bg-red-50">
                    <CardHeader>
                        <CardTitle className="text-red-800">Connection Error</CardTitle>
                        <CardDescription className="text-red-600">{error}</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                        <div className="text-sm text-gray-700 space-y-2">
                            <p className="font-medium">To initialize the demo:</p>
                            <ol className="list-decimal list-inside space-y-1 ml-2">
                                <li>Start the backend: <code className="bg-white px-2 py-1 rounded text-xs">cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload</code></li>
                                <li>Click the button below to scan outlets and fetch reviews</li>
                            </ol>
                        </div>
                        <Button
                            onClick={handleScan}
                            disabled={refreshing}
                            variant="accent"
                            className="w-full sm:w-auto"
                        >
                            {refreshing ? (
                                <>
                                    <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                                    Initializing...
                                </>
                            ) : (
                                'Initialize Demo Data'
                            )}
                        </Button>
                    </CardContent>
                </Card>
            </div>
        );
    }

    const topOutletsColumns = [
        {
            key: 'name',
            header: 'Outlet Name',
            render: (item: { id: string; name: string }) => (
                <Link href={`/outlets/${item.id}`} className="text-primary hover:underline font-medium">
                    {item.name}
                </Link>
            ),
        },
        {
            key: 'avg_rating',
            header: 'Avg Rating',
            render: (item: { avg_rating: number }) => <RatingStars rating={item.avg_rating} size="sm" />,
        },
        {
            key: 'total_reviews',
            header: 'Total Reviews',
        },
        {
            key: 'new_reviews',
            header: 'New Today',
            render: (item: { new_reviews: number }) => (
                <span className={`font-medium ${item.new_reviews > 0 ? 'text-accent' : 'text-gray-500'}`}>
                    {item.new_reviews > 0 ? `+${item.new_reviews}` : '0'}
                </span>
            ),
        },
    ];

    const alertColumns = [
        {
            key: 'name',
            header: 'Outlet Name',
            render: (item: { id: string; name: string }) => (
                <Link href={`/outlets/${item.id}`} className="text-primary hover:underline font-medium">
                    {item.name}
                </Link>
            ),
        },
        {
            key: 'new_negatives_today',
            header: 'New Negatives',
            render: (item: { new_negatives_today: number }) => (
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-sm font-medium bg-red-100 text-red-800">
                    {item.new_negatives_today} ⚠️
                </span>
            ),
        },
        {
            key: 'avg_rating',
            header: 'Avg Rating',
            render: (item: { avg_rating: number }) => (
                <span className={`font-medium ${item.avg_rating < 3 ? 'text-red-600' : 'text-gray-600'}`}>
                    {item.avg_rating.toFixed(1)}
                </span>
            ),
        },
    ];

    const trendChartData =
        trend?.data.map((d) => ({
            date: d.date,
            value: d.new_reviews,
        })) || [];

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Header */}
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                    <h1 className="text-3xl font-bold text-primary">Overview Dashboard</h1>
                    <p className="text-muted-foreground mt-1">Bandung Kantor Pos Digital Reputation</p>
                </div>
                <div className="flex items-center gap-3">
                    <Input
                        type="date"
                        value={date}
                        onChange={(e) => setDate(e.target.value)}
                        className="w-auto"
                    />
                    <Button
                        onClick={handleScan}
                        disabled={refreshing}
                        variant="accent"
                    >
                        {refreshing ? (
                            <>
                                <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                                Refreshing...
                            </>
                        ) : (
                            <>
                                <RefreshCw className="mr-2 h-4 w-4" />
                                Refresh
                            </>
                        )}
                    </Button>
                </div>
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <StatCard
                    title="Total Outlets Monitored"
                    value={loading ? '...' : overview?.number_of_outlets || 0}
                    icon={<Building2 className="h-6 w-6" />}
                    accentColor="primary"
                />
                <StatCard
                    title="New Reviews Today"
                    value={loading ? '...' : overview?.new_reviews_today || 0}
                    icon={<MessageSquare className="h-6 w-6" />}
                    accentColor="accent"
                />
                <StatCard
                    title="Average Rating"
                    value={loading ? '...' : overview?.avg_rating_today?.toFixed(1) || '0.0'}
                    subtitle="Across all outlets"
                    icon={<Star className="h-6 w-6" />}
                    accentColor="primary"
                />
            </div>

            {/* Charts and Tables */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* New Reviews Trend Chart */}
                <Card>
                    <CardHeader>
                        <CardTitle>New Reviews Trend</CardTitle>
                        <CardDescription>Last 14 days</CardDescription>
                    </CardHeader>
                    <CardContent>
                        {loading ? (
                            <div className="h-[300px] flex items-center justify-center">
                                <div className="text-center">
                                    <RefreshCw className="h-8 w-8 animate-spin text-primary mx-auto mb-2" />
                                    <p className="text-sm text-muted-foreground">Loading chart...</p>
                                </div>
                            </div>
                        ) : (
                            <LineChart
                                data={trendChartData}
                                color="#ED482C"
                                legendLabel="New Reviews"
                                height={300}
                            />
                        )}
                    </CardContent>
                </Card>

                {/* Top Outlets by Rating */}
                <Card>
                    <CardHeader>
                        <CardTitle>Top Outlets by Rating</CardTitle>
                        <CardDescription>Best performing outlets</CardDescription>
                    </CardHeader>
                    <CardContent className="p-0">
                        <DataTable
                            columns={topOutletsColumns}
                            data={(overview?.top_5_outlets_by_rating || []) as Array<{ id: string; name: string; avg_rating: number; total_reviews: number; new_reviews: number }>}
                            loading={loading}
                            emptyMessage="No outlet data available"
                        />
                    </CardContent>
                </Card>
            </div>

            {/* Alerts Table */}
            <Card className="border-red-200">
                <CardHeader>
                    <div className="flex items-center justify-between">
                        <div>
                            <CardTitle className="flex items-center gap-2">
                                ⚠️ Alert: Outlets with New Negative Reviews
                            </CardTitle>
                            <CardDescription>Requires attention</CardDescription>
                        </div>
                        <span className="text-xs bg-red-100 text-red-800 px-3 py-1.5 rounded-full font-medium">
                            {overview?.top_5_outlets_by_negative_reviews?.length || 0} outlets
                        </span>
                    </div>
                </CardHeader>
                <CardContent className="p-0">
                    <DataTable
                        columns={alertColumns}
                        data={(overview?.top_5_outlets_by_negative_reviews || []) as Array<{ id: string; name: string; new_negatives_today: number; avg_rating: number }>}
                        loading={loading}
                        emptyMessage="No negative reviews today 🎉"
                    />
                </CardContent>
            </Card>
        </div>
    );
}
