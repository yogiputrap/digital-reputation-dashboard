'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { DataTable } from '@/components/DataTable';
import { RatingStars } from '@/components/RatingBadge';
import {
    discoverOutlets,
    claimOutlets,
    DiscoveredOutlet,
    DiscoveryResponse,
} from '@/lib/api';
import { Search, CheckCircle2, MapPin, ExternalLink, Loader2 } from 'lucide-react';

type SearchStep = {
    id: number;
    label: string;
    status: 'pending' | 'loading' | 'complete';
};

export default function DiscoverPage() {
    const [query, setQuery] = useState('Kantor Pos Bandung');
    const [loading, setLoading] = useState(false);
    const [claiming, setClaiming] = useState(false);
    const [result, setResult] = useState<DiscoveryResponse | null>(null);
    const [selectedOutlets, setSelectedOutlets] = useState<Set<string>>(new Set());
    const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
    const [searchSteps, setSearchSteps] = useState<SearchStep[]>([]);

    // Load state from session storage on mount
    useEffect(() => {
        const savedState = sessionStorage.getItem('DIGIRE_DISCOVER_STATE');
        if (savedState) {
            try {
                const parsed = JSON.parse(savedState);
                if (parsed.query) setQuery(parsed.query);
                if (parsed.result) setResult(parsed.result);
                if (parsed.selectedOutlets) setSelectedOutlets(new Set(parsed.selectedOutlets));
            } catch (e) {
                console.error("Failed to restore state", e);
            }
        }
    }, []);

    // Save state to session storage whenever relevant state changes
    useEffect(() => {
        if (result) {
            const stateToSave = {
                query,
                result,
                selectedOutlets: Array.from(selectedOutlets)
            };
            sessionStorage.setItem('DIGIRE_DISCOVER_STATE', JSON.stringify(stateToSave));
        }
    }, [result, query, selectedOutlets]);

    async function handleSearch() {
        setLoading(true);
        setMessage(null);
        setResult(null);

        // Initialize search steps
        const steps: SearchStep[] = [
            { id: 1, label: 'Membuka Google Maps', status: 'loading' },
            { id: 2, label: 'Mencari outlets', status: 'pending' },
            { id: 3, label: 'Mengumpulkan informasi', status: 'pending' },
            { id: 4, label: 'Memproses data', status: 'pending' },
        ];
        setSearchSteps(steps);

        try {
            if (!query.trim()) return;

            // Step 1: Opening Google Maps
            await new Promise(resolve => setTimeout(resolve, 800));
            setSearchSteps(prev => prev.map(s =>
                s.id === 1 ? { ...s, status: 'complete' } :
                    s.id === 2 ? { ...s, status: 'loading' } : s
            ));

            // Step 2: Searching outlets
            await new Promise(resolve => setTimeout(resolve, 600));
            setSearchSteps(prev => prev.map(s =>
                s.id === 2 ? { ...s, status: 'complete' } :
                    s.id === 3 ? { ...s, status: 'loading' } : s
            ));

            // Step 3: Gathering information (actual API call)
            const data = await discoverOutlets(query);

            setSearchSteps(prev => prev.map(s =>
                s.id === 3 ? { ...s, status: 'complete' } :
                    s.id === 4 ? { ...s, status: 'loading' } : s
            ));

            // Step 4: Processing data
            await new Promise(resolve => setTimeout(resolve, 500));
            setSearchSteps(prev => prev.map(s =>
                s.id === 4 ? { ...s, status: 'complete' } : s
            ));

            setResult(data);
            setSelectedOutlets(new Set());
        } catch (err) {
            console.error(err);
            setMessage({ type: 'error', text: 'Failed to search. Make sure the backend is running.' });
            setSearchSteps([]);
        } finally {
            setLoading(false);
            // Clear steps after a delay
            setTimeout(() => setSearchSteps([]), 2000);
        }
    }

    function toggleSelect(placeId: string) {
        const newSet = new Set(selectedOutlets);
        if (newSet.has(placeId)) {
            newSet.delete(placeId);
        } else {
            newSet.add(placeId);
        }
        setSelectedOutlets(newSet);
    }

    function selectAll() {
        if (!result) return;
        setSelectedOutlets(new Set(result.outlets.map(o => o.place_id)));
    }

    function deselectAll() {
        setSelectedOutlets(new Set());
    }

    async function handleClaim() {
        if (!result || selectedOutlets.size === 0) return;

        setClaiming(true);
        setMessage(null);

        try {
            const outletsToClaim = result.outlets.filter(o => selectedOutlets.has(o.place_id));
            const data = await claimOutlets(outletsToClaim);
            setMessage({
                type: 'success',
                text: `✅ ${data.claimed_count} outlets berhasil ditambahkan ke monitoring!`
            });
            setSelectedOutlets(new Set());
        } catch (err) {
            console.error(err);
            setMessage({ type: 'error', text: 'Failed to claim outlets' });
        } finally {
            setClaiming(false);
        }
    }

    const columns = [
        {
            key: 'select',
            header: '',
            render: (outlet: DiscoveredOutlet) => (
                <input
                    type="checkbox"
                    checked={selectedOutlets.has(outlet.place_id)}
                    onChange={() => toggleSelect(outlet.place_id)}
                    className="w-4 h-4 text-primary rounded border-gray-300 focus:ring-primary cursor-pointer"
                />
            ),
        },
        {
            key: 'name',
            header: 'Nama Outlet',
            render: (outlet: DiscoveredOutlet) => (
                <div>
                    <div className="font-medium text-primary">{outlet.name}</div>
                    {outlet.category && (
                        <Badge variant="secondary" className="mt-1 text-xs">
                            {outlet.category}
                        </Badge>
                    )}
                </div>
            ),
        },
        {
            key: 'address',
            header: 'Alamat',
            render: (outlet: DiscoveredOutlet) => (
                <div className="max-w-xs text-sm text-muted-foreground whitespace-normal" title={outlet.address}>
                    <MapPin className="h-3 w-3 inline mr-1" />
                    {outlet.address || '-'}
                </div>
            ),
        },
        {
            key: 'rating',
            header: 'Rating',
            render: (outlet: DiscoveredOutlet) =>
                outlet.rating ? (
                    <RatingStars rating={outlet.rating} size="sm" />
                ) : (
                    <span className="text-muted-foreground">-</span>
                ),
        },
        {
            key: 'total_reviews',
            header: 'Reviews',
            render: (outlet: DiscoveredOutlet) => (
                <span className="font-medium">{outlet.total_reviews || 0}</span>
            ),
        },
        {
            key: 'actions',
            header: 'Actions',
            render: (outlet: DiscoveredOutlet) =>
                outlet.url ? (
                    <a
                        href={outlet.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-accent hover:underline text-sm inline-flex items-center gap-1"
                    >
                        View Maps
                        <ExternalLink className="h-3 w-3" />
                    </a>
                ) : null,
        },
    ];

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Header */}
            <div>
                <h1 className="text-3xl font-bold text-primary">Discover Outlets</h1>
                <p className="text-muted-foreground mt-1">
                    Search Google Maps untuk menemukan Kantor Pos, lalu pilih outlet yang ingin dimonitor
                </p>
            </div>

            {/* Search */}
            <Card>
                <CardContent className="pt-6">
                    <div className="flex flex-col sm:flex-row gap-4">
                        <div className="flex-1">
                            <Input
                                type="text"
                                value={query}
                                onChange={(e) => setQuery(e.target.value)}
                                placeholder="Cari outlet di Google Maps..."
                                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                                disabled={loading}
                            />
                        </div>
                        <Button
                            onClick={handleSearch}
                            disabled={loading}
                            className="sm:w-auto"
                        >
                            {loading ? (
                                <>
                                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                    Searching...
                                </>
                            ) : (
                                <>
                                    <Search className="mr-2 h-4 w-4" />
                                    Search Google Maps
                                </>
                            )}
                        </Button>
                    </div>
                    <p className="mt-3 text-sm text-muted-foreground">
                        💡 Uses automatic search to find outlet on Google Maps
                    </p>
                </CardContent>
            </Card>

            {/* Progress Steps */}
            {searchSteps.length > 0 && (
                <Card className="border-primary/20 bg-gradient-to-br from-primary/5 to-accent/5">
                    <CardContent className="pt-6">
                        <div className="space-y-3">
                            {searchSteps.map((step) => (
                                <div
                                    key={step.id}
                                    className="flex items-center gap-3 p-3 rounded-lg bg-white/80 backdrop-blur transition-all duration-300"
                                >
                                    <div className="flex-shrink-0">
                                        {step.status === 'complete' ? (
                                            <div className="w-6 h-6 rounded-full bg-green-500 flex items-center justify-center">
                                                <CheckCircle2 className="h-4 w-4 text-white" />
                                            </div>
                                        ) : step.status === 'loading' ? (
                                            <div className="w-6 h-6 rounded-full bg-primary flex items-center justify-center">
                                                <Loader2 className="h-4 w-4 text-white animate-spin" />
                                            </div>
                                        ) : (
                                            <div className="w-6 h-6 rounded-full bg-gray-300 flex items-center justify-center">
                                                <div className="w-2 h-2 rounded-full bg-white" />
                                            </div>
                                        )}
                                    </div>
                                    <div className="flex-1">
                                        <p className={`text-sm font-medium transition-colors ${step.status === 'complete' ? 'text-green-700' :
                                            step.status === 'loading' ? 'text-primary' :
                                                'text-muted-foreground'
                                            }`}>
                                            {step.label}
                                        </p>
                                    </div>
                                    {step.status === 'loading' && (
                                        <div className="flex gap-1">
                                            <div className="w-1.5 h-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '0ms' }} />
                                            <div className="w-1.5 h-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '150ms' }} />
                                            <div className="w-1.5 h-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '300ms' }} />
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    </CardContent>
                </Card>
            )}

            {/* Message */}
            {message && (
                <Card className={message.type === 'success' ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'}>
                    <CardContent className="pt-6">
                        <p className={message.type === 'success' ? 'text-green-700' : 'text-red-700'}>
                            {message.text}
                        </p>
                    </CardContent>
                </Card>
            )}

            {/* Results */}
            {result && (
                <Card>
                    <CardHeader>
                        <div className="flex items-center justify-between">
                            <div>
                                <CardTitle>Hasil Pencarian: &quot;{result.query}&quot;</CardTitle>
                                <CardDescription>Ditemukan {result.total_found} outlet</CardDescription>
                            </div>
                            <div className="flex items-center gap-2">
                                <Button
                                    variant={selectedOutlets.size > 0 ? "default" : "ghost"}
                                    size="sm"
                                    onClick={selectAll}
                                    className={selectedOutlets.size > 0 ? "bg-primary text-white hover:bg-primary/90" : ""}
                                >
                                    Pilih Semua
                                </Button>
                                <span className="text-muted-foreground">|</span>
                                <Button variant="ghost" size="sm" onClick={deselectAll}>
                                    Batal Pilih
                                </Button>
                            </div>
                        </div>
                    </CardHeader>
                    <CardContent className="p-0">
                        <DataTable
                            columns={columns}
                            data={result.outlets.map(o => ({ ...o, id: o.place_id }))}
                            loading={loading}
                            emptyMessage="Tidak ada outlet ditemukan"
                        />
                    </CardContent>

                    {/* Claim Button */}
                    {result.outlets.length > 0 && (
                        <div className="px-6 py-4 bg-muted/50 border-t flex items-center justify-between">
                            <span className="text-sm text-muted-foreground">
                                <strong className="text-primary font-semibold">{selectedOutlets.size}</strong> outlet dipilih
                            </span>
                            <Button
                                onClick={handleClaim}
                                disabled={selectedOutlets.size === 0 || claiming}
                                variant="accent"
                            >
                                {claiming ? (
                                    <>
                                        <CheckCircle2 className="mr-2 h-4 w-4 animate-pulse" />
                                        Claiming...
                                    </>
                                ) : (
                                    <>
                                        <CheckCircle2 className="mr-2 h-4 w-4" />
                                        Claim {selectedOutlets.size} Outlets
                                    </>
                                )}
                            </Button>
                        </div>
                    )}
                </Card>
            )}

            {/* Instructions */}
            {!result && (
                <Card>
                    <CardContent className="pt-6">
                        <div className="text-center py-8 text-muted-foreground">
                            <div className="text-6xl mb-4">🗺️</div>
                            <h3 className="font-semibold text-lg text-primary mb-4">Cara Menggunakan</h3>
                            <ol className="text-left max-w-md mx-auto space-y-3 text-sm">
                                <li className="flex items-start gap-2">
                                    <Badge variant="outline" className="mt-0.5">1</Badge>
                                    <span>Masukkan kata kunci pencarian (contoh: &quot;Kantor Pos Bandung&quot;)</span>
                                </li>
                                <li className="flex items-start gap-2">
                                    <Badge variant="outline" className="mt-0.5">2</Badge>
                                    <span>Klik &quot;Search Google Maps&quot; untuk mencari</span>
                                </li>
                                <li className="flex items-start gap-2">
                                    <Badge variant="outline" className="mt-0.5">3</Badge>
                                    <span>Pilih outlet yang ingin dimonitor dengan checkbox</span>
                                </li>
                                <li className="flex items-start gap-2">
                                    <Badge variant="outline" className="mt-0.5">4</Badge>
                                    <span>Klik &quot;Claim Outlets&quot; untuk menambahkan ke monitoring</span>
                                </li>
                            </ol>
                        </div>
                    </CardContent>
                </Card>
            )}
        </div>
    );
}
