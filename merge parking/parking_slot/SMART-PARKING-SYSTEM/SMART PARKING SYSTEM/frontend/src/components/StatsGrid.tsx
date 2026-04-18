import React from 'react';
import { LayoutGrid, CheckCircle2, XCircle } from 'lucide-react';

interface StatsProps {
    stats: {
        total: number;
        free: number;
        occupied: number;
    };
}

const StatsGrid: React.FC<StatsProps> = ({ stats }) => {
    return (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="glass p-6 text-center animate-fade-in" style={{ animationDelay: '0.1s' }}>
                <div className="flex justify-center mb-2">
                    <LayoutGrid className="text-primary" size={24} />
                </div>
                <div className="text-3xl font-bold mb-1">{stats.total}</div>
                <div className="text-xs uppercase tracking-wider text-text-dim">Total Capacity</div>
            </div>

            <div className="glass p-6 text-center border-b-4 border-success animate-fade-in" style={{ animationDelay: '0.2s' }}>
                <div className="flex justify-center mb-2">
                    <CheckCircle2 className="text-success" size={24} />
                </div>
                <div className="text-3xl font-bold mb-1 text-success">{stats.free}</div>
                <div className="text-xs uppercase tracking-wider text-text-dim">Available</div>
            </div>

            <div className="glass p-6 text-center border-b-4 border-danger animate-fade-in" style={{ animationDelay: '0.3s' }}>
                <div className="flex justify-center mb-2">
                    <XCircle className="text-danger" size={24} />
                </div>
                <div className="text-3xl font-bold mb-1 text-danger">{stats.occupied}</div>
                <div className="text-xs uppercase tracking-wider text-text-dim">Occupied</div>
            </div>
        </div>
    );
};

export default StatsGrid;
