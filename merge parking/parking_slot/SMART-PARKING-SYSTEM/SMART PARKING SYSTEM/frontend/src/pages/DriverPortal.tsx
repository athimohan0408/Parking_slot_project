import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { ParkingCircle, IdCard, ArrowRight, LogOut, Loader2, CheckCircle2, QrCode } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const DriverPortal: React.FC = () => {
    const [plate, setPlate] = useState('');
    const [loading, setLoading] = useState(false);
    const [activeSlot, setActiveSlot] = useState<number | null>(null);
    const [view, setView] = useState<'entry' | 'status'>('entry');

    useEffect(() => {
        const savedSlot = localStorage.getItem('last_slot');
        if (savedSlot) {
            setActiveSlot(parseInt(savedSlot));
            setView('status');
        }
    }, []);

    const handleCheckIn = async () => {
        if (!plate.trim()) return;
        setLoading(true);

        try {
            const res = await axios.post('/api/check_in', { plate_number: plate });

            // Artificial delay for premium feel
            setTimeout(() => {
                setLoading(false);
                if (res.data.success) {
                    setActiveSlot(res.data.slot_id);
                    setView('status');
                    localStorage.setItem('last_slot', res.data.slot_id.toString());
                } else {
                    alert(res.data.error || 'No slots available');
                }
            }, 1500);
        } catch (err) {
            setLoading(false);
            alert('Connection error. Please try again.');
        }
    };

    const handleRelease = async () => {
        if (!activeSlot) return;
        if (!confirm('Relinquish your reserved parking slot?')) return;

        try {
            const res = await axios.post('/api/check_out', { slot_id: activeSlot });
            if (res.data.success) {
                localStorage.removeItem('last_slot');
                setActiveSlot(null);
                setView('entry');
                setPlate('');
            }
        } catch (err) {
            alert('Error releasing slot.');
        }
    };

    // Mock scan
    const simulateScan = () => {
        const mockPlates = ["TN 10 AB 1234", "KA 05 CD 5678", "MH 01 EF 9012"];
        setPlate(mockPlates[Math.floor(Math.random() * mockPlates.length)]);
    };

    return (
        <div className="min-h-screen flex items-center justify-center p-6 relative overflow-hidden">
            {/* Background Decor */}
            <div className="absolute top-0 right-0 -mr-20 -mt-20 w-96 h-96 bg-primary/10 rounded-full blur-[100px]"></div>
            <div className="absolute bottom-0 left-0 -ml-20 -mb-20 w-96 h-96 bg-success/5 rounded-full blur-[100px]"></div>

            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="glass w-full max-w-md p-8 text-center relative z-10"
            >
                <div className="flex justify-center mb-6">
                    <div className="bg-primary/20 p-4 rounded-3xl">
                        <ParkingCircle className="text-primary" size={48} />
                    </div>
                </div>

                <h1 className="text-3xl font-bold mb-2">SmartPark Pro</h1>
                <p className="text-text-dim mb-8">Premium AI Parking Assistant</p>

                <AnimatePresence mode="wait">
                    {view === 'entry' ? (
                        <motion.div
                            key="entry"
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0, x: 20 }}
                            className="space-y-6"
                        >
                            <div className="relative">
                                <input
                                    type="text"
                                    value={plate}
                                    onChange={(e) => setPlate(e.target.value.toUpperCase())}
                                    placeholder="ENTER PLATE NUMBER"
                                    className="w-full bg-white/5 border border-white/10 rounded-2xl px-6 py-4 pl-14 text-xl font-bold tracking-widest focus:outline-none focus:border-primary focus:ring-4 focus:ring-primary/10 transition-all text-center"
                                />
                                <IdCard className="absolute left-6 top-1/2 -translate-y-1/2 text-text-dim" size={20} />
                            </div>

                            <div className="flex flex-col gap-3">
                                <button
                                    disabled={loading}
                                    onClick={handleCheckIn}
                                    className="w-full py-4 bg-gradient-to-r from-primary to-primary-dark text-white rounded-2xl font-bold text-lg shadow-lg hover:shadow-primary/30 active:scale-95 transition-all flex items-center justify-center gap-2 group"
                                >
                                    {loading ? (
                                        <Loader2 className="animate-spin" />
                                    ) : (
                                        <>
                                            FIND MY SLOT
                                            <ArrowRight size={20} className="group-hover:translate-x-1 transition-transform" />
                                        </>
                                    )}
                                </button>

                                <button
                                    onClick={simulateScan}
                                    className="w-full py-4 bg-white/5 border border-white/10 text-white rounded-2xl font-bold hover:bg-white/10 transition-all flex items-center justify-center gap-2"
                                >
                                    <QrCode size={20} className="text-primary" />
                                    SCAN ENTRY QR
                                </button>
                            </div>
                        </motion.div>
                    ) : (
                        <motion.div
                            key="status"
                            initial={{ opacity: 0, scale: 0.9 }}
                            animate={{ opacity: 1, scale: 1 }}
                            exit={{ opacity: 0, scale: 1.1 }}
                            className="space-y-6"
                        >
                            <div className="bg-success/10 border border-success/20 rounded-3xl p-8 py-10">
                                <div className="flex justify-center mb-4">
                                    <div className="bg-success/20 p-3 rounded-full animate-pulse">
                                        <CheckCircle2 className="text-success" size={32} />
                                    </div>
                                </div>
                                <div className="text-xs font-black uppercase tracking-[0.2em] text-success mb-2">Successfully Reserved</div>
                                <div className="text-6xl font-black text-white tracking-tighter mb-4 shadow-success/20 drop-shadow-lg">
                                    SLOT <span className="text-success">#{activeSlot}</span>
                                </div>
                                <p className="text-sm text-text-dim leading-relaxed">
                                    Proceed to the highlighted slot. It has been digitally locked for your vehicle.
                                </p>
                            </div>

                            <button
                                onClick={handleRelease}
                                className="w-full py-4 bg-danger/10 border border-danger/20 text-danger rounded-2xl font-bold hover:bg-danger/20 transition-all flex items-center justify-center gap-2"
                            >
                                <LogOut size={20} />
                                RELEASE SLOT
                            </button>
                        </motion.div>
                    )}
                </AnimatePresence>

                <div className="mt-12 pt-8 border-t border-glass-border">
                    <p className="text-[10px] uppercase font-black tracking-widest text-text-dim opacity-40">
                        Powered by • Neural Parking Engine 1.0
                    </p>
                </div>
            </motion.div>
        </div>
    );
};

export default DriverPortal;
