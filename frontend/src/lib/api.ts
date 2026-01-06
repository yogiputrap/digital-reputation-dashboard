/**
 * DIGIRE API Client
 * Functions for communicating with the FastAPI backend
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Types
export interface Outlet {
    id: string;
    place_id: string;
    name: string;
    branch_code?: string;
    address?: string;
    city: string;
    province?: string;
    latitude?: number;
    longitude?: number;
    avg_rating?: number;
    total_reviews: number;
    last_review_time?: string;
    created_at: string;
    updated_at: string;
}

export interface Review {
    id: string;
    outlet_id: string;
    review_id_external?: string;
    author_name?: string;
    rating: number;
    text?: string;
    language?: string;
    review_time?: string;
    fetched_at: string;
    is_new: boolean;
}

export interface DailyStats {
    date: string;
    total_reviews: number;
    new_reviews: number;
    avg_rating: number;
    positive_reviews: number;
    neutral_reviews: number;
    negative_reviews: number;
    sentiment_score?: number;
}

export interface TopOutlet {
    id: string;
    name: string;
    avg_rating: number;
    total_reviews: number;
    new_reviews: number;
}

export interface AlertOutlet {
    id: string;
    name: string;
    new_negatives_today: number;
    avg_rating: number;
}

export interface OverviewDaily {
    date: string;
    number_of_outlets: number;
    new_reviews_today: number;
    avg_rating_today: number;
    top_5_outlets_by_rating: TopOutlet[];
    top_5_outlets_by_negative_reviews: AlertOutlet[];
}

export interface OverviewTrend {
    from_date: string;
    to_date: string;
    data: Array<{
        date: string;
        new_reviews: number;
        avg_rating: number;
    }>;
}

export interface OutletStats {
    outlet_id: string;
    outlet_name: string;
    from_date: string;
    to_date: string;
    data: DailyStats[];
}

// API Functions

export async function fetchOutlets(params?: {
    city?: string;
    search?: string;
    min_rating?: number;
}): Promise<{ outlets: Outlet[]; total: number }> {
    const searchParams = new URLSearchParams();
    if (params?.city) searchParams.set('city', params.city);
    if (params?.search) searchParams.set('search', params.search);
    if (params?.min_rating) searchParams.set('min_rating', params.min_rating.toString());

    const res = await fetch(`${API_BASE}/outlets?${searchParams}`);
    if (!res.ok) throw new Error('Failed to fetch outlets');
    return res.json();
}

export async function fetchOutlet(outletId: string): Promise<Outlet & { reviews: Review[] }> {
    const res = await fetch(`${API_BASE}/outlets/${outletId}`);
    if (!res.ok) throw new Error('Failed to fetch outlet');
    return res.json();
}

export async function fetchOutletStats(
    outletId: string,
    fromDate?: string,
    toDate?: string
): Promise<OutletStats> {
    const searchParams = new URLSearchParams();
    if (fromDate) searchParams.set('from_date', fromDate);
    if (toDate) searchParams.set('to_date', toDate);

    const res = await fetch(`${API_BASE}/outlets/${outletId}/stats?${searchParams}`);
    if (!res.ok) throw new Error('Failed to fetch outlet stats');
    return res.json();
}

export async function fetchOverviewDaily(date?: string): Promise<OverviewDaily> {
    const searchParams = new URLSearchParams();
    if (date) searchParams.set('date', date);

    const res = await fetch(`${API_BASE}/overview/daily?${searchParams}`);
    if (!res.ok) throw new Error('Failed to fetch overview');
    return res.json();
}

export async function fetchOverviewTrend(
    fromDate?: string,
    toDate?: string
): Promise<OverviewTrend> {
    const searchParams = new URLSearchParams();
    if (fromDate) searchParams.set('from_date', fromDate);
    if (toDate) searchParams.set('to_date', toDate);

    const res = await fetch(`${API_BASE}/overview/trend?${searchParams}`);
    if (!res.ok) throw new Error('Failed to fetch trend');
    return res.json();
}

export async function scanOutlets(): Promise<{
    success: boolean;
    message: string;
    new_outlets: number;
    updated_outlets: number;
    total_outlets: number;
}> {
    const res = await fetch(`${API_BASE}/admin/scan-outlets/bandung`, {
        method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to scan outlets');
    return res.json();
}

export async function refreshReviews(): Promise<{
    success: boolean;
    message: string;
    outlets_processed: number;
    new_reviews_added: number;
    stats_updated: number;
}> {
    const res = await fetch(`${API_BASE}/admin/refresh-reviews`, {
        method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to refresh reviews');
    return res.json();
}

// Discovery & Claim (Scraper mode)
export interface DiscoveredOutlet {
    place_id: string;
    name: string;
    address?: string;
    rating?: number;
    total_reviews?: number;
    latitude?: number;
    longitude?: number;
    url?: string;
    category?: string;
}

export interface DiscoveryResponse {
    success: boolean;
    query: string;
    total_found: number;
    outlets: DiscoveredOutlet[];
    message: string;
}

export async function discoverOutlets(query: string = 'Kantor Pos Bandung'): Promise<DiscoveryResponse> {
    const res = await fetch(`${API_BASE}/admin/discover/bandung?query=${encodeURIComponent(query)}`);
    if (!res.ok) throw new Error('Failed to discover outlets');
    return res.json();
}

export async function claimOutlets(outlets: DiscoveredOutlet[]): Promise<{
    success: boolean;
    message: string;
    claimed_count: number;
    outlets: Outlet[];
}> {
    const res = await fetch(`${API_BASE}/admin/claim-outlets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ outlets }),
    });
    if (!res.ok) throw new Error('Failed to claim outlets');
    return res.json();
}

// Utility functions

export function formatDate(dateString: string): string {
    return new Date(dateString).toLocaleDateString('id-ID', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
    });
}

export function formatDateTime(dateString: string): string {
    return new Date(dateString).toLocaleString('id-ID', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
    });
}

export function getRatingColor(rating: number): string {
    if (rating >= 4) return 'text-green-600';
    if (rating >= 3) return 'text-yellow-600';
    return 'text-red-600';
}

export function getRatingBadgeClass(rating: number): string {
    if (rating >= 4) return 'badge-positive';
    if (rating >= 3) return 'badge-neutral';
    return 'badge-negative';
}

// Delete outlet
export async function deleteOutlet(outletId: string): Promise<{
    success: boolean;
    message: string;
}> {
    const res = await fetch(`${API_BASE}/outlets/${outletId}`, {
        method: 'DELETE',
    });
    if (!res.ok) throw new Error('Failed to delete outlet');
    return res.json();
}

// Refresh reviews for a single outlet
export async function refreshOutletReviews(outletId: string): Promise<{
    success: boolean;
    message: string;
    new_reviews: number;
}> {
    const res = await fetch(`${API_BASE}/outlets/${outletId}/refresh`, {
        method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to refresh outlet reviews');
    return res.json();
}
