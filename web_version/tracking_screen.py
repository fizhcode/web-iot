"""
Weekly Weight Tracking Screen
Fitur tracking berat badan mingguan dengan visualisasi trend
"""

import pygame
import json
import os
import math
from datetime import datetime, timedelta


class WeeklyTrackingScreen:
    def __init__(self, colors, fonts, menu_button_class, input_box_class, button_class, scrollbar_class, screen_width, screen_height):
        """Initialize weekly tracking screen"""
        self.COLORS = colors
        self.fonts = fonts
        self.SCREEN_WIDTH = screen_width
        self.SCREEN_HEIGHT = screen_height
        
        # Menu button
        self.menu_button = menu_button_class(screen_width)
        self.menu_button.add_menu_item("⚖️ BMI Calculator", "bmi")
        self.menu_button.add_menu_item("📊 Batch Calculator", "batch")
        
        # Data storage
        self.data_file = "weight_tracking.json"
        self.entries = []
        self.load_data()
        
        # Input fields
        self.input_weight = input_box_class(50, 150, 180, 45, "BERAT (kg)", "kg", 'number')
        self.input_notes = input_box_class(250, 150, 300, 45, "CATATAN", "", 'text')
        self.btn_add = button_class(50, 210, 180, 40, "💾 Simpan", primary=True)
        self.btn_reset = button_class(240, 210, 120, 40, "🗑️ Reset", primary=False)
        
        # Scrollbar
        self.scrollbar = scrollbar_class(screen_width - 12, 8, screen_height)
        
        # Message
        self.message = ""
        self.message_color = colors['text_secondary']
        self.message_timer = 0
    
    def load_data(self):
        """Load weight entries from JSON file"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.entries = data.get('entries', [])
            else:
                self.entries = []
        except Exception as e:
            print(f"Error loading data: {e}")
            self.entries = []
    
    def save_data(self):
        """Save weight entries to JSON file"""
        try:
            data = {
                'entries': self.entries,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving data: {e}")
            return False
    
    def add_entry(self):
        """Add new weight entry"""
        weight = self.input_weight.get_value()
        notes = self.input_notes.text.strip()
        
        if weight <= 0 or weight > 300:
            self.show_message("⚠️ Berat harus antara 0-300 kg!", self.COLORS['warning'])
            return
        
        # Calculate week number
        if self.entries:
            last_week = self.entries[-1]['week']
            week = last_week + 1
        else:
            week = 1
        
        entry = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'week': week,
            'weight': weight,
            'notes': notes
        }
        
        self.entries.append(entry)
        
        if self.save_data():
            self.show_message(f"✅ Data week {week} tersimpan!", self.COLORS['success'])
            self.input_weight.clear()
            self.input_notes.clear()
        else:
            self.show_message("❌ Error menyimpan data!", self.COLORS['danger'])
    
    
    def reset_data(self):
        """Reset all tracking data"""
        if not self.entries:
            self.show_message("⚠️ Data sudah kosong!", self.COLORS['warning'])
            return
            
        self.entries = []
        if self.save_data():
            self.show_message("🗑️ Data berhasil di-reset!", self.COLORS['success'])
            # Update scrollbar immediately
            total_height = 650
            self.scrollbar.update_content_height(total_height)
        else:
            self.show_message("❌ Error menghapus data!", self.COLORS['danger'])

    def get_stats(self):
        """Calculate statistics from entries"""
        if not self.entries:
            return None
        
        weights = [e['weight'] for e in self.entries]
        return {
            'min': min(weights),
            'max': max(weights),
            'avg': sum(weights) / len(weights),
            'latest': weights[-1] if weights else 0,
            'change': weights[-1] - weights[0] if len(weights) > 1 else 0
        }
    
    def show_message(self, msg, color=None):
        """Show temporary message"""
        self.message = msg
        self.message_color = color if color else self.COLORS['text_secondary']
        self.message_timer = 180
    
    def handle_event(self, event, screen_w):
        """Handle events"""
        # Handle menu button
        menu_action = self.menu_button.handle_event(event, screen_w)
        if menu_action:
            return menu_action
        
        self.scrollbar.handle_event(event)
        self.input_weight.handle_event(event)
        self.input_notes.handle_event(event)
        
        
        if self.btn_add.handle_event(event):
            self.add_entry()
            
        if self.btn_reset.handle_event(event):
            self.reset_data()
        
        return None
    
    def update(self):
        """Update screen state"""
        self.input_weight.update()
        self.input_notes.update()
        
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer == 0:
                self.message = ""
        
        # Update scrollbar content height
        total_height = 650 + len(self.entries) * 50
        self.scrollbar.update_content_height(total_height)
    
    def draw_trend_chart(self, surface, x, y, width, height):
        """Draw trend line chart"""
        font_info = self.fonts['info']
        
        if len(self.entries) < 2:
            # Not enough data for chart
            no_data_text = "Minimal 2 minggu untuk grafik" if self.entries else "Belum ada data"
            text_surf = font_info.render(no_data_text, True, self.COLORS['text_muted'])
            text_rect = text_surf.get_rect(center=(x + width//2, y + height//2))
            surface.blit(text_surf, text_rect)
            return
        
        # Get weights
        weights = [e['weight'] for e in self.entries]
        weeks = [e['week'] for e in self.entries]
        
        # Calculate range
        min_weight = min(weights) - 2
        max_weight = max(weights) + 2
        weight_range = max_weight - min_weight
        
        # Draw background
        chart_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, self.COLORS['bg_card'], chart_rect, border_radius=12)
        pygame.draw.rect(surface, self.COLORS['border'], chart_rect, 1, border_radius=12)
        
        # Chart area (with padding)
        padding = 40
        chart_x = x + padding
        chart_y = y + padding
        chart_w = width - padding * 2
        chart_h = height - padding * 2
        
        # Draw grid lines
        for i in range(5):
            grid_y = chart_y + (chart_h / 4) * i
            pygame.draw.line(surface, self.COLORS['border'], 
                           (chart_x, grid_y), (chart_x + chart_w, grid_y), 1)
        
        # Draw data points and lines
        points = []
        for i, (week, weight) in enumerate(zip(weeks, weights)):
            # Calculate position
            px = chart_x + (i / (len(weeks) - 1)) * chart_w if len(weeks) > 1 else chart_x + chart_w/2
            py = chart_y + chart_h - ((weight - min_weight) / weight_range) * chart_h
            points.append((int(px), int(py)))
            
            # Draw point
            pygame.draw.circle(surface, self.COLORS['accent'], (int(px), int(py)), 6)
            pygame.draw.circle(surface, self.COLORS['bg_primary'], (int(px), int(py)), 3)
            
            # Draw week label
            week_text = font_info.render(f"W{week}", True, self.COLORS['text_muted'])
            week_rect = week_text.get_rect(centerx=px, top=chart_y + chart_h + 5)
            surface.blit(week_text, week_rect)
        
        # Draw lines connecting points
        if len(points) > 1:
            pygame.draw.lines(surface, self.COLORS['accent'], False, points, 2)
        
        # Draw Y-axis labels
        for i in range(3):
            label_weight = min_weight + (weight_range * i / 2)
            label_y = chart_y + chart_h - (chart_h * i / 2)
            label_text = font_info.render(f"{label_weight:.0f}kg", True, self.COLORS['text_muted'])
            label_rect = label_text.get_rect(right=chart_x - 5, centery=label_y)
            surface.blit(label_text, label_rect)
    
    def draw(self, surface, screen_w, screen_h):
        """Draw screen"""
        self.scrollbar.screen_height = screen_h
        self.scrollbar.x = screen_w - 12
        scroll_offset = self.scrollbar.get_offset()
        
        # Animated background
        time_ms = pygame.time.get_ticks()
        for i in range(3):
            x = screen_w // 2 + math.sin(time_ms / 3000 + i * 2) * 100
            y = 350 + math.cos(time_ms / 4000 + i * 2) * 150
            radius = 100 + i * 50
            s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.COLORS['success'], 8), (radius, radius), radius)
            surface.blit(s, (x - radius, y - radius + scroll_offset))
        
        # Menu button
        self.menu_button.draw(surface)
        
        # Header
        content_y = scroll_offset
        font_title = self.fonts['title']
        font_subtitle = self.fonts['subtitle']
        font_label = self.fonts['label']
        font_input = self.fonts['input']
        font_info = self.fonts['info']
        
        title_surface = font_title.render("💪 Mulai Hidup Sehat", True, self.COLORS['success'])
        title_rect = title_surface.get_rect(centerx=screen_w // 2, top=70 + content_y)
        surface.blit(title_surface, title_rect)
        
        subtitle_surface = font_subtitle.render("Tracking Berat Badan Mingguan", True, self.COLORS['text_secondary'])
        subtitle_rect = subtitle_surface.get_rect(centerx=screen_w // 2, top=title_rect.bottom + 10)
        surface.blit(subtitle_surface, subtitle_rect)
        
        # Side-by-side layout
        section_y = subtitle_rect.bottom + 20 + content_y
        left_x = (screen_w - 860) // 2
        
        # Input card (left)
        input_card = pygame.Rect(left_x, section_y, 400, 120)
        pygame.draw.rect(surface, self.COLORS['bg_card'], input_card, border_radius=16)
        pygame.draw.rect(surface, self.COLORS['border'], input_card, 1, border_radius=16)
        
        self.input_weight.rect.x = left_x + 20
        self.input_weight.rect.y = section_y + 30
        self.input_weight.rect.width = 160
        
        self.input_notes.rect.x = left_x + 200
        self.input_notes.rect.y = section_y + 30
        self.input_notes.rect.width = 180
        
        
        self.btn_add.rect.x = left_x + 20
        self.btn_add.rect.y = section_y + 75
        self.btn_add.rect.width = 230
        
        self.btn_reset.rect.x = left_x + 260
        self.btn_reset.rect.y = section_y + 75
        self.btn_reset.rect.width = 120
        
        self.input_weight.draw(surface)
        self.input_notes.draw(surface)
        self.btn_add.draw(surface)
        self.btn_reset.draw(surface)
        
        # Chart card (right)
        chart_x = left_x + 420
        chart_card = pygame.Rect(chart_x, section_y, 440, 250)
        pygame.draw.rect(surface, self.COLORS['bg_card'], chart_card, border_radius=16)
        pygame.draw.rect(surface, self.COLORS['border'], chart_card, 1, border_radius=16)
        
        # Chart title
        chart_title = font_label.render("📈 TREND BERAT BADAN", True, self.COLORS['text_secondary'])
        surface.blit(chart_title, (chart_x + 20, section_y + 10))
        
        # Draw chart
        self.draw_trend_chart(surface, chart_x + 10, section_y + 40, 420, 200)
        
        # Message
        if self.message:
            msg_y = section_y + 135
            msg_surface = font_info.render(self.message, True, self.message_color)
            msg_rect = msg_surface.get_rect(centerx=screen_w // 2, top=msg_y)
            surface.blit(msg_surface, msg_rect)
        
        # History table
        table_y = section_y + 280
        table_x = left_x
        
        # Table label
        table_label = font_label.render("📋 RIWAYAT DATA", True, self.COLORS['text_secondary'])
        surface.blit(table_label, (table_x, table_y))
        
        header_y = table_y + 30
        header_rect = pygame.Rect(table_x, header_y, 860, 35)
        pygame.draw.rect(surface, self.COLORS['bg_secondary'], header_rect, border_radius=8)
        
        headers = ["Minggu", "Tanggal", "Berat", "Perubahan", "Catatan"]
        col_widths = [100, 150, 120, 150, 340]
        col_x = table_x + 10
        
        for header, width in zip(headers, col_widths):
            header_text = font_label.render(header, True, self.COLORS['text_secondary'])
            surface.blit(header_text, (col_x, header_y + 10))
            col_x += width
        
        # Table rows
        for idx, entry in enumerate(self.entries):
            row_y = header_y + 45 + idx * 50
            
            row_rect = pygame.Rect(table_x, row_y, 860, 45)
            bg_color = self.COLORS['bg_card'] if idx % 2 == 0 else self.COLORS['bg_secondary']
            pygame.draw.rect(surface, bg_color, row_rect, border_radius=6)
            
            # Week
            week_text = font_input.render(f"{entry['week']}", True, self.COLORS['text_primary'])
            surface.blit(week_text, (table_x + 40, row_y + 12))
            
            # Date
            date_text = font_info.render(entry['date'], True, self.COLORS['text_secondary'])
            surface.blit(date_text, (table_x + 110, row_y + 15))
            
            # Weight
            weight_text = font_input.render(f"{entry['weight']:.1f} kg", True, self.COLORS['accent'])
            surface.blit(weight_text, (table_x + 270, row_y + 12))
            
            # Change
            if idx > 0:
                change = entry['weight'] - self.entries[idx-1]['weight']
                change_color = self.COLORS['success'] if change < 0 else self.COLORS['danger'] if change > 0 else self.COLORS['text_muted']
                change_icon = "↓" if change < 0 else "↑" if change > 0 else "→"
                change_text = font_info.render(f"{change:+.1f} kg {change_icon}", True, change_color)
                surface.blit(change_text, (table_x + 410, row_y + 15))
            else:
                first_text = font_info.render("(Awal)", True, self.COLORS['text_muted'])
                surface.blit(first_text, (table_x + 410, row_y + 15))
            
            # Notes
            notes_text = entry.get('notes', '')[:40]
            if len(entry.get('notes', '')) > 40:
                notes_text += "..."
            notes_surf = font_info.render(notes_text, True, self.COLORS['text_muted'])
            surface.blit(notes_surf, (table_x + 560, row_y + 15))
        
        # Empty state
        if not self.entries:
            empty_y = header_y + 60
            empty_text = font_subtitle.render("Belum ada data. Mulai tracking berat badan Anda!", True, self.COLORS['text_muted'])
            empty_rect = empty_text.get_rect(centerx=screen_w // 2, top=empty_y)
            surface.blit(empty_text, empty_rect)
        
        # Statistics footer
        stats = self.get_stats()
        if stats:
            stats_y = max(screen_h - 40, table_y + 50 + len(self.entries) * 50)
            stats_text = f"📊 Min: {stats['min']:.1f}kg | Max: {stats['max']:.1f}kg | Avg: {stats['avg']:.1f}kg | Total Perubahan: {stats['change']:+.1f}kg"
            stats_surf = font_info.render(stats_text, True, self.COLORS['text_secondary'])
            stats_rect = stats_surf.get_rect(centerx=screen_w // 2, top=stats_y)
            surface.blit(stats_surf, stats_rect)
        
        # Scrollbar
        self.scrollbar.draw(surface)
