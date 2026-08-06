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

def test_max_connections(port, result_dict, key):
    print(f"\n测试端口 {port}...")
    success = 0
    fail = 0
    clients = []
    
    for i in range(5000):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect(('127.0.0.1', port))
            success += 1
            clients.append(sock)
            if success % 1000 == 0:
                print(f"{port}: 成功 {success}")
        except:
            fail += 1
            sock.close()
    
    print(f"\n{port} 结果: 成功 {success}, 失败 {fail}")
    result_dict[key] = success
    
    time.sleep(1)
    
    for sock in clients:
        sock.close()

if __name__ == "__main__":
    setup_utf8_console()
    result = {}
    
    t1 = threading.Thread(target=test_max_connections, args=(8090, result, "8090"))
    t2 = threading.Thread(target=test_max_connections, args=(8091, result, "8091"))
    
    t1.start()
    t2.start()
    
    t1.join()
    t2.join()
    
    print(f"\n=== 最终结果 ===")
    print(f"ChatServer1(8090): {result.get('8090', 0)} 连接")
    print(f"ChatServer2(8091): {result.get('8091', 0)} 连接")
    print(f"总计: {result.get('8090', 0) + result.get('8091', 0)} 连接")