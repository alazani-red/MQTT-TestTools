#!usr/bin/env python3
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

# --- コールバック関数 ---

def on_connect(client: mqtt.Client, userdata, flag, rc):
    """ブローカーに接続できたときの処理"""
    if rc == 0:
        log.debug("MQTTブローカーに接続しました。")
        print("MQTTブローカーに接続しました。")
    else:
        log.error(f"MQTTブローカーへの接続に失敗しました。リターンコード: {rc}")
        print(f"MQTTブローカーへの接続に失敗しました。リターンコード: {rc}")

def on_disconnect(client, userdata, rc):
    """ブローカーが切断したときの処理"""
    log.info("MQTTブローカーから切断されました。")
    print("MQTTブローカーから切断されました。")

def on_message(client, userdata, msg):
    """メッセージが届いたときの処理"""
    log.debug(
        f"[{datetime.datetime.now()}] "
        f"[Received message: '{msg.payload}'] "
        f"[topic: {msg.topic}, QoS: {msg.qos}, retain: {msg.retain}]"
    )

# --- メイン処理 ---

def main():
    """メイン処理"""
    global log
    
    # 設定の読み込み
    cfg = Config()
    
    # ログの設定
    file_path = __file__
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
        sub_client_id = mqtt_config.get('client_id', fallback='local_mq_tester_sub')
        topics_str = mqtt_config.get('topics')
        topics = [t.strip() for t in topics_str.split(',')]
    except Exception as e:
        print(f"config.iniからの設定読み込みに失敗しました: {e}")
        log.error(f"config.iniからの設定読み込みに失敗しました: {e}")
        return

    log.debug(f"PID: [{os.getpid()}]")

    # MQTTクライアントの初期化
    client = mqtt.Client(client_id=sub_client_id , clean_session=True)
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

    # トピックの購読
    for t in topics:
        log.debug(f"トピックを購読します: {t}")
        client.subscribe(t, qos=0)

    # 永久ループで待機
    client.loop_forever()


if __name__ == "__main__":
    main()