import pygame
import asyncio
import pygame.freetype
import sys
import math
import csv
import json
import os
from datetime import datetime, timedelta
# from tkinter import Tk, filedialog
# Tk().withdraw()  # Hide tkinter root window

# Mock Tkinter for Web
class Tk:
    def withdraw(self): pass

class filedialog:
    @staticmethod
    def askopenfilename(**kwargs): return None
    @staticmethod
    def asksaveasfilename(**kwargs): return None

# Import modules
from utils import get_bmi_category, calculate_ideal_weight
from tracking_screen import WeeklyTrackingScreen

# Initialize Pygame
pygame.init()

# ==================== CONSTANTS ====================
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 700

# Colors - Modern Dark Theme
COLORS = {
    'bg_primary': (15, 15, 26),
    'bg_secondary': (22, 33, 62),
    'bg_card': (26, 26, 46),
    'accent': (0, 212, 255),
    'accent_dark': (0, 168, 204),
    'accent_glow': (0, 212, 255, 50),
    'purple': (124, 58, 237),
    'pink': (236, 72, 153),
    'orange': (249, 115, 22),
    'text_primary': (255, 255, 255),
    'text_secondary': (160, 160, 170),
    'text_muted': (82, 82, 91),
    'success': (16, 185, 129),
    'warning': (245, 158, 11),
    'danger': (239, 68, 68),
    'border': (42, 42, 74),
    'input_bg': (30, 30, 63),
    'button_secondary': (45, 45, 90),
}

# ==================== PYGAME SETUP ====================
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Sehat Jare | Kelompok 9")
clock = pygame.time.Clock()

# Fonts
try:
    font_title = pygame.font.SysFont('Segoe UI', 36, bold=True)
    font_subtitle = pygame.font.SysFont('Segoe UI', 14)
    font_label = pygame.font.SysFont('Segoe UI', 13, bold=True)
    font_input = pygame.font.SysFont('Segoe UI', 16)
    font_button = pygame.font.SysFont('Segoe UI', 14, bold=True)
    font_bmi_large = pygame.font.SysFont('Segoe UI', 72, bold=True)
    font_status = pygame.font.SysFont('Segoe UI', 18, bold=True)
    font_info = pygame.font.SysFont('Segoe UI', 12)
    font_menu_title = pygame.font.SysFont('Segoe UI', 42, bold=True)
    font_menu_item = pygame.font.SysFont('Segoe UI', 16, bold=True)
    font_menu_desc = pygame.font.SysFont('Segoe UI', 11)
except:
    font_title = pygame.font.Font(None, 42)
    font_subtitle = pygame.font.Font(None, 18)
    font_label = pygame.font.Font(None, 16)
    font_input = pygame.font.Font(None, 20)
    font_button = pygame.font.Font(None, 18)
    font_bmi_large = pygame.font.Font(None, 80)
    font_status = pygame.font.Font(None, 24)
    font_info = pygame.font.Font(None, 16)
    font_menu_title = pygame.font.Font(None, 48)
    font_menu_item = pygame.font.Font(None, 20)
    font_menu_desc = pygame.font.Font(None, 14)

# ==================== SCREEN MANAGER ====================
class ScreenManager:
    def __init__(self):
        self.current_screen = "bmi"  # Start with BMI calculator
        self.screens = {}
        self.transition_alpha = 0
        self.transitioning = False
        self.next_screen = None
        
    def add_screen(self, name, screen_obj):
        self.screens[name] = screen_obj
        
    def switch_to(self, screen_name):
        if screen_name in self.screens:
            self.current_screen = screen_name
            if hasattr(self.screens[screen_name], 'on_enter'):
                self.screens[screen_name].on_enter()
    
    def get_current(self):
        return self.screens.get(self.current_screen)

screen_manager = ScreenManager()

# ==================== MENU CARD ====================
class MenuCard:
    def __init__(self, x, y, width, height, icon, title, description, color, action):
        self.rect = pygame.Rect(x, y, width, height)
        self.icon = icon
        self.title = title
        self.description = description
        self.color = color
        self.action = action
        self.hovered = False
        self.hover_offset = 0
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Only left click
            if self.rect.collidepoint(event.pos):
                return self.action
        return None
    
    def update(self):
        target = -5 if self.hovered else 0
        self.hover_offset += (target - self.hover_offset) * 0.2
        
    def draw(self, surface):
        # Draw card with hover effect
        draw_rect = self.rect.copy()
        draw_rect.y += self.hover_offset
        
        # Card background
        pygame.draw.rect(surface, COLORS['bg_card'], draw_rect, border_radius=20)
        
        # Gradient accent line at top
        accent_rect = pygame.Rect(draw_rect.x, draw_rect.y, draw_rect.width, 4)
        pygame.draw.rect(surface, self.color, accent_rect, border_radius=2)
        
        # Border
        border_color = self.color if self.hovered else COLORS['border']
        pygame.draw.rect(surface, border_color, draw_rect, 2, border_radius=20)
        
        # Glow effect when hovered
        if self.hovered:
            glow_rect = draw_rect.inflate(8, 8)
            s = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(s, (*self.color, 30), s.get_rect(), border_radius=24)
            surface.blit(s, glow_rect.topleft)
        
        # Icon
        icon_surface = font_menu_title.render(self.icon, True, self.color)
        icon_rect = icon_surface.get_rect(centerx=draw_rect.centerx, top=draw_rect.y + 25)
        surface.blit(icon_surface, icon_rect)
        
        # Title
        title_surface = font_menu_item.render(self.title, True, COLORS['text_primary'])
        title_rect = title_surface.get_rect(centerx=draw_rect.centerx, top=icon_rect.bottom + 15)
        surface.blit(title_surface, title_rect)
        
        # Description
        desc_surface = font_menu_desc.render(self.description, True, COLORS['text_secondary'])
        desc_rect = desc_surface.get_rect(centerx=draw_rect.centerx, top=title_rect.bottom + 8)
        surface.blit(desc_surface, desc_rect)

# ==================== BACK BUTTON ====================
class BackButton:
    def __init__(self):
        self.rect = pygame.Rect(20, 20, 100, 40)
        self.hovered = False
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Only left click
            if self.rect.collidepoint(event.pos):
                return "home"
        return None
    
    def draw(self, surface):
        color = COLORS['accent'] if self.hovered else COLORS['button_secondary']
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        
        text = "← Kembali"
        text_color = COLORS['bg_primary'] if self.hovered else COLORS['text_secondary']
        text_surface = font_button.render(text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

# ==================== MENU BUTTON ====================
class MenuButton:
    def __init__(self, screen_w):
        self.rect = pygame.Rect(screen_w - 60, 20, 45, 45)
        self.hovered = False
        self.expanded = False
        self.menu_items = []
        self.hovered_item = -1
        
    def add_menu_item(self, text, action):
        """Add menu item with text and action"""
        self.menu_items.append({'text': text, 'action': action})
    
    def handle_event(self, event, screen_w):
        # Update position for responsive design
        self.rect.x = screen_w - 60
        
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            
            # Check hover on menu items when expanded
            if self.expanded:
                self.hovered_item = -1
                for i in range(len(self.menu_items)):
                    item_rect = pygame.Rect(
                        self.rect.x - 150, 
                        self.rect.bottom + 10 + i * 45, 
                        160, 40
                    )
                    if item_rect.collidepoint(event.pos):
                        self.hovered_item = i
                        break
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.expanded = not self.expanded
                return None
            
            # Check click on menu items
            if self.expanded:
                for i in range(len(self.menu_items)):
                    item_rect = pygame.Rect(
                        self.rect.x - 150, 
                        self.rect.bottom + 10 + i * 45, 
                        160, 40
                    )
                    if item_rect.collidepoint(event.pos):
                        action = self.menu_items[i]['action']
                        self.expanded = False
                        return action
                
                # Click outside closes menu
                self.expanded = False
        
        return None
    
    def draw(self, surface):
        # Main button
        color = COLORS['accent'] if self.hovered else COLORS['button_secondary']
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        
        # Three dots icon (⋮)
        dot_color = COLORS['bg_primary'] if self.hovered else COLORS['text_primary']
        center_x = self.rect.centerx
        center_y = self.rect.centery
        
        for i in range(3):
            dot_y = center_y - 12 + i * 12
            pygame.draw.circle(surface, dot_color, (center_x, dot_y), 3)
        
        # Draw dropdown menu when expanded
        if self.expanded:
            for i, item in enumerate(self.menu_items):
                item_rect = pygame.Rect(
                    self.rect.x - 150, 
                    self.rect.bottom + 10 + i * 45, 
                    160, 40
                )
                
                # Background
                bg_color = COLORS['accent'] if i == self.hovered_item else COLORS['bg_card']
                pygame.draw.rect(surface, bg_color, item_rect, border_radius=8)
                pygame.draw.rect(surface, COLORS['border'], item_rect, 1, border_radius=8)
                
                # Text
                text_color = COLORS['bg_primary'] if i == self.hovered_item else COLORS['text_primary']
                text_surface = font_button.render(item['text'], True, text_color)
                text_rect = text_surface.get_rect(center=item_rect.center)
                surface.blit(text_surface, text_rect)

# ==================== INPUT FIELDS ====================
class InputBox:
    def __init__(self, x, y, w, h, label, suffix='', input_type='text'):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.suffix = suffix
        self.input_type = input_type
        self.text = ''
        self.active = False
        self.color = COLORS['border']
        self.cursor_visible = True
        self.cursor_timer = 0
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Only left click
            self.active = self.rect.collidepoint(event.pos)
            self.color = COLORS['accent'] if self.active else COLORS['border']
            
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_TAB:
                return 'next'
            elif event.key == pygame.K_RETURN:
                return 'submit'
            else:
                char = event.unicode
                if self.input_type == 'number':
                    if char.isdigit() or (char == '.' and '.' not in self.text):
                        if len(self.text) < 6:
                            self.text += char
                elif len(self.text) < 20:
                    self.text += char
        return None
    
    def update(self):
        self.cursor_timer += 1
        if self.cursor_timer >= 30:
            self.cursor_timer = 0
            self.cursor_visible = not self.cursor_visible
            
    def draw(self, surface):
        # Label
        label_surface = font_label.render(self.label, True, COLORS['text_secondary'])
        surface.blit(label_surface, (self.rect.x, self.rect.y - 25))
        
        # Input background
        pygame.draw.rect(surface, COLORS['input_bg'], self.rect, border_radius=12)
        
        # Border
        border_color = COLORS['accent'] if self.active else COLORS['border']
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=12)
        
        # Glow effect when active
        if self.active:
            glow_rect = self.rect.inflate(6, 6)
            s = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(s, (*COLORS['accent'], 30), s.get_rect(), border_radius=14)
            surface.blit(s, glow_rect.topleft)
        
        # Text
        text_surface = font_input.render(self.text, True, COLORS['text_primary'])
        text_x = self.rect.x + 15
        surface.blit(text_surface, (text_x, self.rect.y + (self.rect.height - text_surface.get_height()) // 2))
        
        # Cursor
        if self.active and self.cursor_visible:
            cursor_x = text_x + text_surface.get_width() + 2
            cursor_y = self.rect.y + 10
            pygame.draw.line(surface, COLORS['text_primary'], (cursor_x, cursor_y), (cursor_x, cursor_y + 25), 2)
        
        # Suffix
        if self.suffix:
            suffix_surface = font_input.render(self.suffix, True, COLORS['text_muted'])
            surface.blit(suffix_surface, (self.rect.right - suffix_surface.get_width() - 15, 
                                          self.rect.y + (self.rect.height - suffix_surface.get_height()) // 2))
    
    def get_value(self):
        try:
            return float(self.text) if self.text else 0
        except:
            return 0
    
    def clear(self):
        self.text = ''

# ==================== DROPDOWN ====================
class Dropdown:
    def __init__(self, x, y, w, h, label, options):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.options = options
        self.selected = None
        self.expanded = False
        self.hover_index = -1
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Only left click
            if self.rect.collidepoint(event.pos):
                self.expanded = not self.expanded
            elif self.expanded:
                for i, option in enumerate(self.options):
                    option_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.height + i * 40, 
                                              self.rect.width, 40)
                    if option_rect.collidepoint(event.pos):
                        self.selected = option
                        self.expanded = False
                        return
                self.expanded = False
                
        if event.type == pygame.MOUSEMOTION and self.expanded:
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.height + i * 40, 
                                          self.rect.width, 40)
                if option_rect.collidepoint(event.pos):
                    self.hover_index = i
                    return
            self.hover_index = -1
    
    def draw(self, surface):
        # Label
        label_surface = font_label.render(self.label, True, COLORS['text_secondary'])
        surface.blit(label_surface, (self.rect.x, self.rect.y - 25))
        
        # Main box
        pygame.draw.rect(surface, COLORS['input_bg'], self.rect, border_radius=12)
        border_color = COLORS['accent'] if self.expanded else COLORS['border']
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=12)
        
        # Selected text
        display_text = self.selected if self.selected else "Pilih jenis kelamin"
        text_color = COLORS['text_primary'] if self.selected else COLORS['text_muted']
        text_surface = font_input.render(display_text, True, text_color)
        surface.blit(text_surface, (self.rect.x + 15, self.rect.y + (self.rect.height - text_surface.get_height()) // 2))
        
        # Arrow
        arrow = "▼" if not self.expanded else "▲"
        arrow_surface = font_input.render(arrow, True, COLORS['text_muted'])
        surface.blit(arrow_surface, (self.rect.right - 30, self.rect.y + (self.rect.height - arrow_surface.get_height()) // 2))
        
        # Dropdown options
        if self.expanded:
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.height + i * 40, 
                                          self.rect.width, 40)
                bg_color = COLORS['bg_secondary'] if i == self.hover_index else COLORS['input_bg']
                pygame.draw.rect(surface, bg_color, option_rect, border_radius=8 if i == len(self.options) - 1 else 0)
                pygame.draw.rect(surface, COLORS['border'], option_rect, 1, border_radius=0)
                
                option_surface = font_input.render(option, True, COLORS['text_primary'])
                surface.blit(option_surface, (option_rect.x + 15, option_rect.y + (40 - option_surface.get_height()) // 2))
    
    def clear(self):
        self.selected = None
        self.expanded = False

# ==================== BUTTON ====================
class Button:
    def __init__(self, x, y, w, h, text, primary=True):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.primary = primary
        self.hovered = False
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Only left click
            if self.rect.collidepoint(event.pos):
                return True
        return False
    
    def draw(self, surface):
        if self.primary:
            color = COLORS['accent_dark'] if self.hovered else COLORS['accent']
            pygame.draw.rect(surface, color, self.rect, border_radius=12)
            
            if self.hovered:
                glow_rect = self.rect.inflate(8, 8)
                s = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(s, (*COLORS['accent'], 40), s.get_rect(), border_radius=16)
                surface.blit(s, glow_rect.topleft)
        else:
            color = COLORS['border'] if self.hovered else COLORS['button_secondary']
            pygame.draw.rect(surface, color, self.rect, border_radius=12)
            pygame.draw.rect(surface, COLORS['border'], self.rect, 2, border_radius=12)
        
        text_color = COLORS['bg_primary'] if self.primary else COLORS['text_secondary']
        if self.hovered and not self.primary:
            text_color = COLORS['text_primary']
        text_surface = font_button.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

# ==================== SCROLLBAR ====================
class Scrollbar:
    def __init__(self, x, width, screen_height):
        self.x = x
        self.width = width
        self.screen_height = screen_height
        self.content_height = screen_height
        self.scroll_offset = 0
        self.max_scroll = 0
        self.dragging = False
        self.drag_start_y = 0
        self.drag_start_offset = 0
        self.visible = False
        self.hover = False
        self.thumb_rect = pygame.Rect(0, 0, 0, 0)
        self.always_allow_scroll = True
        
    def update_content_height(self, content_height):
        self.content_height = content_height
        self.max_scroll = max(0, content_height - self.screen_height + 100)
        self.visible = self.max_scroll > 0 or self.always_allow_scroll
        self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset))
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            if self.max_scroll > 0:
                self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset - event.y * 30))
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.thumb_rect.collidepoint(event.pos):
                self.dragging = True
                self.drag_start_y = event.pos[1]
                self.drag_start_offset = self.scroll_offset
                
        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
            
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.thumb_rect.collidepoint(event.pos)
            if self.dragging:
                track_height = self.screen_height - 40
                thumb_height = max(40, (self.screen_height / max(1, self.content_height)) * track_height)
                available_track = track_height - thumb_height
                
                if available_track > 0:
                    delta_y = event.pos[1] - self.drag_start_y
                    delta_scroll = (delta_y / available_track) * self.max_scroll
                    self.scroll_offset = max(0, min(self.max_scroll, self.drag_start_offset + delta_scroll))
    
    def get_offset(self):
        return -self.scroll_offset
    
    def draw(self, surface):
        if self.max_scroll <= 0:
            return
            
        track_rect = pygame.Rect(self.x, 20, self.width, self.screen_height - 40)
        pygame.draw.rect(surface, COLORS['border'], track_rect, border_radius=4)
        
        track_height = self.screen_height - 40
        thumb_height = max(40, (self.screen_height / max(1, self.content_height)) * track_height)
        available_track = track_height - thumb_height
        
        if self.max_scroll > 0:
            thumb_y = 20 + (self.scroll_offset / self.max_scroll) * available_track
        else:
            thumb_y = 20
            
        self.thumb_rect = pygame.Rect(self.x, thumb_y, self.width, thumb_height)
        
        if self.dragging:
            thumb_color = COLORS['accent']
        elif self.hover:
            thumb_color = COLORS['accent_dark']
        else:
            thumb_color = COLORS['text_muted']
            
        pygame.draw.rect(surface, thumb_color, self.thumb_rect, border_radius=4)

# ==================== BMI FUNCTIONS ====================
def get_bmi_category(bmi):
    if bmi < 16.0:
        return {'status': 'Sangat Kurus', 'emoji': '🔴', 'color': COLORS['danger'], 'recommendation': 'Segera konsultasi ke dokter!', 'motivation': 'Kesehatan adalah prioritas utama, jangan ragu cari bantuan profesional.'}
    elif bmi < 17.0:
        return {'status': 'Kurus', 'emoji': '🟠', 'color': (255, 107, 107), 'recommendation': 'Perlu menambah berat badan', 'motivation': 'Setiap langkah kecil menuju berat ideal sangat berarti!'}
    elif bmi < 18.5:
        return {'status': 'Agak Kurus', 'emoji': '🟡', 'color': COLORS['warning'], 'recommendation': 'Sedikit di bawah normal', 'motivation': 'Ayo tingkatkan asupan nutrisi untuk tubuh yang lebih kuat!'}
    elif bmi < 25.0:
        return {'status': 'Normal', 'emoji': '🟢', 'color': COLORS['success'], 'recommendation': 'Pertahankan pola hidup sehat!', 'motivation': 'Luar biasa! Terus jaga gaya hidup sehatmu ini.'}
    elif bmi < 30.0:
        return {'status': 'Kelebihan Berat', 'emoji': '🟡', 'color': COLORS['warning'], 'recommendation': 'Perlu menurunkan berat badan', 'motivation': 'Kamu pasti bisa! Mulai dengan perubahan kecil hari ini.'}
    elif bmi < 35.0:
        return {'status': 'Obesitas I', 'emoji': '🟠', 'color': (255, 107, 107), 'recommendation': 'Konsultasi ke dokter disarankan', 'motivation': 'Fokus pada kesehatanmu, perjalanan panjang dimulai dari satu langkah.'}
    elif bmi < 40.0:
        return {'status': 'Obesitas II', 'emoji': '🔴', 'color': COLORS['danger'], 'recommendation': 'Segera konsultasi ke dokter!', 'motivation': 'Jangan menyerah, kesehatanmu sangat berharga untuk diperjuangkan.'}
    else:
        return {'status': 'Obesitas III', 'emoji': '🔴', 'color': COLORS['danger'], 'recommendation': 'Sangat perlu penanganan medis!', 'motivation': 'Ambil tindakan sekarang demi masa depan yang lebih sehat.'}

def calculate_ideal_weight(height, gender):
    if gender == 'Laki-laki':
        return 50 + 0.9 * (height - 152) if height >= 152 else 50 - 0.9 * (152 - height)
    else:
        return 45.5 + 0.9 * (height - 152) if height >= 152 else 45.5 - 0.9 * (152 - height)

def calculate_normal_range(height):
    height_m = height / 100
    return 18.5 * (height_m ** 2), 24.9 * (height_m ** 2)

# ==================== DRAW FUNCTIONS ====================
def draw_bmi_bar(surface, x, y, width, height, bmi):
    segments = [
        (0.15, COLORS['danger']),
        (0.05, (255, 107, 107)),
        (0.08, COLORS['warning']),
        (0.35, COLORS['success']),
        (0.12, COLORS['warning']),
        (0.25, COLORS['danger']),
    ]
    
    current_x = x
    for width_pct, color in segments:
        seg_width = width * width_pct
        pygame.draw.rect(surface, color, (current_x, y, seg_width, height), border_radius=0)
        current_x += seg_width
    
    pygame.draw.rect(surface, segments[0][1], (x, y, 10, height), border_radius=5)
    pygame.draw.rect(surface, segments[-1][1], (x + width - 10, y, 10, height), border_radius=5)
    
    bmi_clamped = max(15, min(40, bmi))
    pointer_pct = (bmi_clamped - 15) / 25
    pointer_x = x + width * pointer_pct
    
    pygame.draw.circle(surface, COLORS['text_primary'], (int(pointer_x), y + height // 2), 12)
    pygame.draw.circle(surface, COLORS['accent'], (int(pointer_x), y + height // 2), 6)
    
    labels = [("Kurus", x + 10), ("Normal", x + width * 0.38), ("Obesitas", x + width - 50)]
    for label, lx in labels:
        label_surface = font_info.render(label, True, COLORS['text_muted'])
        surface.blit(label_surface, (lx, y + height + 8))

def draw_result_card(surface, x, y, width, result):
    card_rect = pygame.Rect(x, y, width, 330)
    pygame.draw.rect(surface, COLORS['bg_card'], card_rect, border_radius=20)
    pygame.draw.rect(surface, COLORS['border'], card_rect, 1, border_radius=20)
    
    bmi_text = f"{result['bmi']:.1f}"
    bmi_surface = font_bmi_large.render(bmi_text, True, result['category']['color'])
    bmi_rect = bmi_surface.get_rect(centerx=x + width // 2, top=y + 15)
    surface.blit(bmi_surface, bmi_rect)
    
    status_text = f"{result['category']['emoji']} {result['category']['status']}"
    status_surface = font_status.render(status_text, True, result['category']['color'])
    status_rect = status_surface.get_rect(centerx=x + width // 2, top=bmi_rect.bottom + 5)
    surface.blit(status_surface, status_rect)
    
    draw_bmi_bar(surface, x + 30, status_rect.bottom + 20, width - 60, 12, result['bmi'])
    
    info_y = status_rect.bottom + 60
    info_items = [
        ("Berat Ideal", f"{result['ideal_weight']:.1f} kg"),
        ("Selisih", f"{result['diff']:+.1f} kg"),
        ("Rentang Normal", f"{result['range'][0]:.1f} - {result['range'][1]:.1f} kg"),
    ]
    
    col_width = (width - 40) // 2
    for i, (label, value) in enumerate(info_items):
        if i == 2:
            ix = x + 20
            iw = width - 40
        else:
            ix = x + 20 + (i % 2) * col_width
            iw = col_width - 10
        
        iy = info_y if i < 2 else info_y + 50
        
        info_rect = pygame.Rect(ix, iy, iw, 45)
        pygame.draw.rect(surface, COLORS['input_bg'], info_rect, border_radius=10)
        
        label_surface = font_info.render(label, True, COLORS['text_muted'])
        surface.blit(label_surface, (ix + 10, iy + 5))
        
        value_color = COLORS['danger'] if i == 1 and result['diff'] > 0 else (
            COLORS['success'] if i == 1 and result['diff'] < 0 else COLORS['text_primary'])
        value_surface = font_input.render(value, True, value_color)
        surface.blit(value_surface, (ix + 10, iy + 22))
    
    rec_y = info_y + 105
    rec_text = f"💡 {result['category']['recommendation']}"
    rec_surface = font_info.render(rec_text, True, COLORS['text_secondary'])
    rec_rect = rec_surface.get_rect(centerx=x + width // 2, top=rec_y)
    surface.blit(rec_surface, rec_rect)
    
    # Motivation
    mot_y = rec_rect.bottom + 10
    mot_text = f"✨ {result['category']['motivation']}"
    mot_surface = font_input.render(mot_text, True, COLORS['accent'])
    # Scale down if too wide
    if mot_surface.get_width() > width - 40:
        scale_factor = (width - 40) / mot_surface.get_width()
        new_size = (int(mot_surface.get_width() * scale_factor), int(mot_surface.get_height() * scale_factor))
        mot_surface = pygame.transform.smoothscale(mot_surface, new_size)
    
    mot_rect = mot_surface.get_rect(centerx=x + width // 2, top=mot_y)
    surface.blit(mot_surface, mot_rect)

# ==================== HOME SCREEN ====================
class HomeScreen:
    def __init__(self):
        self.menu_cards = []
        self.create_menu_cards()
        
    def create_menu_cards(self):
        card_width = 200
        card_height = 140
        gap = 20
        start_x = (SCREEN_WIDTH - (card_width * 2 + gap)) // 2
        start_y = 250  # Center vertically more
        
        menu_items = [
            ("⚖️", "Kalkulator BMI", "Hitung berat badan ideal", COLORS['accent'], "bmi"),
            ("📊", "Batch Calculator", "Import/Export data BMI", COLORS['purple'], "batch"),
        ]
        
        for i, (icon, title, desc, color, action) in enumerate(menu_items):
            col = i % 2
            row = i // 2
            x = start_x + col * (card_width + gap)
            y = start_y + row * (card_height + gap)
            self.menu_cards.append(MenuCard(x, y, card_width, card_height, icon, title, desc, color, action))
    
    def handle_event(self, event):
        for card in self.menu_cards:
            action = card.handle_event(event)
            if action:
                return action
        return None
    
    def update(self):
        for card in self.menu_cards:
            card.update()
    
    def draw(self, surface, screen_w, screen_h):
        # Animated background
        time_ms = pygame.time.get_ticks()
        for i in range(3):
            x = screen_w // 2 + math.sin(time_ms / 3000 + i * 2) * 100
            y = 350 + math.cos(time_ms / 4000 + i * 2) * 150
            radius = 100 + i * 50
            s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*COLORS['accent'], 8), (radius, radius), radius)
            surface.blit(s, (x - radius, y - radius))
        
        # Title
        title_surface = font_menu_title.render("🏥 Sehat Jare", True, COLORS['accent'])
        title_rect = title_surface.get_rect(centerx=screen_w // 2, top=50)
        surface.blit(title_surface, title_rect)
        
        # Subtitle
        subtitle_surface = font_subtitle.render("Aplikasi Kesehatan - Kelompok 9", True, COLORS['text_secondary'])
        subtitle_rect = subtitle_surface.get_rect(centerx=screen_w // 2, top=title_rect.bottom + 10)
        surface.blit(subtitle_surface, subtitle_rect)
        
        # Menu label
        menu_label = font_label.render("PILIH MENU", True, COLORS['text_muted'])
        menu_rect = menu_label.get_rect(centerx=screen_w // 2, top=150)
        surface.blit(menu_label, menu_rect)
        
        # Reposition cards based on screen size
        card_width = 200
        card_height = 160
        gap = 20
        start_x = (screen_w - (card_width * 2 + gap)) // 2
        start_y = 200
        
        for i, card in enumerate(self.menu_cards):
            col = i % 2
            row = i // 2
            card.rect.x = start_x + col * (card_width + gap)
            card.rect.y = start_y + row * (card_height + gap)
            card.draw(surface)
        
        # Footer
        footer_surface = font_info.render("Press F11 for Fullscreen", True, COLORS['text_muted'])
        footer_rect = footer_surface.get_rect(centerx=screen_w // 2, bottom=screen_h - 20)
        surface.blit(footer_surface, footer_rect)

# ==================== BMI SCREEN ====================
class BMIScreen:
    def __init__(self):
        self.back_button = BackButton()
        self.menu_button = MenuButton(SCREEN_WIDTH)
        self.menu_button.add_menu_item("📊 Batch Calculator", "batch")
        self.menu_button.add_menu_item("💪 Hidup Sehat", "tracking")
        self.dropdown_gender = Dropdown(50, 175, 400, 50, "JENIS KELAMIN", ["Laki-laki", "Perempuan"])
        self.input_age = InputBox(50, 275, 400, 50, "USIA", "tahun", 'number')
        self.input_height = InputBox(50, 365, 400, 50, "TINGGI BADAN", "cm", 'number')
        self.input_weight = InputBox(50, 455, 400, 50, "BERAT BADAN", "kg", 'number')
        self.btn_calculate = Button(50, 530, 195, 50, "🔍 Hitung BMI", primary=True)
        self.btn_reset = Button(255, 530, 195, 50, "↺ Reset", primary=False)
        self.input_fields = [self.input_age, self.input_height, self.input_weight]
        self.scrollbar = Scrollbar(SCREEN_WIDTH - 12, 8, SCREEN_HEIGHT)
        self.result = None
        self.show_result = False
        
    def on_enter(self):
        self.scrollbar.scroll_offset = 0
        
    def handle_event(self, event, screen_w):
        back = self.back_button.handle_event(event)
        if back:
            return back
        
        # Handle menu button
        menu_action = self.menu_button.handle_event(event, screen_w)
        if menu_action:
            return menu_action
            
        self.scrollbar.handle_event(event)
        self.dropdown_gender.handle_event(event)
        
        for i, field in enumerate(self.input_fields):
            result_action = field.handle_event(event)
            if result_action == 'next':
                if i < len(self.input_fields) - 1:
                    self.input_fields[i + 1].active = True
                    self.input_fields[i + 1].color = COLORS['accent']
                    field.active = False
                    field.color = COLORS['border']
        
        if self.btn_calculate.handle_event(event):
            self.calculate()
            
        if self.btn_reset.handle_event(event):
            self.reset()
            
        return None
    
    def calculate(self):
        gender = self.dropdown_gender.selected
        age = self.input_age.get_value()
        height = self.input_height.get_value()
        weight = self.input_weight.get_value()
        
        if not gender or age < 2 or age > 120 or height < 50 or height > 250 or weight < 10 or weight > 500:
            return
            
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        category = get_bmi_category(bmi)
        ideal_weight = calculate_ideal_weight(height, gender)
        normal_range = calculate_normal_range(height)
        
        self.result = {
            'bmi': bmi,
            'category': category,
            'ideal_weight': ideal_weight,
            'diff': weight - ideal_weight,
            'range': normal_range
        }
        self.show_result = True
    
    def reset(self):
        self.dropdown_gender.clear()
        for field in self.input_fields:
            field.clear()
        self.result = None
        self.show_result = False
        self.scrollbar.scroll_offset = 0
    
    def update(self):
        for field in self.input_fields:
            field.update()
        
        # Calculate content height based on layout
        # Side-by-side layout means height is max of input or result card, not sum
        if self.show_result:
            total_content_height = 620  # Same height for both cards
        else:
            total_content_height = 620  # Base height for input card only
        self.scrollbar.update_content_height(total_content_height)
    
    def draw(self, surface, screen_w, screen_h):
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
            pygame.draw.circle(s, (*COLORS['accent'], 8), (radius, radius), radius)
            surface.blit(s, (x - radius, y - radius + scroll_offset))
        
        # Menu button (no back button for main screen)
        self.menu_button.draw(surface)
        
        # Header
        content_y = scroll_offset
        title_surface = font_title.render("⚖️ Kalkulator BMI", True, COLORS['accent'])
        title_rect = title_surface.get_rect(centerx=screen_w // 2, top=70 + content_y)
        surface.blit(title_surface, title_rect)
        
        subtitle_surface = font_subtitle.render("Hitung Berat Badan Ideal & Status Kesehatan", True, COLORS['text_secondary'])
        subtitle_rect = subtitle_surface.get_rect(centerx=screen_w // 2, top=title_rect.bottom + 10)
        surface.blit(subtitle_surface, subtitle_rect)
        
        # Side-by-side layout
        # Input card on LEFT, Result card on RIGHT
        card_width = 420
        gap = 20
        total_width = card_width * 2 + gap if self.show_result else card_width
        start_x = (screen_w - total_width) // 2
        card_top = subtitle_rect.bottom + 20 + content_y
        
        # LEFT CARD - Input Form
        input_card_x = start_x
        card_rect = pygame.Rect(input_card_x, card_top, card_width, 450)
        pygame.draw.rect(surface, COLORS['bg_card'], card_rect, border_radius=24)
        pygame.draw.rect(surface, COLORS['border'], card_rect, 1, border_radius=24)
        
        # Update element positions - relative to input card
        element_x = input_card_x + 20
        element_start_y = card_top + 50
        element_width = card_width - 40
        
        self.dropdown_gender.rect.x = element_x
        self.dropdown_gender.rect.y = element_start_y
        self.dropdown_gender.rect.width = element_width
        
        self.input_age.rect.x = element_x
        self.input_age.rect.y = element_start_y + 90
        self.input_age.rect.width = element_width
        
        self.input_height.rect.x = element_x
        self.input_height.rect.y = element_start_y + 175
        self.input_height.rect.width = element_width
        
        self.input_weight.rect.x = element_x
        self.input_weight.rect.y = element_start_y + 260
        self.input_weight.rect.width = element_width
        
        self.btn_calculate.rect.x = element_x
        self.btn_calculate.rect.y = element_start_y + 340
        self.btn_calculate.rect.width = 185
        
        self.btn_reset.rect.x = element_x + 195
        self.btn_reset.rect.y = element_start_y + 340
        self.btn_reset.rect.width = 185
        
        # Draw input elements
        self.dropdown_gender.draw(surface)
        if not self.dropdown_gender.expanded:
            for field in self.input_fields:
                field.draw(surface)
            self.btn_calculate.draw(surface)
            self.btn_reset.draw(surface)
        
        # RIGHT CARD - Result (side by side)
        if self.show_result and self.result:
            result_x = input_card_x + card_width + gap
            draw_result_card(surface, result_x, card_top, card_width, self.result)
        
        # Footer
        footer_text = "Scroll: Mouse Wheel | F11: Fullscreen"
        footer_surface = font_info.render(footer_text, True, COLORS['text_muted'])
        footer_y = max(screen_h - 25, card_rect.bottom + 30)
        footer_rect = footer_surface.get_rect(centerx=screen_w // 2, top=footer_y)
        surface.blit(footer_surface, footer_rect)
        
        # Scrollbar
        self.scrollbar.draw(surface)

# ==================== BATCH CALCULATOR SCREEN ====================
class BatchScreen:
    def __init__(self):
        self.back_button = BackButton()
        self.menu_button = MenuButton(SCREEN_WIDTH)
        self.menu_button.add_menu_item("⚖️ BMI Calculator", "bmi")
        self.menu_button.add_menu_item("💪 Hidup Sehat", "tracking")
        self.btn_import = Button(50, 150, 180, 45, "📁 Import File", primary=True)
        self.btn_export = Button(250, 150, 180, 45, "💾 Export Hasil", primary=False)
        self.btn_clear = Button(50, 210, 180, 45, "🗑️ Hapus Data", primary=False)
        self.btn_sample = Button(250, 210, 180, 45, "📝 Contoh File", primary=False)
        
        # Sorting toggle button and panel
        self.btn_toggle_sort = Button(50, 270, 380, 40, "🔄 Urutkan Data", primary=False)
        self.sorting_expanded = False
        
        # Sorting buttons (hidden by default)
        self.btn_sort_name_asc = Button(50, 320, 85, 35, "📝 A→Z", primary=False)
        self.btn_sort_name_desc = Button(145, 320, 85, 35, "📝 Z→A", primary=False)
        self.btn_sort_bmi_ideal = Button(240, 320, 95, 35, "💚 Ideal", primary=False)
        self.btn_sort_bmi_worst = Button(345, 320, 95, 35, "💔 Worst", primary=False)
        self.btn_sort_age_asc = Button(50, 365, 85, 35, "👶 Muda", primary=False)
        self.btn_sort_age_desc = Button(145, 365, 85, 35, "👴 Tua", primary=False)
        
        self.scrollbar = Scrollbar(SCREEN_WIDTH - 12, 8, SCREEN_HEIGHT)
        self.data = []  # List of dicts with person data
        self.results = []  # List of calculated results
        self.sort_mode = None  # Current sorting mode
        self.message = ""
        self.message_color = COLORS['text_secondary']
        self.message_timer = 0
        
    def on_enter(self):
        self.scrollbar.scroll_offset = 0
        
    def show_message(self, msg, color=None):
        self.message = msg
        self.message_color = color if color else COLORS['text_secondary']
        self.message_timer = 180  # 3 seconds at 60fps
        
    def import_file(self):
        """Import data from CSV or TXT file"""
        try:
            filepath = filedialog.askopenfilename(
                title="Pilih File Data",
                filetypes=[
                    ("CSV files", "*.csv"),
                    ("Text files", "*.txt"),
                    ("All files", "*.*")
                ]
            )
            
            # Refresh pygame events after dialog - safely process stale events
            # Use get() instead of clear() to preserve quit/window events
            for _ in range(3):
                pygame.event.get()  # Process and discard stale events
                pygame.event.pump()  # Update event queue
            
            if not filepath:
                return
                
            self.data = []
            self.results = []
            
            with open(filepath, 'r', encoding='utf-8') as f:
                # Try to detect delimiter
                first_line = f.readline()
                f.seek(0)
                
                if ';' in first_line:
                    delimiter = ';'
                elif '\t' in first_line:
                    delimiter = '\t'
                else:
                    delimiter = ','
                
                reader = csv.DictReader(f, delimiter=delimiter)
                
                for row in reader:
                    # Normalize column names (lowercase, strip)
                    normalized = {k.lower().strip(): v.strip() for k, v in row.items()}
                    
                    # Try to extract required fields
                    person = {}
                    
                    # Name
                    for key in ['nama', 'name', 'n']:
                        if key in normalized:
                            person['nama'] = normalized[key]
                            break
                    if 'nama' not in person:
                        person['nama'] = f"Person {len(self.data) + 1}"
                    
                    # Gender
                    for key in ['kelamin', 'gender', 'jenis kelamin', 'jk', 'sex']:
                        if key in normalized:
                            val = normalized[key].lower()
                            if val in ['l', 'laki', 'laki-laki', 'm', 'male', 'pria']:
                                person['kelamin'] = 'Laki-laki'
                            elif val in ['p', 'perempuan', 'f', 'female', 'wanita']:
                                person['kelamin'] = 'Perempuan'
                            break
                    if 'kelamin' not in person:
                        person['kelamin'] = 'Laki-laki'
                    
                    # Age
                    for key in ['usia', 'age', 'umur']:
                        if key in normalized:
                            try:
                                person['usia'] = int(float(normalized[key]))
                            except:
                                person['usia'] = 25
                            break
                    if 'usia' not in person:
                        person['usia'] = 25
                    
                    # Height
                    for key in ['tinggi', 'height', 'tinggi badan', 'tb']:
                        if key in normalized:
                            try:
                                person['tinggi'] = float(normalized[key].replace(',', '.'))
                            except:
                                continue
                            break
                    
                    # Weight
                    for key in ['berat', 'weight', 'berat badan', 'bb']:
                        if key in normalized:
                            try:
                                person['berat'] = float(normalized[key].replace(',', '.'))
                            except:
                                continue
                            break
                    
                    # Only add if we have height and weight
                    if 'tinggi' in person and 'berat' in person:
                        self.data.append(person)
            
            # Calculate BMI for all
            self.calculate_all()
            
            self.show_message(f"✅ Berhasil import {len(self.data)} data!", COLORS['success'])
            
        except Exception as e:
            self.show_message(f"❌ Error: {str(e)}", COLORS['danger'])
    
    def calculate_all(self):
        """Calculate BMI for all imported data"""
        self.results = []
        
        for person in self.data:
            height_m = person['tinggi'] / 100
            bmi = person['berat'] / (height_m ** 2)
            category = get_bmi_category(bmi)
            ideal_weight = calculate_ideal_weight(person['tinggi'], person['kelamin'])
            
            self.results.append({
                'nama': person['nama'],
                'kelamin': person['kelamin'],
                'usia': person['usia'],
                'tinggi': person['tinggi'],
                'berat': person['berat'],
                'bmi': bmi,
                'status': category['status'],
                'color': category['color'],
                'ideal': ideal_weight,
                'diff': person['berat'] - ideal_weight,
                'rekomendasi': category['recommendation']
            })
        
        # Apply sorting if mode is set
        if self.sort_mode:
            self.sort_results()
    
    def sort_results(self):
        """Sort results based on current sort_mode"""
        if not self.results:
            return
        
        if self.sort_mode == 'nama_asc':
            self.results.sort(key=lambda x: x['nama'].lower())
        elif self.sort_mode == 'nama_desc':
            self.results.sort(key=lambda x: x['nama'].lower(), reverse=True)
        elif self.sort_mode == 'bmi_ideal':
            # Priority: Normal (best) -> Overweight -> Obesitas -> Kurus (worst)
            priority = {'Normal': 0, 'Overweight': 1, 'Obesitas': 2, 'Kurus': 3}
            self.results.sort(key=lambda x: priority.get(x['status'], 999))
        elif self.sort_mode == 'bmi_worst':
            # Reverse: Kurus -> Obesitas -> Overweight -> Normal
            priority = {'Normal': 0, 'Overweight': 1, 'Obesitas': 2, 'Kurus': 3}
            self.results.sort(key=lambda x: priority.get(x['status'], 999), reverse=True)
        elif self.sort_mode == 'usia_asc':
            self.results.sort(key=lambda x: x['usia'])
        elif self.sort_mode == 'usia_desc':
            self.results.sort(key=lambda x: x['usia'], reverse=True)
    
    def export_results(self):
        """Export results to CSV file"""
        if not self.results:
            self.show_message("⚠️ Tidak ada data untuk di-export!", COLORS['warning'])
            return
            
        try:
            # Default filename with timestamp
            default_name = f"hasil_bmi_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            filepath = filedialog.asksaveasfilename(
                title="Simpan Hasil",
                defaultextension=".csv",
                initialfile=default_name,
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            # Refresh pygame events after dialog - safely process stale events
            # Use get() instead of clear() to preserve quit/window events
            for _ in range(3):
                pygame.event.get()  # Process and discard stale events
                pygame.event.pump()  # Update event queue
            
            if not filepath:
                return
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Header
                writer.writerow([
                    'Nama', 'Kelamin', 'Usia', 'Tinggi (cm)', 'Berat (kg)',
                    'BMI', 'Status', 'Berat Ideal (kg)', 'Selisih (kg)', 'Rekomendasi'
                ])
                
                # Data
                for r in self.results:
                    writer.writerow([
                        r['nama'], r['kelamin'], r['usia'], r['tinggi'], r['berat'],
                        f"{r['bmi']:.1f}", r['status'], f"{r['ideal']:.1f}",
                        f"{r['diff']:+.1f}", r['rekomendasi']
                    ])
            
            self.show_message(f"✅ Data tersimpan di: {os.path.basename(filepath)}", COLORS['success'])
            
        except Exception as e:
            self.show_message(f"❌ Error: {str(e)}", COLORS['danger'])
    
    def create_sample_file(self):
        """Create a sample CSV file for user reference"""
        try:
            filepath = filedialog.asksaveasfilename(
                title="Simpan Contoh File",
                defaultextension=".csv",
                initialfile="contoh_data_bmi.csv",
                filetypes=[("CSV files", "*.csv")]
            )
            
            # Refresh pygame events after dialog - safely process stale events
            # Use get() instead of clear() to preserve quit/window events
            for _ in range(3):
                pygame.event.get()  # Process and discard stale events
                pygame.event.pump()  # Update event queue
            
            if not filepath:
                return
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Nama', 'Kelamin', 'Usia', 'Tinggi', 'Berat'])
                writer.writerow(['Budi Santoso', 'L', 25, 170, 65])
                writer.writerow(['Siti Aminah', 'P', 30, 160, 55])
                writer.writerow(['Ahmad Reza', 'L', 22, 175, 80])
                writer.writerow(['Dewi Lestari', 'P', 28, 165, 58])
                writer.writerow(['Joko Widodo', 'L', 35, 168, 72])
            
            self.show_message(f"✅ Contoh file tersimpan!", COLORS['success'])
            
        except Exception as e:
            self.show_message(f"❌ Error: {str(e)}", COLORS['danger'])
    
    def clear_data(self):
        """Clear all imported data"""
        self.data = []
        self.results = []
        self.scrollbar.scroll_offset = 0
        self.show_message("🗑️ Data dihapus", COLORS['text_secondary'])
    
    def handle_event(self, event, screen_w):
        back = self.back_button.handle_event(event)
        if back:
            return back
        
        # Handle menu button
        menu_action = self.menu_button.handle_event(event, screen_w)
        if menu_action:
            return menu_action
        
        self.scrollbar.handle_event(event)
        
        if self.btn_import.handle_event(event):
            self.import_file()
        if self.btn_export.handle_event(event):
            self.export_results()
        if self.btn_clear.handle_event(event):
            self.clear_data()
        if self.btn_sample.handle_event(event):
            self.create_sample_file()
        
        # Handle sorting toggle button
        if self.btn_toggle_sort.handle_event(event):
            self.sorting_expanded = not self.sorting_expanded
        
        # Handle sorting buttons (only if panel is expanded)
        if self.sorting_expanded:
            if self.btn_sort_name_asc.handle_event(event):
                self.sort_mode = 'nama_asc'
                self.sort_results()
                self.show_message("📝 Diurutkan: Nama A→Z", COLORS['accent'])
            if self.btn_sort_name_desc.handle_event(event):
                self.sort_mode = 'nama_desc'
                self.sort_results()
                self.show_message("📝 Diurutkan: Nama Z→A", COLORS['accent'])
            if self.btn_sort_bmi_ideal.handle_event(event):
                self.sort_mode = 'bmi_ideal'
                self.sort_results()
                self.show_message("💚 Diurutkan: Ideal → Worst", COLORS['success'])
            if self.btn_sort_bmi_worst.handle_event(event):
                self.sort_mode = 'bmi_worst'
                self.sort_results()
                self.show_message("💔 Diurutkan: Worst → Ideal", COLORS['danger'])
            if self.btn_sort_age_asc.handle_event(event):
                self.sort_mode = 'usia_asc'
                self.sort_results()
                self.show_message("👶 Diurutkan: Muda → Tua", COLORS['accent'])
            if self.btn_sort_age_desc.handle_event(event):
                self.sort_mode = 'usia_desc'
                self.sort_results()
                self.show_message("👴 Diurutkan: Tua → Muda", COLORS['accent'])
            
        return None
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer == 0:
                self.message = ""
        
        # Update content height based on results (increased for sorting buttons)
        sorting_height = 105 if self.sorting_expanded else 50
        total_height = 350 + sorting_height + len(self.results) * 80
        self.scrollbar.update_content_height(total_height)
    
    def draw(self, surface, screen_w, screen_h):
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
            pygame.draw.circle(s, (*COLORS['purple'], 8), (radius, radius), radius)
            surface.blit(s, (x - radius, y - radius + scroll_offset))
        
        # Menu button (no back button for main screen)
        self.menu_button.draw(surface)
        
        # Header
        content_y = scroll_offset
        title_surface = font_title.render("📊 Batch Calculator", True, COLORS['purple'])
        title_rect = title_surface.get_rect(centerx=screen_w // 2, top=70 + content_y)
        surface.blit(title_surface, title_rect)
        
        subtitle_surface = font_subtitle.render("Import data dari file CSV/TXT, Export hasil ke CSV", True, COLORS['text_secondary'])
        subtitle_rect = subtitle_surface.get_rect(centerx=screen_w // 2, top=title_rect.bottom + 10)
        surface.blit(subtitle_surface, subtitle_rect)
        
        # Buttons - centered
        btn_area_x = (screen_w - 380) // 2
        self.btn_import.rect.x = btn_area_x
        self.btn_import.rect.y = 150 + content_y
        self.btn_export.rect.x = btn_area_x + 200
        self.btn_export.rect.y = 150 + content_y
        self.btn_clear.rect.x = btn_area_x
        self.btn_clear.rect.y = 205 + content_y
        self.btn_sample.rect.x = btn_area_x + 200
        self.btn_sample.rect.y = 205 + content_y
        
        self.btn_import.draw(surface)
        self.btn_export.draw(surface)
        self.btn_clear.draw(surface)
        self.btn_sample.draw(surface)
        
        # Show sorting toggle button only when there's data
        if self.results:
            # Toggle sort button
            self.btn_toggle_sort.rect.x = btn_area_x
            self.btn_toggle_sort.rect.y = 265 + content_y
            self.btn_toggle_sort.draw(surface)
            
            # Expand/collapse indicator
            indicator = "▲" if self.sorting_expanded else "▼"
            ind_surface = font_label.render(indicator, True, COLORS['text_secondary'])
            ind_rect = ind_surface.get_rect(right=btn_area_x + 370, centery=self.btn_toggle_sort.rect.centery)
            surface.blit(ind_surface, ind_rect)
            
            # Show sorting options only when expanded
            if self.sorting_expanded:
                # Sorting buttons - positioned below toggle button
                sort_btn_x = btn_area_x + 10
                self.btn_sort_name_asc.rect.x = sort_btn_x
                self.btn_sort_name_asc.rect.y = 315 + content_y
                self.btn_sort_name_desc.rect.x = sort_btn_x + 95
                self.btn_sort_name_desc.rect.y = 315 + content_y
                self.btn_sort_bmi_ideal.rect.x = sort_btn_x + 190
                self.btn_sort_bmi_ideal.rect.y = 315 + content_y
                self.btn_sort_bmi_worst.rect.x = sort_btn_x + 295
                self.btn_sort_bmi_worst.rect.y = 315 + content_y
                
                self.btn_sort_age_asc.rect.x = sort_btn_x
                self.btn_sort_age_asc.rect.y = 360 + content_y
                self.btn_sort_age_desc.rect.x = sort_btn_x + 95
                self.btn_sort_age_desc.rect.y = 360 + content_y
                
                self.btn_sort_name_asc.draw(surface)
                self.btn_sort_name_desc.draw(surface)
                self.btn_sort_bmi_ideal.draw(surface)
                self.btn_sort_bmi_worst.draw(surface)
                self.btn_sort_age_asc.draw(surface)
                self.btn_sort_age_desc.draw(surface)
        
        # Message
        if self.message:
            sorting_offset = 105 if self.sorting_expanded else 50
            msg_y = (315 + sorting_offset + content_y) if self.results else 260 + content_y
            msg_surface = font_info.render(self.message, True, self.message_color)
            msg_rect = msg_surface.get_rect(centerx=screen_w // 2, top=msg_y)
            surface.blit(msg_surface, msg_rect)
        
        # Results table
        if self.results:
            sorting_offset = 105 if self.sorting_expanded else 50
            table_y = 320 + sorting_offset + content_y
            table_x = (screen_w - 460) // 2
            
            # Table header
            header_rect = pygame.Rect(table_x, table_y, 460, 35)
            pygame.draw.rect(surface, COLORS['bg_secondary'], header_rect, border_radius=8)
            
            headers = ["Nama", "BMI", "Status", "Selisih"]
            col_widths = [160, 80, 120, 100]
            col_x = table_x + 10
            
            for i, (header, width) in enumerate(zip(headers, col_widths)):
                header_text = font_label.render(header, True, COLORS['text_secondary'])
                surface.blit(header_text, (col_x, table_y + 10))
                col_x += width
            
            # Table rows
            for idx, result in enumerate(self.results):
                row_y = table_y + 45 + idx * 75
                
                # Row background
                row_rect = pygame.Rect(table_x, row_y, 460, 70)
                bg_color = COLORS['bg_card'] if idx % 2 == 0 else COLORS['bg_secondary']
                pygame.draw.rect(surface, bg_color, row_rect, border_radius=8)
                pygame.draw.rect(surface, COLORS['border'], row_rect, 1, border_radius=8)
                
                # Status indicator line
                pygame.draw.rect(surface, result['color'], (table_x, row_y, 4, 70), 
                               border_radius=2)
                
                col_x = table_x + 15
                
                # Name
                name_text = result['nama'][:18] + "..." if len(result['nama']) > 18 else result['nama']
                name_surface = font_input.render(name_text, True, COLORS['text_primary'])
                surface.blit(name_surface, (col_x, row_y + 10))
                
                # Details below name
                detail_text = f"{result['kelamin'][:1]} | {result['usia']}th | {result['tinggi']:.0f}cm | {result['berat']:.0f}kg"
                detail_surface = font_info.render(detail_text, True, COLORS['text_muted'])
                surface.blit(detail_surface, (col_x, row_y + 35))
                
                col_x += 160
                
                # BMI
                bmi_surface = font_status.render(f"{result['bmi']:.1f}", True, result['color'])
                surface.blit(bmi_surface, (col_x, row_y + 20))
                col_x += 80
                
                # Status
                status_surface = font_info.render(result['status'], True, result['color'])
                surface.blit(status_surface, (col_x, row_y + 10))
                
                ideal_text = f"Ideal: {result['ideal']:.1f}kg"
                ideal_surface = font_info.render(ideal_text, True, COLORS['text_muted'])
                surface.blit(ideal_surface, (col_x, row_y + 30))
                
                col_x += 120
                
                # Difference
                diff_color = COLORS['danger'] if result['diff'] > 0 else COLORS['success'] if result['diff'] < 0 else COLORS['text_primary']
                diff_surface = font_input.render(f"{result['diff']:+.1f}kg", True, diff_color)
                surface.blit(diff_surface, (col_x, row_y + 20))
        
        else:
            # Empty state
            empty_y = 320 + content_y
            empty_icon = font_menu_title.render("📂", True, COLORS['text_muted'])
            empty_rect = empty_icon.get_rect(centerx=screen_w // 2, top=empty_y)
            surface.blit(empty_icon, empty_rect)
            
            empty_text = font_subtitle.render("Belum ada data. Klik 'Import File' untuk memulai.", True, COLORS['text_muted'])
            empty_text_rect = empty_text.get_rect(centerx=screen_w // 2, top=empty_rect.bottom + 15)
            surface.blit(empty_text, empty_text_rect)
            
            help_text = font_info.render("Format: CSV dengan kolom Nama, Kelamin, Usia, Tinggi, Berat", True, COLORS['text_muted'])
            help_rect = help_text.get_rect(centerx=screen_w // 2, top=empty_text_rect.bottom + 10)
            surface.blit(help_text, help_rect)
        
        # Footer
        footer_text = f"Total: {len(self.results)} data | Scroll: Mouse Wheel"
        footer_surface = font_info.render(footer_text, True, COLORS['text_muted'])
        footer_rect = footer_surface.get_rect(centerx=screen_w // 2, bottom=screen_h - 15)
        surface.blit(footer_surface, footer_rect)
        
        # Scrollbar
        self.scrollbar.draw(surface)

# ==================== MAIN APPLICATION ====================
async def main():
    global screen
    
    # Create screens
    home_screen = HomeScreen()
    bmi_screen = BMIScreen()
    batch_screen = BatchScreen()
    
    # Create tracking screen with dependencies
    fonts_dict = {
        'title': font_title,
        'subtitle': font_subtitle,
        'label': font_label,
        'input': font_input,
        'info': font_info
    }
    tracking_screen = WeeklyTrackingScreen(
        COLORS, fonts_dict, MenuButton, InputBox, Button, Scrollbar,
        SCREEN_WIDTH, SCREEN_HEIGHT
    )
    
    # Set BMI as startup screen
    screen_manager.add_screen("home", home_screen)
    screen_manager.add_screen("bmi", bmi_screen)
    screen_manager.add_screen("batch", batch_screen)
    screen_manager.add_screen("tracking", tracking_screen)
    
    running = True
    while running:
        current_screen = pygame.display.get_surface()
        screen_w, screen_h = current_screen.get_size()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                if event.key == pygame.K_ESCAPE:
                    if screen_manager.current_screen != "home":
                        screen_manager.switch_to("home")
                    else:
                        screen_info = pygame.display.Info()
                        if screen_info.current_w > SCREEN_WIDTH:
                            pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
            
            # Handle current screen events
            current = screen_manager.get_current()
            if current:
                # Pass screen width to handle_event for responsive menu
                action = current.handle_event(event, screen_w)
                if action:
                    screen_manager.switch_to(action)
        
        # Update current screen
        current = screen_manager.get_current()
        if current:
            current.update()
        
        # Draw
        screen.fill(COLORS['bg_primary'])
        
        if current:
            current.draw(screen, screen_w, screen_h)
        
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    asyncio.run(main())