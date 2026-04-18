import React from 'react';
import { Car, Check, IdCard } from 'lucide-react';
import { motion } from 'framer-motion';

interface Slot {
    slot_id: number;
    slot_name: string;
    is_occupied: number;
    assigned_plate: string | null;
}

interface SlotMapProps {
    slots: Slot[];
}

const SlotMap: React.FC<SlotMapProps> = ({ slots }) => {
    return (
        <div className="glass p-6 animate-fade-in" style={{ animationDelay: '0.4s' }}>
            <div className="flex justify-between items-center mb-6">
                <h3 className="text-xl font-semibold">Lot Visualization</h3>
                <div className="flex gap-4 text-xs font-medium">
                    <div className="flex items-center gap-1.5">
                        <div className="w-3 h-3 rounded bg-success/20 border border-success/30"></div>
                        <span className="text-text-dim">Free</span>
                    </div>
                    <div className="flex items-center gap-1.5">
                        <div className="w-3 h-3 rounded bg-primary/20 border border-primary/40"></div>
                        <span className="text-text-dim">Reserved</span>
                    </div>
                    <div className="flex items-center gap-1.5">
                        <div className="w-3 h-3 rounded bg-danger/20 border border-danger/30"></div>
                        <span className="text-text-dim">Occupied</span>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-4 sm:grid-cols-6 md:grid-cols-8 lg:grid-cols-10 gap-3">
                {slots.map((slot) => {
                    let statusColor = 'bg-success/10 text-success border-success/30';
                    let Icon = Check;
                    let label = 'FREE';

                    if (slot.assigned_plate) {
                        statusColor = 'bg-primary/20 text-primary border-primary/40 shadow-[0_0_15px_rgba(129,140,248,0.2)]';
                        Icon = IdCard;
                        label = 'RSV';
                    } else if (slot.is_occupied) {
                        statusColor = 'bg-danger/10 text-danger border-danger/30';
                        Icon = Car;
                        label = 'OCC';
                    }

                    return (
                        <motion.div
                            key={slot.slot_id}
                            whileHover={{ y: -4, scale: 1.05 }}
                            className={`aspect-square rounded-2xl border flex flex-col items-center justify-center gap-1 cursor-pointer transition-colors ${statusColor}`}
                            title={slot.assigned_plate ? `Reserved for: ${slot.assigned_plate}` : `Slot ${slot.slot_id}`}
                        >
                            <span className="text-[10px] font-bold opacity-60">#{slot.slot_id}</span>
                            <Icon size={20} />
                            <span className="text-[8px] font-black uppercase tracking-tighter">{label}</span>
                        </motion.div>
                    );
                })}
            </div>
        </div>
    );
};

export default SlotMap;
