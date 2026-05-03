import pygame
import os
import sys


class FontManager:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if FontManager._initialized:
            return
            
        self.fonts = {}
        self.default_font_name = None
        
        chinese_fonts = [
            "simhei",
            "msyh",
            "simsun",
            "simkai",
            "simfang",
            "STSong",
            "PingFang SC",
            "Hiragino Sans GB",
            "Microsoft YaHei",
            "微软雅黑",
            "黑体",
            "宋体",
        ]
        
        if sys.platform == "win32":
            font_dir = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
            for font_name in chinese_fonts:
                font_files = [
                    f"{font_name}.ttf",
                    f"{font_name}.ttc",
                    f"{font_name}.otf",
                ]
                for font_file in font_files:
                    font_path = os.path.join(font_dir, font_file)
                    if os.path.exists(font_path):
                        self.default_font_name = font_path
                        break
                if self.default_font_name:
                    break
                        
        FontManager._initialized = True
        
    def get_font(self, size):
        if size in self.fonts:
            return self.fonts[size]
            
        try:
            if self.default_font_name and os.path.exists(self.default_font_name):
                font = pygame.font.Font(self.default_font_name, size)
            else:
                font = pygame.font.Font(None, size)
        except Exception:
            font = pygame.font.Font(None, size)
            
        self.fonts[size] = font
        return font
        
    def render(self, text, size, color, antialias=True):
        font = self.get_font(size)
        try:
            return font.render(text, antialias, color)
        except Exception:
            try:
                safe_text = text.encode('ascii', 'ignore').decode('ascii')
                return font.render(safe_text, antialias, color)
            except Exception:
                return font.render("", antialias, color)


font_manager = FontManager()
