#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import ssl
import paho.mqtt.client as mqtt
import os
import datetime
import time
import sys

# 親ディレクトリをインポートパスに追加
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from utils.log_utils import LogUtils
from utils.commonUtils import Config

# --- グローバル変数 ---
log = None

# --- クラス定義 ---
class GpsMsg:
  def __init__(self):
    self.imei = ''
    self.topic = ''
    self.err = False

  def parsePayload(self, topic, payload):
    topic_ary = topic.split('/')
    if len(topic_ary) == 4 and len(str(topic_ary[3]).strip(' ')) != 0:
      self.imei = str(topic_ary[3])
    else:
      self.err = True
      return

    if topic_ary[2] == 'set':
      self.topic = 'set'
    else:
      self.err = True

# --- コールバック関数 ---

def on_connect(client: mqtt.Client, userdata, flag, rc):
    if rc == 0:
        log.debug("MQTTブローカーに接続しました。")
        print("MQTTブローカーに接続しました。")
        # config.iniから購読トピックを読み込んでsubscribe
        try:
            mqtt_config = userdata['cfg'].getConfig('mqtt')
            topic_to_subscribe = mqtt_config.get('subscribe_topic', fallback=None)
            log.debug(f"トピックを購読します: {topic_to_subscribe}")
            client.subscribe(topic_to_subscribe, qos=1)
        except Exception as e:
            log.error(f"トピックの購読中にエラーが発生しました: {e}")
            print(f"トピックの購読中にエラーが発生しました: {e}")
    else:
        log.error(f"MQTTブローカーへの接続に失敗しました。リターンコード: {rc}")
        print(f"MQTTブローカーへの接続に失敗しました。リターンコード: {rc}")

def on_disconnect(client, userdata, rc):
    log.info("MQTTブローカーから切断されました。")
    print("MQTTブローカーから切断されました。")

def on_message(client, userdata, msg):
    log.debug(f"メッセージ受信: {msg.topic}")
    gpsMsg = GpsMsg()
    gpsMsg.parsePayload(msg.topic, msg.payload.decode('UTF-8'))
    
    if gpsMsg.err:
        log.warning(f"不正なメッセージ形式です: {msg.topic}")
        return

    if gpsMsg.topic == 'set':
        try:
            # Retainを削除するために、同じトピックに空メッセージをRetain=Trueで発行
            log.info(f"トピックのRetainメッセージを削除します: {msg.topic}")
            client.publish(msg.topic, payload=None, qos=1, retain=True)
        except Exception as e:
            log.exception(f"Publish中に例外が発生しました: {e}")

# --- メイン処理 ---

def main():
    global log
    
    # 設定の読み込み
    # このスクリプトの場所に基づいてconfig.iniを探す
    cfg = Config(os.path.dirname(os.path.abspath(__file__)) + '/config.ini')

    # ログの設定
    file_path = os.path.abspath(__file__)
    base_name = os.path.basename(file_path)
    log = LogUtils(cfg, file_path, base_name)

    # MQTT設定の読み込み
    try:
        mqtt_config = cfg.getConfig('mqtt')
        mqtt_host = mqtt_config.get('host')
        mqtt_port = int(mqtt_config.get('port'))
        mqtt_user = mqtt_config.get('user')
        mqtt_password = mqtt_config.get('password')
        mqtt_ca_certs = mqtt_config.get('ca_certs', fallback=None)
        client_id = mqtt_config.get('client_id', fallback='retain_deleter')
    except Exception as e:
        print(f"config.iniからの設定読み込みに失敗しました: {e}")
        log.error(f"config.iniからの設定読み込みに失敗しました: {e}")
        return

    log.debug(f"PID: [{os.getpid()}]")

    # ユーザーデータとしてcfgを渡す
    user_data = {'cfg': cfg}
    client = mqtt.Client(client_id=client_id, clean_session=True, userdata=user_data)

    # TLS設定
    if mqtt_ca_certs:
        client.tls_set(ca_certs=mqtt_ca_certs, tls_version=ssl.PROTOCOL_TLS)
    else:
        client.tls_set(tls_version=ssl.PROTOCOL_TLS)
        
    client.username_pw_set(mqtt_user, mqtt_password)
    
    # コールバック関数の設定
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    # ブローカーへの接続
    try:
        client.connect(mqtt_host, mqtt_port, 60)
    except Exception as e:
        log.error(f"MQTTブローカーへの接続中にエラーが発生しました: {e}")
        print(f"MQTTブローカーへの接続中にエラーが発生しました: {e}")
        return

    # 永久ループで待機
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        log.info("プログラムが手動で停止されました。")
    finally:
        client.disconnect()

if __name__ == "__main__":
    main()