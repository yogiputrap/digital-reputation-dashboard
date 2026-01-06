'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from '@/components/ui/select';
import { DataTable } from '@/components/DataTable';
import { RatingStars } from '@/components/RatingBadge';
import { fetchOutlets, deleteOutlet, refreshOutletReviews, Outlet, formatDateTime } from '@/lib/api';
import { Search, RefreshCw, Trash2 } from 'lucide-react';

export default function OutletsPage() {
    const router = useRouter();
    const [outlets, setOutlets] = useState<Outlet[]>([]);
    const [total, setTotal] = useState(0);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [minRating, setMinRating] = useState<string>('');
    const [error, setError] = useState<string | null>(null);
    const [refreshingId, setRefreshingId] = useState<string | null>(null);
    const [deletingId, setDeletingId] = useState<string | null>(null);
    const [selectedOutlets, setSelectedOutlets] = useState<Set<string>>(new Set());
    const [bulkDeleting, setBulkDeleting] = useState(false);

    useEffect(() => {
        loadOutlets();
    }, [minRating]);

    async function loadOutlets() {
        setLoading(true);
        setError(null);
        try {
            const data = await fetchOutlets({
                search: search || undefined,
                min_rating: minRating ? parseFloat(minRating) : undefined,
            });
            setOutlets(data.outlets);
            setTotal(data.total);
        } catch (err) {
            console.error('Failed to load outlets:', err);
            setError('Failed to load outlets. Make sure the backend is running.');
        } finally {
            setLoading(false);
        }
    }

    function handleSearch(e: React.FormEvent) {
        e.preventDefault();
        loadOutlets();
    }

    async function handleRefresh(outletId: string, event?: React.MouseEvent) {
        // Stop event propagation to prevent row click
        if (event) {
            event.stopPropagation();
        }

        setRefreshingId(outletId);
        try {
            await refreshOutletReviews(outletId);
            await loadOutlets(); // Reload to get updated data
        } catch (err) {
            console.error('Failed to refresh reviews:', err);
            alert('Failed to refresh reviews. Please try again.');
        } finally {
            setRefreshingId(null);
        }
    }

    async function handleDelete(outletId: string, outletName: string, event?: React.MouseEvent) {
        // Stop event propagation to prevent row click
        if (event) {
            event.stopPropagation();
        }

        if (!confirm(`Are you sure you want to delete "${outletName}"?`)) {
            return;
        }

        setDeletingId(outletId);
        try {
            await deleteOutlet(outletId);
            await loadOutlets(); // Reload to update list
        } catch (err) {
            console.error('Failed to delete outlet:', err);
            alert('Failed to delete outlet. Please try again.');
        } finally {
            setDeletingId(null);
        }
    }

    function toggleSelectOutlet(outletId: string) {
        const newSet = new Set(selectedOutlets);
        if (newSet.has(outletId)) {
            newSet.delete(outletId);
        } else {
            newSet.add(outletId);
        }
        setSelectedOutlets(newSet);
    }

    function selectAllOutlets() {
        const allIds = outlets.map(o => o.id);
        setSelectedOutlets(new Set(allIds));
    }

    function deselectAllOutlets() {
        setSelectedOutlets(new Set());
    }

    async function handleBulkDelete() {
        if (selectedOutlets.size === 0) {
            alert('Please select at least one outlet to delete');
            return;
        }

        if (!confirm(`Are you sure you want to delete ${selectedOutlets.size} outlet(s)?`)) {
            return;
        }

        setBulkDeleting(true);
        try {
            // Delete all selected outlets
            const deletePromises = Array.from(selectedOutlets).map(id => deleteOutlet(id));
            await Promise.all(deletePromises);

            setSelectedOutlets(new Set());
            await loadOutlets(); // Reload to update list
        } catch (err) {
            console.error('Failed to delete outlets:', err);
            alert('Failed to delete some outlets. Please try again.');
        } finally {
            setBulkDeleting(false);
        }
    }

    const columns = [
        {
            key: 'select',
            header: '',
            render: (outlet: Outlet) => (
                <input
                    type="checkbox"
                    checked={selectedOutlets.has(outlet.id)}
                    onChange={(e) => {
                        e.stopPropagation();
                        toggleSelectOutlet(outlet.id);
                    }}
                    className="w-4 h-4 text-primary rounded border-gray-300 focus:ring-primary cursor-pointer"
                />
            ),
        },
        {
            key: 'name',
            header: 'Outlet Name',
            render: (outlet: Outlet) => (
                <div>
                    <Link
                        href={`/outlets/${outlet.id}`}
                        className="font-medium text-primary hover:underline"
                    >
                        {outlet.name}
                    </Link>
                    {outlet.branch_code && (
                        <span className="ml-2 text-xs text-muted-foreground">({outlet.branch_code})</span>
                    )}
                </div>
            ),
        },
        {
            key: 'address',
            header: 'Address',
            render: (outlet: Outlet) => (
                <div className="max-w-xs truncate text-muted-foreground text-sm" title={outlet.address}>
                    {outlet.address || '-'}
                </div>
            ),
        },
        {
            key: 'city',
            header: 'City',
        },
        {
            key: 'avg_rating',
            header: 'Avg Rating',
            render: (outlet: Outlet) =>
                outlet.avg_rating ? (
                    <RatingStars rating={outlet.avg_rating} size="sm" />
                ) : (
                    <span className="text-muted-foreground text-sm">No data</span>
                ),
        },
        {
            key: 'total_reviews',
            header: 'Total Reviews',
            render: (outlet: Outlet) => (
                <span className="font-medium text-sm">{outlet.total_reviews || 0}</span>
            ),
        },
        {
            key: 'last_review_time',
            header: 'Status',
            render: (outlet: Outlet) => {
                const rating = outlet.avg_rating || 0;
                let label = "Bad";
                let colorClass = "bg-red-100 text-red-700 border-red-200";

                if (outlet.avg_rating === undefined || outlet.avg_rating === null) {
                    return <span className="text-muted-foreground text-sm">-</span>;
                }

                if (rating >= 4.5) {
                    label = "Excellent";
                    colorClass = "bg-emerald-100 text-emerald-700 border-emerald-200";
                } else if (rating >= 3.5) {
                    label = "Good";
                    colorClass = "bg-blue-100 text-blue-700 border-blue-200";
                } else if (rating >= 2.5) {
                    label = "Cukup";
                    colorClass = "bg-yellow-100 text-yellow-700 border-yellow-200";
                }

                return (
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${colorClass}`}>
                        {label}
                    </span>
                );
            },
        },
        {
            key: 'actions',
            header: 'Actions',
            render: (outlet: Outlet) => (
                <div className="flex items-center gap-2">
                    <Button
                        variant="ghost"
                        size="sm"
                        onClick={(e) => handleRefresh(outlet.id, e)}
                        disabled={refreshingId === outlet.id || deletingId === outlet.id}
                        className="h-8 px-2"
                    >
                        <RefreshCw className={`h-4 w-4 ${refreshingId === outlet.id ? 'animate-spin' : ''}`} />
                    </Button>
                    <Button
                        variant="ghost"
                        size="sm"
                        onClick={(e) => handleDelete(outlet.id, outlet.name, e)}
                        disabled={refreshingId === outlet.id || deletingId === outlet.id}
                        className="h-8 px-2 text-red-600 hover:text-red-700 hover:bg-red-50"
                    >
                        <Trash2 className="h-4 w-4" />
                    </Button>
                </div>
            ),
        },
    ];

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Header */}
            <div>
                <h1 className="text-3xl font-bold text-primary">Outlets</h1>
                <p className="text-muted-foreground mt-1">
                    All monitored Kantor Pos outlets in Bandung
                </p>
            </div>

            {/* Filters */}
            <Card>
                <CardContent className="pt-6">
                    <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-4">
                        <div className="flex-1">
                            <Input
                                id="search"
                                type="text"
                                placeholder="Search by name or address..."
                                value={search}
                                onChange={(e) => setSearch(e.target.value)}
                            />
                        </div>
                        <div className="sm:w-48">
                            <Select value={minRating} onValueChange={setMinRating}>
                                <SelectTrigger>
                                    <SelectValue placeholder="All Ratings" />
                                </SelectTrigger>
                                <SelectContent>
                                    <SelectItem value="_all">All Ratings</SelectItem>
                                    <SelectItem value="4">4+ Stars</SelectItem>
                                    <SelectItem value="3">3+ Stars</SelectItem>
                                    <SelectItem value="2">2+ Stars</SelectItem>
                                </SelectContent>
                            </Select>
                        </div>
                        <Button type="submit" className="sm:w-auto">
                            <Search className="mr-2 h-4 w-4" />
                            Search
                        </Button>
                    </form>
                </CardContent>
            </Card>

            {/* Error State */}
            {error && (
                <Card className="border-red-200 bg-red-50">
                    <CardContent className="pt-6">
                        <p className="text-red-700">{error}</p>
                    </CardContent>
                </Card>
            )}

            {/* Results */}
            <Card>
                <CardHeader>
                    <div className="flex items-center justify-between">
                        <div>
                            <CardTitle>Outlet List</CardTitle>
                            <CardDescription>{total} outlets found</CardDescription>
                        </div>
                        {outlets.length > 0 && (
                            <div className="flex items-center gap-2">
                                {selectedOutlets.size > 0 && (
                                    <>
                                        <span className="text-sm text-muted-foreground">
                                            {selectedOutlets.size} selected
                                        </span>
                                        <Button
                                            variant="destructive"
                                            size="sm"
                                            onClick={handleBulkDelete}
                                            disabled={bulkDeleting}
                                        >
                                            <Trash2 className="mr-2 h-4 w-4" />
                                            {bulkDeleting ? 'Deleting...' : 'Delete Selected'}
                                        </Button>
                                    </>
                                )}
                                <Button
                                    variant="ghost"
                                    size="sm"
                                    onClick={selectedOutlets.size === outlets.length ? deselectAllOutlets : selectAllOutlets}
                                >
                                    {selectedOutlets.size === outlets.length ? 'Deselect All' : 'Select All'}
                                </Button>
                            </div>
                        )}
                    </div>
                </CardHeader>
                <CardContent className="p-0">
                    <DataTable
                        columns={columns}
                        data={outlets}
                        loading={loading}
                        onRowClick={(outlet) => router.push(`/outlets/${outlet.id}`)}
                        emptyMessage="No outlets found. Try adjusting your search criteria."
                    />
                </CardContent>
            </Card>
        </div>
    );
}
