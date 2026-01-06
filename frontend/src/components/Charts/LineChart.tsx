'use client';

import {
    LineChart as RechartsLineChart,
    Line,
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

interface LineChartProps {
    data: DataPoint[];
    xKey?: string;
    yKey?: string;
    color?: string;
    height?: number;
    showGrid?: boolean;
    showLegend?: boolean;
    legendLabel?: string;
    yAxisDomain?: [number, number];
    formatTooltip?: (value: number) => string;
    formatXAxis?: (value: string) => string;
}

export function LineChart({
    data,
    xKey = 'date',
    yKey = 'value',
    color = '#22325E',
    height = 300,
    showGrid = true,
    showLegend = false,
    legendLabel = 'Value',
    yAxisDomain,
    formatTooltip,
    formatXAxis = (val) => {
        // Format date as short day
        const date = new Date(val);
        return `${date.getDate()}/${date.getMonth() + 1}`;
    },
}: LineChartProps) {
    return (
        <ResponsiveContainer width="100%" height={height}>
            <RechartsLineChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                {showGrid && <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />}
                <XAxis
                    dataKey={xKey}
                    tickFormatter={formatXAxis}
                    stroke="#9CA3AF"
                    fontSize={12}
                    tickLine={false}
                />
                <YAxis
                    domain={yAxisDomain}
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
                <Line
                    type="monotone"
                    dataKey={yKey}
                    stroke={color}
                    strokeWidth={2}
                    dot={{ fill: color, strokeWidth: 2, r: 4 }}
                    activeDot={{ r: 6, fill: color }}
                    name={legendLabel}
                />
            </RechartsLineChart>
        </ResponsiveContainer>
    );
}
