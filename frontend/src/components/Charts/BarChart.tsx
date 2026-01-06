'use client';

import {
    BarChart as RechartsBarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    Legend,
} from 'recharts';

interface DataPoint {
    date: string;
    value: number;
    label?: string;
}

interface BarChartProps {
    data: DataPoint[];
    xKey?: string;
    yKey?: string;
    color?: string;
    height?: number;
    showGrid?: boolean;
    showLegend?: boolean;
    legendLabel?: string;
    formatTooltip?: (value: number) => string;
    formatXAxis?: (value: string) => string;
}

export function BarChart({
    data,
    xKey = 'date',
    yKey = 'value',
    color = '#ED482C',
    height = 300,
    showGrid = true,
    showLegend = false,
    legendLabel = 'Value',
    formatTooltip,
    formatXAxis = (val) => {
        const date = new Date(val);
        return `${date.getDate()}/${date.getMonth() + 1}`;
    },
}: BarChartProps) {
    return (
        <ResponsiveContainer width="100%" height={height}>
            <RechartsBarChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                {showGrid && <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" vertical={false} />}
                <XAxis
                    dataKey={xKey}
                    tickFormatter={formatXAxis}
                    stroke="#9CA3AF"
                    fontSize={12}
                    tickLine={false}
                />
                <YAxis
                    stroke="#9CA3AF"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                />
                <Tooltip
                    contentStyle={{
                        backgroundColor: 'white',
                        border: '1px solid #E5E7EB',
                        borderRadius: '8px',
                        boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                    }}
                    formatter={(value: number) => [
                        formatTooltip ? formatTooltip(value) : value,
                        legendLabel,
                    ]}
                    labelFormatter={(label) => {
                        const date = new Date(label);
                        return date.toLocaleDateString('id-ID', {
                            weekday: 'short',
                            day: 'numeric',
                            month: 'short',
                        });
                    }}
                />
                {showLegend && <Legend />}
                <Bar
                    dataKey={yKey}
                    fill={color}
                    radius={[4, 4, 0, 0]}
                    name={legendLabel}
                />
            </RechartsBarChart>
        </ResponsiveContainer>
    );
}
