"""
配置管理模块
"""

import configparser
import os
from typing import Dict, Any


class Config:
    """配置管理类"""
    
    def __init__(self, config_file: str = None):
        self.config = configparser.ConfigParser()
        
        if config_file is None:
            # 默认配置文件路径
            config_file = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.ini')
        
        if os.path.exists(config_file):
            self.config.read(config_file, encoding='utf-8')
        else:
            # 如果配置文件不存在，使用默认配置
            self._set_default_config()
    
    def _set_default_config(self):
        """设置默认配置"""
        self.config['neo4j'] = {
            'uri': 'bolt://localhost:7687',
            'user': 'neo4j',
            'password': 'password'
        }
        
        self.config['ollama'] = {
            'base_url': 'http://localhost:11434',
            'model_name': 'llama2'
        }
        
        self.config['langextract'] = {
            'max_workers': '4',
            'extraction_passes': '2'
        }
        
        self.config['similarity'] = {
            'threshold': '80',
            'algorithm': 'fuzz_ratio'
        }
        
        self.config['visualization'] = {
            'width': '100%',
            'height': '750px',
            'directed': 'true'
        }
    
    def get(self, section: str, key: str, fallback=None) -> str:
        """获取配置值"""
        return self.config.get(section, key, fallback=fallback)
    
    def get_int(self, section: str, key: str, fallback=0) -> int:
        """获取整型配置值"""
        return self.config.getint(section, key, fallback=fallback)
    
    def get_bool(self, section: str, key: str, fallback=False) -> bool:
        """获取布尔型配置值"""
        return self.config.getboolean(section, key, fallback=fallback)
    
    def get_dict(self, section: str) -> Dict[str, str]:
        """获取整个section的配置"""
        if self.config.has_section(section):
            return dict(self.config[section])
        return {}
    
    def save_config(self, config_file: str):
        """保存配置到文件"""
        with open(config_file, 'w', encoding='utf-8') as f:
            self.config.write(f)


# 全局配置实例
config = Config()