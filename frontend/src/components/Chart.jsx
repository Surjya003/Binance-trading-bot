import React, { useEffect, useRef, useState } from 'react';
import { createChart, ColorType, CandlestickSeries } from 'lightweight-charts';

const Chart = ({ symbol = 'BTCUSDT', interval = '1m' }) => {
    const chartContainerRef = useRef(null);
    const [error, setError] = useState(null);
    const chartInstanceRef = useRef(null);
    const seriesRef = useRef(null);
    const wsRef = useRef(null);

    useEffect(() => {
        console.log('Chart component mounted');

        if (!chartContainerRef.current) {
            console.error('Chart container ref is null');
            return;
        }

        try {
            // Create chart
            const chart = createChart(chartContainerRef.current, {
                layout: {
                    background: { type: ColorType.Solid, color: 'transparent' },
                    textColor: '#d1d5db',
                },
                grid: {
                    vertLines: { color: 'rgba(42, 46, 57, 0.1)' },
                    horzLines: { color: 'rgba(42, 46, 57, 0.1)' },
                },
                width: chartContainerRef.current.clientWidth,
                height: 400,
                timeScale: {
                    timeVisible: true,
                    secondsVisible: false,
                },
            });

            chartInstanceRef.current = chart;

            // Add candlestick series
            const series = chart.addSeries(CandlestickSeries, {
                upColor: '#26a69a',
                downColor: '#ef5350',
                borderVisible: false,
                wickUpColor: '#26a69a',
                wickDownColor: '#ef5350',
            });

            seriesRef.current = series;

            // Fetch historical data
            const fetchData = async () => {
                try {
                    console.log(`Fetching historical data for ${symbol} ${interval}`);
                    const response = await fetch(
                        `https://api.binance.com/api/v3/klines?symbol=${symbol}&interval=${interval}&limit=100`
                    );
                    const data = await response.json();

                    if (Array.isArray(data)) {
                        const candles = data.map(d => ({
                            time: d[0] / 1000,
                            open: parseFloat(d[1]),
                            high: parseFloat(d[2]),
                            low: parseFloat(d[3]),
                            close: parseFloat(d[4]),
                        }));
                        series.setData(candles);
                        console.log('Historical data loaded');
                    }
                } catch (err) {
                    console.error('Error fetching candle data:', err);
                    setError('Failed to load chart data');
                }
            };

            fetchData();

            // Setup WebSocket
            try {
                const wsUrl = `wss://stream.binance.com:9443/ws/${symbol.toLowerCase()}@kline_${interval}`;
                console.log(`Connecting to WebSocket: ${wsUrl}`);
                const ws = new WebSocket(wsUrl);
                wsRef.current = ws;

                ws.onmessage = (event) => {
                    try {
                        const message = JSON.parse(event.data);
                        const candle = message.k;

                        if (seriesRef.current && candle) {
                            seriesRef.current.update({
                                time: candle.t / 1000,
                                open: parseFloat(candle.o),
                                high: parseFloat(candle.h),
                                low: parseFloat(candle.l),
                                close: parseFloat(candle.c),
                            });
                        }
                    } catch (err) {
                        console.error('WebSocket message error:', err);
                    }
                };

                ws.onerror = (err) => {
                    console.error('WebSocket error:', err);
                };
            } catch (err) {
                console.error('WebSocket setup error:', err);
            }

            // Handle resize
            const handleResize = () => {
                if (chartInstanceRef.current && chartContainerRef.current) {
                    chartInstanceRef.current.applyOptions({
                        width: chartContainerRef.current.clientWidth,
                    });
                }
            };

            window.addEventListener('resize', handleResize);

            return () => {
                window.removeEventListener('resize', handleResize);
                if (wsRef.current) {
                    wsRef.current.close();
                }
                if (chartInstanceRef.current) {
                    chartInstanceRef.current.remove();
                }
            };

        } catch (err) {
            console.error('Chart initialization error:', err);
            setError(`Failed to initialize chart: ${err.message}`);
        }
    }, [symbol, interval]);

    if (error) {
        return (
            <div style={{
                width: '100%',
                height: '400px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--danger-color)',
                background: 'rgba(239, 68, 68, 0.1)',
                borderRadius: 'var(--radius-sm)',
                padding: '2rem'
            }}>
                <div style={{ textAlign: 'center' }}>
                    <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>📉</div>
                    <div>{error}</div>
                </div>
            </div>
        );
    }

    return (
        <div
            ref={chartContainerRef}
            style={{
                width: '100%',
                height: '400px',
                position: 'relative',
            }}
        />
    );
};

export default Chart;
