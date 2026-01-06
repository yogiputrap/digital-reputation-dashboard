# DIGIRE Frontend

Digital Reputation Dashboard for Pos Indonesia

## Overview

Next.js + Tailwind CSS dashboard for visualizing Google Maps ratings and reviews for Kantor Pos outlets in Bandung.

## Features

- **Overview Dashboard**: Aggregated stats, trend charts, top outlets, alerts
- **Outlet List**: Search and filter Kantor Pos outlets
- **Outlet Detail**: Per-outlet stats, charts, and review timeline
- **Responsive Design**: Works on desktop and mobile
- **Brand Colors**: Delft Blue (#22325E) and Cinnabar (#ED482C)

## Quick Start

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment (Optional)

Create `.env.local` for custom API URL:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

Open `http://localhost:3000` in your browser.

### 4. Start Backend First!

Make sure the backend is running at `http://localhost:8000`:

```bash
cd ../backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Then initialize demo data via the Overview page's "🔄 Refresh" button.

## Pages

### `/` - Overview Dashboard
- Stats cards (outlets, new reviews, avg rating)
- New reviews trend chart (14 days)
- Top 5 outlets by rating
- Alert: Outlets with negative reviews

### `/outlets` - Outlet List
- Search by name/address
- Filter by minimum rating
- Click to view outlet details

### `/outlets/[id]` - Outlet Detail
- Outlet info and map link
- Rating and review stats
- Daily rating trend chart (30 days)
- New reviews per day chart
- Reviews list with rating badges

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx        # Root layout with navbar
│   │   ├── page.tsx          # Overview dashboard
│   │   ├── globals.css       # Global styles
│   │   └── outlets/
│   │       ├── page.tsx      # Outlet list
│   │       └── [id]/
│   │           └── page.tsx  # Outlet detail
│   ├── components/
│   │   ├── Layout/
│   │   │   └── Navbar.tsx
│   │   ├── Card.tsx
│   │   ├── Table.tsx
│   │   ├── RatingBadge.tsx
│   │   └── Charts/
│   │       ├── LineChart.tsx
│   │       └── BarChart.tsx
│   └── lib/
│       └── api.ts            # API client
├── tailwind.config.ts        # Brand colors
├── package.json
└── next.config.js            # API proxy
```

## Brand Colors

| Color | Hex | Usage |
|-------|-----|-------|
| Delft Blue | `#22325E` | Primary - headings, navbar, buttons |
| Cinnabar | `#ED482C` | Accent - CTAs, highlights, charts |

## Scripts

```bash
npm run dev      # Development server
npm run build    # Production build
npm run start    # Production server
npm run lint     # ESLint check
```

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Language**: TypeScript

## License

© Pos Indonesia - Digital Reputation Initiative
