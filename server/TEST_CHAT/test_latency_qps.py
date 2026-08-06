import socket
import time
import threading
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

def test_latency(port, count):
    print(f"\n=== 延迟测试 {port} ===")
    
    msg_type = 1005
    data = '{"uid": 1, "token": "test"}'
    json_bytes = data.encode('utf-8')
    header = (msg_type << 16) | len(json_bytes)
    packet = header.to_bytes(4, 'big') + json_bytes
    
    latencies = []
    
    for i in range(count):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        try:
            sock.connect(('127.0.0.1', port))
            start = time.time()
            sock.sendall(packet)
            resp = sock.recv(1024)
            end = time.time()
            latencies.append((end - start) * 1000)
            sock.close()
        except Exception as e:
            sock.close()
    
    if latencies:
        latencies.sort()
        avg = sum(latencies) / len(latencies)
        p50 = latencies[int(len(latencies) * 0.5)]
        p99 = latencies[int(len(latencies) * 0.99)]
        
        print(f"成功: {len(latencies)}/{count}")
        print(f"平均延迟: {avg:.2f}ms")
        print(f"P50延迟: {p50:.2f}ms")
        print(f"P99延迟: {p99:.2f}ms")
        print(f"最小: {min(latencies):.2f}ms")
        print(f"最大: {max(latencies):.2f}ms")
    
    return latencies

def test_throughput(port, duration):
    print(f"\n=== 吞吐量测试 {port} ({duration}秒) ===")
    
    msg_type = 1005
    data = '{"uid": 1, "token": "test"}'
    json_bytes = data.encode('utf-8')
    header = (msg_type << 16) | len(json_bytes)
    packet = header.to_bytes(4, 'big') + json_bytes
    
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(('127.0.0.1', port))
    
    start_time = time.time()
    msg_count = 0
    
    while time.time() - start_time < duration:
        try:
            client.sendall(packet)
            resp = client.recv(1024)
            msg_count += 1
        except:
            break
    
    elapsed = time.time() - start_time
    qps = msg_count / elapsed
    
    client.close()
    
    print(f"总消息数: {msg_count}")
    print(f"耗时: {elapsed:.2f}秒")
    print(f"QPS: {qps:.2f}")
    
    return qps

if __name__ == "__main__":
    setup_utf8_console()
    print("=== 性能测试 ===")
    
    test_latency(8090, 50)
    test_latency(8091, 50)
    
    time.sleep(1)
    
    test_throughput(8090, 5)
    test_throughput(8091, 5)
    
    print("\n=== 测试完成 ===")