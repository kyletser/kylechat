import socket
import time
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

def test_simple_connections(port, count):
    print(f"\n=== 连接测试 {port} 端口 {count} 个连接 ===")
    success = 0
    fail = 0
    clients = []
    
    for i in range(count):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.connect(('127.0.0.1', port))
            success += 1
            clients.append(sock)
            if success % 1000 == 0:
                print(f"成功: {success}")
        except Exception as e:
            fail += 1
            sock.close()
    
    print(f"成功: {success}, 失败: {fail}")
    
    time.sleep(2)
    
    for sock in clients:
        sock.close()
    
    return success

def test_message_latency(port, count):
    print(f"\n=== 延迟测试: 发送 {count} 条消息 ===")
    
    msg_type = 1005
    data = '{"uid": 1, "token": "test"}'
    json_bytes = data.encode('utf-8')
    header = (msg_type << 16) | len(json_bytes)
    packet = header.to_bytes(4, 'big') + json_bytes
    
    latencies = []
    
    for i in range(count):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.connect(('127.0.0.1', port))
            start = time.time()
            sock.sendall(packet)
            resp = sock.recv(1024)
            end = time.time()
            latencies.append((end - start) * 1000)
            sock.close()
        except:
            pass
    
    if latencies:
        avg = sum(latencies) / len(latencies)
        print(f"平均延迟: {avg:.2f}ms")
        print(f"最小延迟: {min(latencies):.2f}ms")
        print(f"最大延迟: {max(latencies):.2f}ms")
    
    return latencies

if __name__ == "__main__":
    setup_utf8_console()
    print("开始负载测试...")
    
    test_simple_connections(8090, 2000)
    test_simple_connections(8091, 2000)
    
    time.sleep(1)
    
    test_message_latency(8090, 100)
    test_message_latency(8091, 100)
    
    print("\n=== 测试完成 ===")