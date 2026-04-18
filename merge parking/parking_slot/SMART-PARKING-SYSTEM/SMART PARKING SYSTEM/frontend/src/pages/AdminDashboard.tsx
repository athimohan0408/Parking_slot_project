import React, { useState, useEffect } from 'react';
import axios from 'axios';
import StatsGrid from '../components/StatsGrid';
import SlotMap from '../components/SlotMap';
import ALPRLog from '../components/ALPRLog';
import { Video, Globe, Smartphone, ExternalLink, ShieldCheck } from 'lucide-react';
import { QRCodeSVG } from 'qrcode.react';

const AdminDashboard: React.FC = () => {
    const [stats, setStats] = useState({ total: 0, free: 0, occupied: 0 });
    const [plates, setPlates] = useState([]);
    const [slots, setSlots] = useState([]);
    const [systemStatus, setSystemStatus] = useState('LIVE');
    const [activeCam, setActiveCam] = useState('01');

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [statusRes, slotsRes] = await Promise.all([
                    axios.get('/api/status'),
                    axios.get('/api/slots')
                ]);

                if (statusRes.data.success) {
                    setStats(statusRes.data.stats);
                    setPlates(statusRes.data.recent_plates);
                }

                if (slotsRes.data.success) {
                    setSlots(slotsRes.data.data);
                }
            } catch (err) {
                console.error('Fetch error:', err);
                setSystemStatus('OFFLINE');
            }
        };

        fetchData();
        const interval = setInterval(fetchData, 2000);
        return () => clearInterval(interval);
    }, []);

    const driverPortalUrl = `${window.location.origin}/driver`;

    return (
        <div className="max-w-7xl mx-auto px-6 py-8">
            <header className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
                <div>
                    <h1 className="text-3xl font-bold flex items-center gap-3">
                        <span className="bg-primary/20 p-2 rounded-xl">
                            <Globe className="text-primary" size={28} />
                        </span>
                        <span className="premium-gradient-text tracking-tight">SMARTPARK PRO</span>
                    </h1>
                    <p className="text-text-dim text-sm mt-1 ml-14 font-medium uppercase tracking-widest">Global Fleet Intelligence</p>
                </div>

                <div className="flex items-center gap-3 px-4 py-2 bg-success/10 border border-success/20 rounded-full">
                    <div className="w-2 h-2 bg-success rounded-full animate-pulse shadow-[0_0_8px_rgba(16,185,129,1)]"></div>
                    <span className="text-success text-xs font-bold tracking-wider">SYSTEM {systemStatus}: COLLEGE NETWORK ACTIVE</span>
                </div>
            </header>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Main Column */}
                <div className="lg:col-span-2 space-y-6">
                    {/* Multi-Camera Stream */}
                    <div className="glass overflow-hidden relative aspect-video animate-fade-in group" style={{ animationDelay: '0s' }}>
                        <img src={`/video_feed/${activeCam}`} className="w-full h-full object-cover" alt="Parking Stream" />

                        {/* Camera Selector Overlay */}
                        <div className="absolute top-4 left-4 flex gap-2">
                            <button
                                onClick={() => setActiveCam('01')}
                                className={`px-3 py-1.5 rounded-lg text-[10px] font-black tracking-widest flex items-center gap-1.5 border transition-all ${activeCam === '01' ? 'bg-primary border-primary text-white' : 'bg-black/60 backdrop-blur-md border-white/10 text-white/50'}`}
                            >
                                <Video size={12} /> CAM-01 [MAIN LOT]
                            </button>
                            <button
                                onClick={() => setActiveCam('02')}
                                className={`px-3 py-1.5 rounded-lg text-[10px] font-black tracking-widest flex items-center gap-1.5 border transition-all ${activeCam === '02' ? 'bg-primary border-primary text-white' : 'bg-black/60 backdrop-blur-md border-white/10 text-white/50'}`}
                            >
                                <Video size={12} /> CAM-02 [ENTRY ALPR]
                            </button>
                        </div>

                        <div className="absolute bottom-4 right-4 bg-primary/20 backdrop-blur-md px-3 py-1 rounded-lg text-[10px] font-bold border border-primary/30">
                            1080P • AI ENABLED • {activeCam === '01' ? 'SLOT + VISION' : 'ALPR ONLY'}
                        </div>
                    </div>

                    <StatsGrid stats={stats} />
                    <SlotMap slots={slots} />
                </div>

                {/* Sidebar */}
                <div className="space-y-6">
                    <ALPRLog detections={plates} />

                    {/* Driver Self-Service Card */}
                    <div className="glass p-6 overflow-hidden relative animate-fade-in" style={{ animationDelay: '0.6s' }}>
                        <div className="absolute -right-4 -top-4 opacity-5">
                            <Smartphone size={120} />
                        </div>

                        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                            <Smartphone size={20} className="text-primary" />
                            Driver Portal
                        </h3>

                        <div className="flex gap-4 items-center">
                            <div className="bg-white p-2 rounded-xl shadow-[0_0_20px_rgba(255,255,255,0.1)]">
                                <QRCodeSVG value={driverPortalUrl} size={80} level="M" />
                            </div>
                            <div className="flex-1">
                                <p className="text-sm font-semibold mb-1">Scan for Quick Entry</p>
                                <p className="text-[11px] text-text-dim leading-relaxed mb-3">
                                    Direct drivers to scan this code to reserve their nearest available slot instantly.
                                </p>
                                <a
                                    href="/driver"
                                    target="_blank"
                                    className="inline-flex items-center gap-1.5 text-xs text-primary font-bold hover:underline"
                                >
                                    Launch Live Preview <ExternalLink size={12} />
                                </a>
                            </div>
                        </div>
                    </div>

                    {/* AI Intelligence Footer */}
                    <div className="glass p-6 border-l-4 border-primary animate-fade-in" style={{ animationDelay: '0.7s' }}>
                        <h4 className="flex items-center gap-2 text-sm font-bold mb-2">
                            <ShieldCheck size={16} className="text-primary" />
                            Neural Architecture
                        </h4>
                        <p className="text-xs text-text-dim leading-relaxed font-medium">
                            Real-time inference using <span className="text-white">YOLOv8 & EasyOCR</span>.
                            Scalable for multi-CCTV deployment in college campuses.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default AdminDashboard;
