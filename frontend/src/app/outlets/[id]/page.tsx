'use client';

import { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { StatCard } from '@/components/StatCard';
import { LineChart } from '@/components/Charts/LineChart';
import { BarChart } from '@/components/Charts/BarChart';
import { RatingBadge, RatingStars } from '@/components/RatingBadge';
import {
    fetchOutlet,
    fetchOutletStats,
    Outlet,
    Review,
    OutletStats,
    formatDateTime,
} from '@/lib/api';
import { ArrowLeft, MapPin, ExternalLink, RefreshCw } from 'lucide-react';

export default function OutletDetailPage() {
    const params = useParams();
    const outletId = params.id as string;

    const [outlet, setOutlet] = useState<(Outlet & { reviews: Review[] }) | null>(null);
    const [stats, setStats] = useState<OutletStats | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        loadData();
    }, [outletId]);

    async function loadData() {
        setLoading(true);
        setError(null);
        try {
            const [outletData, statsData] = await Promise.all([
                fetchOutlet(outletId),
                fetchOutletStats(outletId),
            ]);
            setOutlet(outletData);
            setStats(statsData);
        } catch (err) {
            console.error('Failed to load outlet:', err);
            setError('Failed to load outlet details.');
        } finally {
            setLoading(false);
        }
    }

    if (loading) {
        return (
            <div className="space-y-6 animate-fade-in">
                <div className="h-8 w-48 skeleton"></div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="h-32 skeleton rounded-xl"></div>
                    ))}
                </div>
            </div>
        );
    }

    if (error || !outlet) {
        return (
            <div className="space-y-6 animate-fade-in">
                <Card className="border-red-200 bg-red-50">
                    <CardHeader>
                        <CardTitle className="text-red-800">Error</CardTitle>
                        <CardDescription className="text-red-600">{error || 'Outlet not found'}</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <Button asChild>
                            <Link href="/outlets">
                                <ArrowLeft className="mr-2 h-4 w-4" />
                                Back to Outlets
                            </Link>
                        </Button>
                    </CardContent>
                </Card>
            </div>
        );
    }

    // Prepare chart data
    const ratingChartData =
        stats?.data.map((d) => ({
            date: d.date,
            value: d.avg_rating,
        })) || [];

    const reviewsChartData =
        stats?.data.map((d) => ({
            date: d.date,
            value: d.new_reviews,
        })) || [];

    // Calculate current stats from latest data point
    const latestStats = stats?.data[stats.data.length - 1];

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Breadcrumb */}
            <nav className="flex items-center gap-2 text-sm text-muted-foreground">
                <Link href="/outlets" className="hover:text-primary transition-colors">
                    Outlets
                </Link>
                <span>/</span>
                <span className="text-primary font-medium">{outlet.name}</span>
            </nav>

            {/* Header */}
            <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-6">
                <div className="flex-1">
                    <h1 className="text-3xl font-bold text-primary mb-2">{outlet.name}</h1>
                    {outlet.branch_code && (
                        <span className="inline-block px-3 py-1 bg-primary/10 text-primary text-sm font-medium rounded-full mb-3">
                            Branch Code: {outlet.branch_code}
                        </span>
                    )}
                    <div className="space-y-2">
                        <p className="text-muted-foreground flex items-start gap-2">
                            <MapPin className="h-5 w-5 mt-0.5 text-primary flex-shrink-0" />
                            <span>{outlet.address}</span>
                        </p>
                        <div className="flex items-center gap-4 text-sm">
                            <span className="text-muted-foreground">
                                📍 {outlet.city}, {outlet.province}
                            </span>
                            {outlet.latitude && outlet.longitude && (
                                <a
                                    href={`https://www.google.com/maps/search/?api=1&query=${outlet.latitude},${outlet.longitude}`}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-accent hover:underline font-medium inline-flex items-center gap-1"
                                >
                                    View on Maps
                                    <ExternalLink className="h-3 w-3" />
                                </a>
                            )}
                        </div>
                    </div>
                </div>
                {outlet.avg_rating && (
                    <Card className="bg-gradient-to-br from-primary to-primary-600 border-primary w-full lg:w-auto lg:min-w-[200px]">
                        <CardContent className="text-center text-white pt-6">
                            <div className="text-4xl font-bold mb-1">{outlet.avg_rating.toFixed(1)}</div>
                            <div className="text-primary-100 text-sm mb-2">Average Rating</div>
                            <div className="flex justify-center">
                                <RatingStars rating={outlet.avg_rating} size="sm" showNumber={false} />
                            </div>
                        </CardContent>
                    </Card>
                )}
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard
                    title="Total Reviews"
                    value={outlet.total_reviews || 0}
                    icon={<span className="text-2xl">📝</span>}
                    accentColor="primary"
                />
                <StatCard
                    title="Positive Reviews"
                    value={latestStats?.positive_reviews || 0}
                    subtitle="Rating 4-5 ★"
                    icon={<span className="text-2xl">😊</span>}
                    accentColor="green"
                />
                <StatCard
                    title="Neutral Reviews"
                    value={latestStats?.neutral_reviews || 0}
                    subtitle="Rating 3 ★"
                    icon={<span className="text-2xl">😐</span>}
                    accentColor="yellow"
                />
                <StatCard
                    title="Negative Reviews"
                    value={latestStats?.negative_reviews || 0}
                    subtitle="Rating 1-2 ★"
                    icon={<span className="text-2xl">😞</span>}
                    accentColor="red"
                />
            </div>

            {/* Charts */}
            <div className="hidden grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card>
                    <CardHeader>
                        <CardTitle>Daily Average Rating</CardTitle>
                        <CardDescription>Last 30 days</CardDescription>
                    </CardHeader>
                    <CardContent>
                        {ratingChartData.length > 0 ? (
                            <LineChart
                                data={ratingChartData}
                                color="#22325E"
                                legendLabel="Avg Rating"
                                yAxisDomain={[1, 5]}
                                formatTooltip={(val) => val.toFixed(2)}
                            />
                        ) : (
                            <div className="h-[300px] flex items-center justify-center">
                                <p className="text-muted-foreground">No data available</p>
                            </div>
                        )}
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader>
                        <CardTitle>New Reviews per Day</CardTitle>
                        <CardDescription>Last 30 days</CardDescription>
                    </CardHeader>
                    <CardContent>
                        {reviewsChartData.length > 0 ? (
                            <BarChart
                                data={reviewsChartData}
                                color="#ED482C"
                                legendLabel="New Reviews"
                            />
                        ) : (
                            <div className="h-[300px] flex items-center justify-center">
                                <p className="text-muted-foreground">No data available</p>
                            </div>
                        )}
                    </CardContent>
                </Card>
            </div>

            {/* Reviews List */}
            <Card>
                <CardHeader>
                    <CardTitle>Latest Reviews</CardTitle>
                    <CardDescription>{outlet.reviews?.length || 0} reviews</CardDescription>
                </CardHeader>
                <CardContent>
                    {outlet.reviews && outlet.reviews.length > 0 ? (
                        <div className="space-y-6">
                            {outlet.reviews.map((review) => (
                                <div
                                    key={review.id}
                                    className="border-b border-gray-100 pb-6 last:border-0 last:pb-0"
                                >
                                    <div className="flex items-start justify-between gap-4">
                                        <div className="flex items-start gap-3 flex-1">
                                            <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center text-primary font-semibold flex-shrink-0">
                                                {review.author_name?.charAt(0).toUpperCase() || '?'}
                                            </div>
                                            <div className="flex-1 min-w-0">
                                                <div className="font-semibold text-gray-900">
                                                    {review.author_name || 'Anonymous'}
                                                </div>
                                                <div className="text-sm text-muted-foreground">
                                                    {review.review_time
                                                        ? formatDateTime(review.review_time)
                                                        : 'Unknown date'}
                                                </div>
                                            </div>
                                        </div>
                                        <RatingBadge rating={review.rating} />
                                    </div>
                                    {review.text && (
                                        <p className="mt-3 text-gray-700 leading-relaxed pl-13">
                                            {review.text}
                                        </p>
                                    )}
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="text-center py-12">
                            <div className="text-5xl mb-3">📭</div>
                            <p className="text-muted-foreground">No reviews available</p>
                        </div>
                    )}
                </CardContent>
            </Card>
        </div>
    );
}
