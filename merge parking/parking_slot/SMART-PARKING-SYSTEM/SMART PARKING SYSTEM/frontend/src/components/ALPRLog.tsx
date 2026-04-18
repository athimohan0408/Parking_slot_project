import React from 'react';
import { Camera, Zap } from 'lucide-react';

interface PlateDetection {
    plate: string;
    conf: number;
    time: string;
}

interface ALPRLogProps {
    detections: PlateDetection[];
}

const ALPRLog: React.FC<ALPRLogProps> = ({ detections }) => {
    return (
        <div className="glass flex flex-col h-full animate-fade-in" style={{ animationDelay: '0.5s' }}>
            <div className="p-6 border-b border-glass-border flex justify-between items-center">
                <h3 className="text-lg font-semibold flex items-center gap-2">
                    <Camera size={20} className="text-primary" />
                    Live ALPR Log
                </h3>
                <Zap size={16} className="text-warning animate-pulse" />
            </div>

            <div className="flex-1 overflow-y-auto max-h-[400px]">
                {detections.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center p-12 text-center">
                        <div className="bg-white/5 p-4 rounded-full mb-4">
                            <Camera size={24} className="text-text-dim" />
                        </div>
                        <p className="text-sm text-text-dim">Waiting for vehicle entry detections...</p>
                    </div>
                ) : (
                    detections.map((d, i) => (
                        <div
                            key={`${d.plate}-${i}`}
                            className="px-6 py-4 border-b border-glass-border flex justify-between items-center hover:bg-white/5 transition-colors"
                        >
                            <div>
                                <div className="bg-slate-100 text-slate-900 px-2 py-0.5 rounded font-mono font-bold text-sm border-2 border-slate-900 shadow-sm">
                                    {d.plate}
                                </div>
                                <div className="text-[10px] text-text-dim mt-1.5 flex items-center gap-1">
                                    <span className="w-1.5 h-1.5 rounded-full bg-success"></span>
                                    MATCH CONF: {(d.conf * 100).toFixed(0)}%
                                </div>
                            </div>
                            <div className="text-right">
                                <div className="text-xs font-medium">{d.time}</div>
                                <div className="text-[10px] text-primary mt-1 uppercase font-bold tracking-widest">Entry Tracking</div>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
};

export default ALPRLog;
