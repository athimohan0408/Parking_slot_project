import cv2
import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
import json
import logging
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from functools import lru_cache
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class ParkingConfig:
    """Configuration for parking detection system"""
    # Image paths
    current_image_path: str
    background_image_path: str
    
    # Parking layout
    total_slots: int = 36
    slots_per_lane: int = 6
    num_lanes: int = 6
    
    # Detection parameters
    bg_subtractor_type: str = "MOG2"  # Options: "MOG2", "KNN", "ABS_DIFF"
    adaptive_threshold: bool = True
    base_threshold: int = 20
    blur_kernel: Tuple[int, int] = (5, 5)
    morph_kernel: Tuple[int, int] = (5, 5)
    min_car_area_ratio: float = 0.01
    max_car_area_ratio: float = 0.3
    
    # Advanced options
    use_temporal_filtering: bool = True
    temporal_window_size: int = 5
    confidence_threshold: float = 0.6
    enable_parallel_processing: bool = True
    max_workers: Optional[int] = None  # None = auto-detect
    
    # MOG2/KNN parameters
    history: int = 500
    var_threshold: float = 16.0
    detect_shadows: bool = True


class ParkingDetector:
    """Enhanced Smart parking detection system with improved performance and accuracy"""
    
    def __init__(self, config: ParkingConfig):
        self.config = config
        self.current_frame = None
        self.background = None
        self.lanes_info = []
        self.bg_subtractor = None
        self.temporal_buffer = []  # For temporal filtering
        self._preprocessed_cache = {}  # Cache for preprocessed frames
        
        # Initialize background subtractor if using MOG2/KNN
        if config.bg_subtractor_type == "MOG2":
            self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
                history=config.history,
                varThreshold=config.var_threshold,
                detectShadows=config.detect_shadows
            )
        elif config.bg_subtractor_type == "KNN":
            self.bg_subtractor = cv2.createBackgroundSubtractorKNN(
                history=config.history,
                dist2Threshold=config.var_threshold,
                detectShadows=config.detect_shadows
            )
        
        # Validate configuration
        self._validate_config()
        
    def _validate_config(self):
        """Validate configuration parameters"""
        if self.config.bg_subtractor_type not in ["MOG2", "KNN", "ABS_DIFF"]:
            logger.warning(f"Invalid bg_subtractor_type: {self.config.bg_subtractor_type}, using ABS_DIFF")
            self.config.bg_subtractor_type = "ABS_DIFF"
        
        if self.config.total_slots != self.config.num_lanes * self.config.slots_per_lane:
            logger.warning(f"Total slots mismatch: {self.config.total_slots} != {self.config.num_lanes * self.config.slots_per_lane}")
            self.config.total_slots = self.config.num_lanes * self.config.slots_per_lane
        
    def load_images(self) -> bool:
        """Load and validate images with better error handling"""
        try:
            if not os.path.exists(self.config.current_image_path):
                logger.error(f"Current image not found: {self.config.current_image_path}")
                return False
            if not os.path.exists(self.config.background_image_path):
                logger.error(f"Background image not found: {self.config.background_image_path}")
                return False
            
            self.current_frame = cv2.imread(self.config.current_image_path, cv2.IMREAD_COLOR)
            self.background = cv2.imread(self.config.background_image_path, cv2.IMREAD_COLOR)
            
            if self.current_frame is None or self.background is None:
                logger.error("Could not load images. Check file paths and formats.")
                return False
                
            # Ensure same dimensions
            if self.current_frame.shape != self.background.shape:
                logger.warning(f"Image dimensions mismatch. Current: {self.current_frame.shape}, Background: {self.background.shape}")
                # Resize background to match current frame
                self.background = cv2.resize(self.background, 
                                           (self.current_frame.shape[1], self.current_frame.shape[0]))
                logger.info("Background image resized to match current frame")
            
            logger.info(f"Images loaded successfully. Size: {self.current_frame.shape}")
            
            # Initialize background subtractor with background image
            if self.bg_subtractor is not None:
                bg_gray = cv2.cvtColor(self.background, cv2.COLOR_BGR2GRAY)
                for _ in range(self.config.history // 10):
                    self.bg_subtractor.apply(bg_gray)
            
            return True
        except Exception as e:
            logger.error(f"Error loading images: {e}", exc_info=True)
            return False
    
    def preprocess_frame(self, frame: np.ndarray, use_cache: bool = False) -> np.ndarray:
        """Advanced preprocessing with noise reduction and caching"""
        if use_cache:
            frame_hash = hash(frame.tobytes())
            if frame_hash in self._preprocessed_cache:
                return self._preprocessed_cache[frame_hash]
        
        # Convert to grayscale if needed
        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame.copy()
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) for better contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Apply bilateral filter to reduce noise while preserving edges
        denoised = cv2.bilateralFilter(enhanced, 9, 75, 75)
        
        # Apply Gaussian blur for smoothing
        blurred = cv2.GaussianBlur(denoised, self.config.blur_kernel, 0)
        
        if use_cache:
            self._preprocessed_cache[frame_hash] = blurred
        
        return blurred
    
    def detect_foreground(self, current: np.ndarray, background: np.ndarray) -> np.ndarray:
        """Robust foreground detection with multiple methods"""
        if self.config.bg_subtractor_type == "MOG2" or self.config.bg_subtractor_type == "KNN":
            # Use MOG2/KNN background subtractor
            if len(current.shape) == 3:
                current_gray = cv2.cvtColor(current, cv2.COLOR_BGR2GRAY)
            else:
                current_gray = current
            
            fg_mask = self.bg_subtractor.apply(current_gray)
            
            # Remove shadows (value 127 in MOG2/KNN)
            if self.config.detect_shadows:
                fg_mask[fg_mask == 127] = 0
            
            return fg_mask
        else:
            # Use absolute difference method (original)
            diff = cv2.absdiff(current, background)
            
            if self.config.adaptive_threshold:
                # Use adaptive thresholding for varying lighting conditions
                binary = cv2.adaptiveThreshold(
                    diff, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY, 11, 2
                )
            else:
                # Simple thresholding with Otsu's method for better results
                _, binary = cv2.threshold(diff, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
            return binary
    
    def morphological_operations(self, binary: np.ndarray) -> np.ndarray:
        """Apply morphological operations to clean up the binary image"""
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, self.config.morph_kernel)
        
        # Remove noise (opening: erosion followed by dilation)
        opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=2)
        
        # Close gaps (closing: dilation followed by erosion)
        closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Fill holes using flood fill
        # Find contours
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filled = closed.copy()
        
        # Fill contours
        cv2.drawContours(filled, contours, -1, 255, thickness=cv2.FILLED)
        
        # Additional hole filling using morphology
        kernel_large = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        filled = cv2.morphologyEx(filled, cv2.MORPH_CLOSE, kernel_large, iterations=1)
        
        return filled
    
    def detect_cars(self, binary: np.ndarray, lane_area: int) -> Tuple[int, List[dict], np.ndarray]:
        """Enhanced car detection with improved filtering"""
        # Find contours
        contours, hierarchy = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Calculate area thresholds
        min_area = lane_area * self.config.min_car_area_ratio
        max_area = lane_area * self.config.max_car_area_ratio
        
        cars = []
        debug_image = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
        
        for idx, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            
            # Filter by area
            if area < min_area or area > max_area:
                continue
            
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = w / h if h > 0 else 0
            
            # Filter by aspect ratio (cars typically have certain proportions)
            if not (0.3 < aspect_ratio < 3.0):
                continue
            
            # Calculate additional shape features
            perimeter = cv2.arcLength(contour, True)
            if perimeter == 0:
                continue
            
            # Shape features
            circularity = 4 * np.pi * area / (perimeter * perimeter)
            extent = area / (w * h) if (w * h) > 0 else 0
            
            # Solidity (area / convex_hull_area)
            hull = cv2.convexHull(contour)
            hull_area = cv2.contourArea(hull)
            solidity = area / hull_area if hull_area > 0 else 0
            
            # Improved confidence score
            area_score = min(1.0, area / (min_area * 2))  # Normalize area
            aspect_score = 1.0 - abs(aspect_ratio - 1.5) / 1.5 if aspect_ratio > 0 else 0
            circularity_score = min(1.0, circularity * 2)  # Normalize circularity
            extent_score = extent
            solidity_score = solidity
            
            confidence = (area_score * 0.25 + 
                         aspect_score * 0.25 + 
                         circularity_score * 0.15 +
                         extent_score * 0.15 +
                         solidity_score * 0.20)
            
            if confidence >= self.config.confidence_threshold:
                cars.append({
                    'id': idx,
                    'contour': contour,
                    'area': area,
                    'bbox': (x, y, w, h),
                    'confidence': confidence,
                    'aspect_ratio': aspect_ratio,
                    'solidity': solidity
                })
                
                # Draw on debug image with color based on confidence
                color_intensity = int(confidence * 255)
                color = (0, color_intensity, 255 - color_intensity)
                cv2.rectangle(debug_image, (x, y), (x+w, y+h), color, 2)
                cv2.putText(debug_image, f"{confidence:.2f}", (x, max(y-5, 10)),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        return len(cars), cars, debug_image
    
    def divide_into_lanes(self) -> List[Tuple[np.ndarray, np.ndarray, dict]]:
        """Divide parking area into lanes with improved accuracy"""
        current_gray = self.preprocess_frame(self.current_frame)
        bg_gray = self.preprocess_frame(self.background)
        
        height, width = current_gray.shape
        rows_per_lane = height // (self.config.num_lanes // 2)
        cols_per_lane = width // 2
        
        lanes = []
        lane_num = 1
        
        for row in range(0, height, rows_per_lane):
            for col in range(0, width, cols_per_lane):
                if lane_num > self.config.num_lanes:
                    break
                    
                row_end = min(row + rows_per_lane, height)
                col_end = min(col + cols_per_lane, width)
                
                # Extract lane regions with slight overlap to avoid edge effects
                overlap = 5
                row_start_adj = max(0, row - overlap)
                col_start_adj = max(0, col - overlap)
                row_end_adj = min(height, row_end + overlap)
                col_end_adj = min(width, col_end + overlap)
                
                current_lane = current_gray[row_start_adj:row_end_adj, col_start_adj:col_end_adj]
                bg_lane = bg_gray[row_start_adj:row_end_adj, col_start_adj:col_end_adj]
                
                lane_info = {
                    'number': lane_num,
                    'bounds': (row, row_end, col, col_end),
                    'adjusted_bounds': (row_start_adj, row_end_adj, col_start_adj, col_end_adj),
                    'area': current_lane.size
                }
                
                lanes.append((current_lane, bg_lane, lane_info))
                lane_num += 1
        
        return lanes
    
    def analyze_lane(self, current_lane: np.ndarray, bg_lane: np.ndarray, 
                    lane_info: dict) -> dict:
        """Analyze a single lane for car detection"""
        try:
            # Detect foreground
            fg = self.detect_foreground(current_lane, bg_lane)
            
            # Apply morphological operations
            cleaned = self.morphological_operations(fg)
            
            # Detect cars
            num_cars, cars_list, debug_img = self.detect_cars(cleaned, lane_info['area'])
            
            vacant_slots = max(0, self.config.slots_per_lane - num_cars)
            
            return {
                'lane_number': lane_info['number'],
                'total_slots': self.config.slots_per_lane,
                'occupied': num_cars,
                'vacant': vacant_slots,
                'occupancy_rate': (num_cars / self.config.slots_per_lane) * 100 if self.config.slots_per_lane > 0 else 0,
                'cars': cars_list,
                'binary_image': cleaned,
                'debug_image': debug_img,
                'bounds': lane_info['bounds']
            }
        except Exception as e:
            logger.error(f"Error analyzing lane {lane_info.get('number', 'unknown')}: {e}")
            # Return default result on error
            return {
                'lane_number': lane_info['number'],
                'total_slots': self.config.slots_per_lane,
                'occupied': 0,
                'vacant': self.config.slots_per_lane,
                'occupancy_rate': 0.0,
                'cars': [],
                'binary_image': np.zeros_like(current_lane),
                'debug_image': np.zeros((*current_lane.shape, 3), dtype=np.uint8),
                'bounds': lane_info['bounds']
            }
    
    def detect_all_lanes(self) -> List[dict]:
        """Detect cars in all lanes with optional parallel processing"""
        lanes = self.divide_into_lanes()
        results = []
        
        if self.config.enable_parallel_processing and len(lanes) > 1:
            # Parallel processing
            max_workers = self.config.max_workers or min(len(lanes), os.cpu_count() or 4)
            logger.info(f"Processing {len(lanes)} lanes in parallel using {max_workers} workers")
            
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = [
                    executor.submit(self.analyze_lane, current_lane, bg_lane, lane_info)
                    for current_lane, bg_lane, lane_info in lanes
                ]
                results = [future.result() for future in futures]
        else:
            # Sequential processing
            for current_lane, bg_lane, lane_info in lanes:
                result = self.analyze_lane(current_lane, bg_lane, lane_info)
                results.append(result)
        
        # Sort results by lane number
        results.sort(key=lambda x: x['lane_number'])
        
        return results
    
    def find_best_parking_lane(self, results: List[dict]) -> Optional[dict]:
        """Find the best lane for parking (most vacant slots)"""
        available_lanes = [r for r in results if r['vacant'] > 0]
        
        if not available_lanes:
            return None
        
        # Sort by multiple criteria: vacant slots (descending), occupancy rate (ascending), 
        # then by lane number (ascending for consistency)
        best_lane = sorted(available_lanes, 
                          key=lambda x: (-x['vacant'], x['occupancy_rate'], x['lane_number']))[0]
        
        return best_lane
    
    def generate_report(self, results: List[dict]) -> dict:
        """Generate comprehensive parking report with timestamp"""
        total_occupied = sum(r['occupied'] for r in results)
        total_vacant = sum(r['vacant'] for r in results)
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'timestamp_readable': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_slots': self.config.total_slots,
            'occupied_slots': total_occupied,
            'vacant_slots': total_vacant,
            'occupancy_rate': (total_occupied / self.config.total_slots) * 100 if self.config.total_slots > 0 else 0,
            'lanes': results,
            'best_lane': self.find_best_parking_lane(results),
            'config': {
                'bg_subtractor_type': self.config.bg_subtractor_type,
                'confidence_threshold': self.config.confidence_threshold
            }
        }
        
        return report
    
    def visualize_results(self, report: dict, show_all_lanes: bool = False):
        """Enhanced visualization with better formatting"""
        try:
            # Overall summary
            fig = plt.figure(figsize=(16, 10))
            fig.suptitle('Smart Parking Detection System - Results', fontsize=16, fontweight='bold')
            
            # Original image with annotations
            ax1 = plt.subplot(2, 3, 1)
            annotated = self.current_frame.copy()
            
            # Draw lane boundaries and labels
            current_gray = self.preprocess_frame(self.current_frame)
            height, width = current_gray.shape
            rows_per_lane = height // (self.config.num_lanes // 2)
            cols_per_lane = width // 2
            
            for i in range(1, 3):
                y_pos = i * rows_per_lane
                cv2.line(annotated, (0, y_pos), (width, y_pos), (255, 0, 0), 2)
            cv2.line(annotated, (cols_per_lane, 0), (cols_per_lane, height), (255, 0, 0), 2)
            
            # Draw lane numbers
            for lane in report['lanes']:
                row, row_end, col, col_end = lane['bounds']
                center_x = (col + col_end) // 2
                center_y = (row + row_end) // 2
                cv2.putText(annotated, f"L{lane['lane_number']}", (center_x - 20, center_y),
                          cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            
            plt.imshow(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB))
            plt.title(f"Parking Area - {self.config.total_slots} Total Slots", fontsize=14, fontweight='bold')
            plt.axis('off')
            
            # Background
            ax2 = plt.subplot(2, 3, 2)
            plt.imshow(cv2.cvtColor(self.background, cv2.COLOR_BGR2RGB))
            plt.title("Background Reference", fontsize=14)
            plt.axis('off')
            
            # Statistics
            ax3 = plt.subplot(2, 3, 3)
            ax3.axis('off')
            stats_text = f"""
PARKING STATISTICS
{'='*30}
Timestamp: {report['timestamp_readable']}
Total Slots: {report['total_slots']}
Occupied: {report['occupied_slots']}
Vacant: {report['vacant_slots']}
Occupancy: {report['occupancy_rate']:.1f}%

LANE BREAKDOWN
{'='*30}
"""
            for lane in report['lanes']:
                status_icon = "✓" if lane['vacant'] > 0 else "✗"
                stats_text += f"{status_icon} Lane {lane['lane_number']}: {lane['vacant']}/{lane['total_slots']} vacant\n"
            
            if report['best_lane']:
                stats_text += f"\n{'='*30}\n"
                stats_text += f"RECOMMENDED: Lane {report['best_lane']['lane_number']}\n"
                stats_text += f"({report['best_lane']['vacant']} vacant slots)"
            else:
                stats_text += f"\n{'='*30}\n"
                stats_text += "NO VACANT SLOTS"
            
            ax3.text(0.1, 0.9, stats_text, transform=ax3.transAxes,
                    fontsize=11, verticalalignment='top', fontfamily='monospace',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            # Best lane visualization
            if report['best_lane']:
                best = report['best_lane']
                row, row_end, col, col_end = best['bounds']
                
                ax4 = plt.subplot(2, 3, 4)
                best_lane_img = self.current_frame[row:row_end, col:col_end]
                plt.imshow(cv2.cvtColor(best_lane_img, cv2.COLOR_BGR2RGB))
                plt.title(f"Best Lane {best['lane_number']} - {best['vacant']} Vacant", 
                         fontsize=14, fontweight='bold', color='green')
                plt.axis('off')
                
                
                ax5 = plt.subplot(2, 3, 5)
                plt.imshow(best['debug_image'])
                plt.title(f"Detection Result (Confidence ≥ {self.config.confidence_threshold})", fontsize=12)
                plt.axis('off')
                
                ax6 = plt.subplot(2, 3, 6)
                plt.imshow(best['binary_image'], cmap='gray')
                plt.title("Binary Mask", fontsize=12)
                plt.axis('off')
            else:
                ax4 = plt.subplot(2, 3, (4, 6))
                ax4.axis('off')
                ax4.text(0.5, 0.5, 'NO PARKING AVAILABLE', 
                        transform=ax4.transAxes, fontsize=24,
                        ha='center', va='center', color='red', fontweight='bold')
            
            plt.tight_layout()
            plt.show()
            
            # Show all lanes if requested
            if show_all_lanes:
                fig2 = plt.figure(figsize=(18, 12))
                fig2.suptitle('Detailed Lane Analysis', fontsize=16, fontweight='bold')
                
                cols = 4
                rows = (len(report['lanes']) + cols - 1) // cols
                
                for idx, lane in enumerate(report['lanes']):
                    row, row_end, col, col_end = lane['bounds']
                    lane_img = self.current_frame[row:row_end, col:col_end]
                    
                    # Original lane
                    ax = plt.subplot(rows, cols * 2, idx * 2 + 1)
                    plt.imshow(cv2.cvtColor(lane_img, cv2.COLOR_BGR2RGB))
                    status = "✓ AVAILABLE" if lane['vacant'] > 0 else "✗ FULL"
                    color = 'green' if lane['vacant'] > 0 else 'red'
                    plt.title(f"Lane {lane['lane_number']} - {status}", 
                             fontsize=12, fontweight='bold', color=color)
                    plt.axis('off')
                    
                    # Debug image
                    ax = plt.subplot(rows, cols * 2, idx * 2 + 2)
                    plt.imshow(lane['debug_image'])
                    plt.title(f"{lane['occupied']}/{lane['total_slots']} occupied ({lane['occupancy_rate']:.1f}%)", 
                             fontsize=10)
                    plt.axis('off')
                
                plt.tight_layout()
                plt.show()
        except Exception as e:
            logger.error(f"Error in visualization: {e}", exc_info=True)
    
    def save_report(self, report: dict, filepath: str = 'parking_report.json'):
        """Save detection report to file with better formatting"""
        try:
            # Remove non-serializable objects
            clean_report = {
                'timestamp': report['timestamp'],
                'timestamp_readable': report['timestamp_readable'],
                'total_slots': report['total_slots'],
                'occupied_slots': report['occupied_slots'],
                'vacant_slots': report['vacant_slots'],
                'occupancy_rate': report['occupancy_rate'],
                'lanes': [
                    {
                        'lane_number': l['lane_number'],
                        'occupied': l['occupied'],
                        'vacant': l['vacant'],
                        'occupancy_rate': l['occupancy_rate']
                    }
                    for l in report['lanes']
                ],
                'best_lane': report['best_lane']['lane_number'] if report['best_lane'] else None,
                'config': report.get('config', {})
            }
            
            with open(filepath, 'w') as f:
                json.dump(clean_report, f, indent=2)
            
            logger.info(f"Report saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving report: {e}", exc_info=True)
    
    def run(self, visualize: bool = True, show_all_lanes: bool = False, 
            save_report: bool = False, report_path: str = 'parking_report.json') -> Optional[dict]:
        """Run complete parking detection pipeline with performance tracking"""
        start_time = time.time()
        logger.info("🚗 Smart Parking Detection System - Starting")
        print("🚗 Smart Parking Detection System")
        print("=" * 50)
        
        # Load images
        print("Loading images...")
        logger.info("Loading images...")
        if not self.load_images():
            logger.error("Failed to load images")
            return None
        
        print("✓ Images loaded successfully")
        
        # Detect cars in all lanes
        print("\nAnalyzing parking lanes...")
        logger.info("Starting lane analysis...")
        analysis_start = time.time()
        results = self.detect_all_lanes()
        analysis_time = time.time() - analysis_start
        logger.info(f"Lane analysis completed in {analysis_time:.2f} seconds")
        
        # Generate report
        report = self.generate_report(results)
        
        # Print summary
        total_time = time.time() - start_time
        print("\n" + "=" * 50)
        print("DETECTION SUMMARY")
        print("=" * 50)
        print(f"Total Slots: {report['total_slots']}")
        print(f"Occupied: {report['occupied_slots']}")
        print(f"Vacant: {report['vacant_slots']}")
        print(f"Occupancy Rate: {report['occupancy_rate']:.1f}%")
        print(f"\nTimestamp: {report['timestamp_readable']}")
        print(f"Processing Time: {total_time:.2f} seconds")
        print("\nLane Status:")
        for lane in report['lanes']:
            status = "✓" if lane['vacant'] > 0 else "✗"
            print(f"  {status} Lane {lane['lane_number']}: {lane['vacant']}/{lane['total_slots']} vacant ({lane['occupancy_rate']:.1f}%)")
        
        if report['best_lane']:
            print(f"\n🎯 RECOMMENDATION: Go to Lane {report['best_lane']['lane_number']}")
            print(f"   ({report['best_lane']['vacant']} vacant slots available)")
        else:
            print("\n⚠️  NO PARKING AVAILABLE - All slots occupied")
        
        print("=" * 50)
        
        # Visualize
        if visualize:
            logger.info("Generating visualizations...")
            self.visualize_results(report, show_all_lanes)
        
        # Save report
        if save_report:
            self.save_report(report, report_path)
        
        logger.info(f"Detection pipeline completed in {total_time:.2f} seconds")
        return report
    
    def process_video(self, video_path: str, output_path: Optional[str] = None, 
                     frame_skip: int = 1, show_live: bool = False) -> List[dict]:
        """Process video file and return reports for each frame"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            logger.error(f"Could not open video: {video_path}")
            return []
        
        reports = []
        frame_count = 0
        
        # Get first frame as background if not already set
        ret, first_frame = cap.read()
        if ret and self.background is None:
            logger.info("Using first frame as background")
            self.background = first_frame
            self.current_frame = first_frame
            if not self.load_images():
                logger.error("Failed to initialize with first frame")
                cap.release()
                return []
        
        logger.info(f"Processing video: {video_path}")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_skip != 0:
                frame_count += 1
                continue
            
            self.current_frame = frame
            
            # Process frame
            results = self.detect_all_lanes()
            report = self.generate_report(results)
            reports.append(report)
            
            # Show live preview if requested
            if show_live:
                # Draw results on frame
                annotated = frame.copy()
                for lane in report['lanes']:
                    row, row_end, col, col_end = lane['bounds']
                    color = (0, 255, 0) if lane['vacant'] > 0 else (0, 0, 255)
                    cv2.rectangle(annotated, (col, row), (col_end, row_end), color, 2)
                    cv2.putText(annotated, f"L{lane['lane_number']}: {lane['vacant']}V", 
                              (col, row - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                cv2.putText(annotated, f"Vacant: {report['vacant_slots']}/{report['total_slots']}", 
                          (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.imshow('Parking Detection', annotated)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            frame_count += 1
        
        cap.release()
        if show_live:
            cv2.destroyAllWindows()
        
        logger.info(f"Processed {len(reports)} frames from video")
        return reports
    
    def process_camera(self, camera_id: int = 0, frame_skip: int = 5, 
                      background_frames: int = 30) -> None:
        """Process live camera feed"""
        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            logger.error(f"Could not open camera: {camera_id}")
            return
        
        logger.info("Initializing background model...")
        # Initialize background with first N frames
        bg_frames = []
        for _ in range(background_frames):
            ret, frame = cap.read()
            if ret:
                bg_frames.append(frame)
        
        if bg_frames:
            # Average background frames
            self.background = np.mean(bg_frames, axis=0).astype(np.uint8)
            
            # Initialize background subtractor with background frames
            if self.bg_subtractor is not None:
                bg_gray = cv2.cvtColor(self.background, cv2.COLOR_BGR2GRAY)
                for _ in range(self.config.history // 10):
                    self.bg_subtractor.apply(bg_gray)
            
            logger.info("Background model initialized")
        
        frame_count = 0
        
        logger.info("Starting live processing. Press 'q' to quit, 's' to save frame")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_skip != 0:
                frame_count += 1
                continue
            
            self.current_frame = frame
            
            # Process frame
            start_time = time.time()
            results = self.detect_all_lanes()
            report = self.generate_report(results)
            process_time = time.time() - start_time
            
            # Draw results on frame
            annotated = frame.copy()
            for lane in report['lanes']:
                row, row_end, col, col_end = lane['bounds']
                color = (0, 255, 0) if lane['vacant'] > 0 else (0, 0, 255)
                cv2.rectangle(annotated, (col, row), (col_end, row_end), color, 2)
                cv2.putText(annotated, f"L{lane['lane_number']}: {lane['vacant']}V", 
                          (col + 5, row + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Display stats
            stats_text = f"Vacant: {report['vacant_slots']}/{report['total_slots']} | FPS: {1.0/process_time:.1f}"
            cv2.putText(annotated, stats_text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            if report['best_lane']:
                best_text = f"Best: Lane {report['best_lane']['lane_number']}"
                cv2.putText(annotated, best_text, (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            
            cv2.imshow('Live Parking Detection', annotated)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                # Save current frame and report
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                cv2.imwrite(f'parking_frame_{timestamp}.jpg', annotated)
                self.save_report(report, f'parking_report_{timestamp}.json')
                logger.info(f"Saved frame and report: {timestamp}")
            
            frame_count += 1
        
        cap.release()
        cv2.destroyAllWindows()
        logger.info("Camera processing stopped")


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Configure the system with enhanced settings
    config = ParkingConfig(
        current_image_path='car.jpg',  # Update with your paths
        background_image_path='bg.jpg',
        total_slots=36,
        slots_per_lane=6,
        num_lanes=6,
        
        # Choose background subtraction method: "MOG2", "KNN", or "ABS_DIFF"
        bg_subtractor_type="ABS_DIFF",  # Start with ABS_DIFF, try MOG2 for video
        
        # Detection parameters
        adaptive_threshold=True,
        base_threshold=25,
        blur_kernel=(5, 5),
        morph_kernel=(5, 5),
        min_car_area_ratio=0.008,
        max_car_area_ratio=0.3,
        confidence_threshold=0.5,
        
        # Performance settings
        enable_parallel_processing=True,
        max_workers=None,  # Auto-detect
        
        # Advanced options
        use_temporal_filtering=False,  # Enable for video processing
        history=500,
        var_threshold=16.0,
        detect_shadows=True
    )
    
    # Create detector
    detector = ParkingDetector(config)
    
    # Run detection
    report = detector.run(
        visualize=True,
        show_all_lanes=True,  # Set to True to see all lanes
        save_report=True
    )
    
    # Access results programmatically
    if report:
        print(f"\n📊 Quick Access:")
        print(f"Vacant slots: {report['vacant_slots']}")
        if report['best_lane']:
            print(f"Best lane: {report['best_lane']['lane_number']}")
    
    # Example: Process video file
    # video_reports = detector.process_video('parking_video.mp4', frame_skip=10, show_live=True)
    
    # Example: Process live camera feed
    # detector.process_camera(camera_id=0, frame_skip=5, background_frames=30)
