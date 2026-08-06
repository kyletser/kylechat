import requests
import threading
import time
import socket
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

def test_gate_server():
    print("\n=== GateServer (8080) 测试 ===")
    
    print("\n1. HTTP基本连接测试...")
    success = 0
    fail = 0
    for i in range(200):
        try:
            r = requests.get("http://127.0.0.1:8080/get_test", timeout=2)
            if r.status_code == 200:
                success += 1
        except:
            fail += 1
    print(f"HTTP请求: 成功{success}, 失败{fail}")
    
    print("\n2. HTTP并发测试 (50并发)...")
    count = [0]
    def make_request():
        try:
            r = requests.get("http://127.0.0.1:8080/get_test", timeout=2)
            if r.status_code == 200:
                count[0] += 1
        except:
            pass
    
    threads = []
    start = time.time()
    for _ in range(50):
        t = threading.Thread(target=make_request)
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start
    
    print(f"50并发请求: {count[0]}次, 耗时{elapsed:.2f}秒, QPS: {count[0]/elapsed:.2f}")
    
    print("\n3. HTTP POST测试...")
    data = {"email": "test@example.com"}
    try:
        r = requests.post("http://127.0.0.1:8080/test_procedure", json=data, timeout=2)
        print(f"POST响应: {r.status_code}")
    except Exception as e:
        print(f"POST失败: {e}")
    
    return success

def test_varify_server():
    print("\n=== VarifyServer (50051) 测试 ===")
    
    print("\n1. TCP连接测试...")
    success = 0
    fail = 0
    for i in range(200):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect(('127.0.0.1', 50051))
            success += 1
            sock.close()
        except:
            fail += 1
            sock.close()
    print(f"TCP连接: 成功{success}, 失败{fail}")
    
    return success

def test_status_server():
    print("\n=== StatusServer (50052) 测试 ===")
    
    print("\n1. TCP连接测试...")
    success = 0
    fail = 0
    for i in range(200):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect(('127.0.0.1', 50052))
            success += 1
            sock.close()
        except:
            fail += 1
            sock.close()
    print(f"TCP连接: 成功{success}, 失败{fail}")
    
    return success

def test_chat_grpc():
    print("\n=== Chat gRPC (50055/50056) 测试 ===")
    
    print("\n1. gRPC连接测试...")
    success1 = 0
    success2 = 0
    
    for i in range(200):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect(('127.0.0.1', 50055))
            success1 += 1
            sock.close()
        except:
            sock.close()
    
    for i in range(200):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect(('127.0.0.1', 50056))
            success2 += 1
            sock.close()
        except:
            sock.close()
    
    print(f"50055连接: 成功{success1}")
    print(f"50056连接: 成功{success2}")
    
    return success1 + success2

def test_infrastructure():
    print("\n=== 基础设施测试 ===")
    
    print("\n1. Redis连接...")
    success = 0
    fail = 0
    for i in range(100):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        try:
            sock.connect(('81.68.86.146', 6380))
            success += 1
            sock.close()
        except:
            fail += 1
            sock.close()
    print(f"Redis(6380): 成功{success}, 失败{fail}")
    
    print("\n2. MySQL连接...")
    success = 0
    fail = 0
    for i in range(50):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        try:
            sock.connect(('81.68.86.146', 3308))
            success += 1
            sock.close()
        except:
            fail += 1
            sock.close()
    print(f"MySQL(3308): 成功{success}, 失败{fail}")
    
    return success

if __name__ == "__main__":
    setup_utf8_console()
    print("=== 全量服务性能测试 ===")
    
    test_gate_server()
    test_varify_server()
    test_status_server()
    test_chat_grpc()
    test_infrastructure()
    
    print("\n=== 测试完成 ===")