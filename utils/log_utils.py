#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
from logging import basicConfig, getLogger, handlers, CRITICAL, ERROR, WARNING, INFO, DEBUG

class LogUtils:
  def __init__(self, cfg, filename, basename):

    config = cfg.getConfig('LOG')
    config_file = config.get('file')
    config_level = config.get('level')

    fmt = "%(asctime)s[%(levelname)s][%(name)s]:%(message)s"

    isFile = (config_file == 'on')

    if config_level == 'CRITICAL':
      level = CRITICAL
    elif config_level == 'ERROR':
      level = ERROR
    elif config_level == 'WARNING':
      level = WARNING
    elif config_level == 'INFO':
      level = INFO
    else:
      level = DEBUG

    self.logger = logging.getLogger(filename)
    self.logger.setLevel(level)
    if isFile:
      # プロジェクトルートを基準にlogディレクトリのパスを生成
      project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
      log_path = os.path.join(project_root, 'log', f"{basename}.log")
      os.makedirs(os.path.dirname(log_path), exist_ok=True) # ディレクトリがなければ作成
      fileHandler = handlers.RotatingFileHandler(log_path, maxBytes=10000000, backupCount=50, encoding='utf-8')
      fh_formatter = logging.Formatter(fmt)
      fileHandler.setFormatter(fh_formatter)
      self.logger.addHandler(fileHandler)
    else:
      basicConfig(level=level, format=fmt)
      

  def critical(self, msg):
    self.logger.critical(msg)

  def error(self, msg):
    self.logger.error(msg)

  def warning(self, msg):
    self.logger.warning(msg)

  def info(self, msg):
    self.logger.info(msg)

  def debug(self, msg):
    self.logger.debug(msg)

  def exception(self, msg, ex):
    self.logger.exception(msg, ex)
