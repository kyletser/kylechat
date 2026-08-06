import socket
import threading
import time
import struct
import json
import random
import os
import sys


def setup_utf8_console():
    if os.name == 'nt':
        os.system('chcp 65001 > nul')
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

class ChatClient:
    def __init__(self, client_id, host='127.0.0.1', port=8090):
        self.client_id = client_id
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.host = host
        self.port = port
        self.uid = None
        
    def connect(self):
        try:
            self.sock.connect((self.host, self.port))
            return True
        except:
            return False
    
    def send_packet(self, msg_type, data):
        msg = {"type": msg_type, "data": data}
        json_str = json.dumps(msg)
        json_bytes = json_str.encode('utf-8')
        header = struct.pack('HH', msg_type, len(json_bytes))
        self.sock.sendall(header + json_bytes)
    
    def recv_packet(self, timeout=5):
        self.sock.settimeout(timeout)
        try:
            header = self.sock.recv(4)
            if len(header) < 4:
                return None
            msg_type, length = struct.unpack('HH', header)
            data = b''
            while len(data) < length:
                chunk = self.sock.recv(length - len(data))
                if not chunk:
                    return None
                data += chunk
            return json.loads(data.decode('utf-8'))
        except:
            return None
    
    def login(self, username, password):
        self.send_packet(1001, {"uid": username, "pwd": password})
        resp = self.recv_packet()
        if resp and resp.get("type") == 1001 and resp.get("data", {}).get("code") == 0:
            self.uid = username
            return True
        return False
    
    def send_chat(self, to_uid, message):
        self.send_packet(1005, {"to_uid": to_uid, "message": message})
        return self.recv_packet()
    
    def close(self):
        self.sock.close()

def test_latency(client_count=100, msg_count=10):
    print(f"\n=== 延迟测试 (每客户端 {msg_count} 条消息) ===")
    clients = []
    latencies = []
    
    for i in range(client_count):
        client = ChatClient(i, port=8090)
        if client.connect():
            clients.append(client)
    
    print(f"已连接: {len(clients)} 客户端")
    
    for i, client in enumerate(clients):
        for j in range(msg_count):
            to_uid = random.randint(1, 100)
            start = time.time()
            client.send_chat(f"user_{to_uid}", f"test_msg_{j}")
            end = time.time()
            latencies.append((end - start) * 1000)
    
    if latencies:
        avg = sum(latencies) / len(latencies)
        min_lat = min(latencies)
        max_lat = max(latencies)
        sorted_lat = sorted(latencies)
        p99 = sorted_lat[int(len(sorted_lat) * 0.99)]
        
        print(f"平均延迟: {avg:.2f}ms")
        print(f"最小延迟: {min_lat:.2f}ms")
        print(f"最大延迟: {max_lat:.2f}ms")
        print(f"P99延迟: {p99:.2f}ms")
    
    for client in clients:
        client.close()
    
    return avg

def test_throughput(duration=10):
    print(f"\n=== 吞吐量测试 ({duration}秒) ===")
    clients = []
    msg_count = 0
    start_time = time.time()
    
    for i in range(100):
        client = ChatClient(i, port=8090)
        if client.connect():
            clients.append(client)
    
    print(f"已连接: {len(clients)} 客户端")
    
    def send_messages():
        nonlocal msg_count
        for client in clients:
            while time.time() - start_time < duration:
                client.send_chat("user_1", "test")
                msg_count += 1
                time.sleep(0.01)
    
    threads = [threading.Thread(target=send_messages) for _ in range(len(clients))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    elapsed = time.time() - start_time
    qps = msg_count / elapsed
    
    print(f"总消息数: {msg_count}")
    print(f"耗时: {elapsed:.2f}秒")
    print(f"QPS: {qps:.2f}")
    
    for client in clients:
        client.close()
    
    return qps

def test_server_distribution():
    print(f"\n=== 两服务器分发测试 ===")
    clients1 = []
    clients2 = []
    
    for i in range(2000):
        client = ChatClient(i, port=8090)
        if client.connect():
            clients1.append(client)
    
    for i in range(2000):
        client = ChatClient(i, port=8091)
        if client.connect():
            clients2.append(client)
    
    print(f"ChatServer1(8090)连接数: {len(clients1)}")
    print(f"ChatServer2(8091)连接数: {len(clients2)}")
    print(f"总计: {len(clients1) + len(clients2)}")
    
    for client in clients1:
        client.close()
    for client in clients2:
        client.close()

if __name__ == "__main__":
    setup_utf8_console()
    test_server_distribution()
    time.sleep(1)
    test_latency(30, 10)
    test_throughput(5)
    print("\n=== 测试完成 ===")