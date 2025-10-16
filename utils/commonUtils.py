#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import configparser
from datetime import datetime
import os

def getNow():
  return datetime.now()

class Config:
  def __init__(self, config_path=None):
    # iniファイルの読込
    self.config_ini = configparser.ConfigParser()
    if config_path is None:
        # デフォルトのconfig.iniのパスをプロジェクトルートに設定
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config.ini')
    self.config_ini.read(config_path, encoding='utf-8')

  def getConfig(self, section):
    return self.config_ini[section]


