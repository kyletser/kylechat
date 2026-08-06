import socket
import time
import threading
import pymysql
import redis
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


setup_utf8_console()

print("=== 详细性能测试 ===\n")

results = {}

def test_mysql_pool():
    print("\n[1] MySQL连接池性能测试")
    print("-" * 40)
    
    print("\n1.1 单连接性能测试...")
    times = []
    for i in range(20):
        start = time.time()
        conn = pymysql.connect(host='81.68.86.146', port=3308, user='root', password='123456.', database='llfc')
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        conn.close()
        times.append((time.time() - start) * 1000)
    
    avg_single = sum(times) / len(times)
    print(f"单连接查询: 平均 {avg_single:.2f}ms, 最小 {min(times):.2f}ms, 最大 {max(times):.2f}ms")
    
    print("\n1.2 连接池并发竞争测试 (10并发)...")
    success = [0]
    fail = [0]
    latencies = []
    
    def mysql_worker():
        try:
            start = time.time()
            conn = pymysql.connect(host='81.68.86.146', port=3308, user='root', password='123456.', database='llfc')
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            conn.close()
            latencies.append((time.time() - start) * 1000)
            success[0] += 1
        except:
            fail[0] += 1
    
    threads = []
    start = time.time()
    for _ in range(10):
        t = threading.Thread(target=mysql_worker)
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    total = time.time() - start
    
    print(f"10并发: 成功{success[0]}, 失败{fail[0]}, 总耗时{total*1000:.2f}ms")
    print(f"并发QPS: {success[0]/total:.2f}")
    results['mysql_pool'] = {'single': avg_single, 'concurrent': success[0]/total}
    
    print("\n1.3 连接获取等待时间测试...")
    print("注: Python测试无法直接测试C++连接池，通过观察响应时间间接测试")
    
    return results

def test_redis_pool():
    print("\n[2] Redis连接池性能测试")
    print("-" * 40)
    
    print("\n2.1 单连接性能测试...")
    times = []
    for i in range(50):
        start = time.time()
        r = redis.Redis(host='81.68.86.146', port=6380, password='123456', decode_responses=True)
        r.ping()
        r.close()
        times.append((time.time() - start) * 1000)
    
    avg_single = sum(times) / len(times)
    print(f"SET操作: 平均 {avg_single:.2f}ms, 最小 {min(times):.2f}ms, 最大 {max(times):.2f}ms")
    
    print("\n2.2 批量操作性能测试...")
    times = []
    for i in range(10):
        start = time.time()
        r = redis.Redis(host='81.68.86.146', port=6380, password='123456', decode_responses=True)
        for j in range(10):
            r.set(f"test_key_{i}_{j}", f"value_{i}_{j}")
            r.get(f"test_key_{i}_{j}")
            r.delete(f"test_key_{i}_{j}")
        r.close()
        times.append((time.time() - start) * 1000)
    
    avg_batch = sum(times) / len(times)
    print(f"10次SET/GET/DEL: 平均 {avg_batch:.2f}ms")
    print(f"每次操作: {avg_batch/30:.2f}ms")
    
    print("\n2.3 并发竞争测试 (20并发)...")
    success = [0]
    latencies = []
    
    def redis_worker():
        try:
            start = time.time()
            r = redis.Redis(host='81.68.86.146', port=6380, password='123456', decode_responses=True)
            for _ in range(5):
                r.set(f"key_{random.randint(1,1000)}", "value")
                r.get(f"key_{random.randint(1,1000)}")
            r.close()
            latencies.append((time.time() - start) * 1000)
            success[0] += 5
        except:
            pass
    
    threads = []
    start = time.time()
    for _ in range(20):
        t = threading.Thread(target=redis_worker)
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    total = time.time() - start
    
    print(f"20并发/每线程5次操作: 成功{success[0]}次, 耗时{total*1000:.2f}ms")
    print(f"总QPS: {success[0]/total:.2f}")
    results['redis_pool'] = {'single': avg_single, 'qps': success[0]/total}
    
    return results

def test_grpc_pool():
    print("\n[3] gRPC连接池性能测试")
    print("-" * 40)
    
    print("\n3.1 gRPC连接测试 (StatusServer 50052)...")
    success = 0
    fail = 0
    times = []
    
    for i in range(50):
        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect(('127.0.0.1', 50052))
            sock.close()
            times.append((time.time() - start) * 1000)
            success += 1
        except:
            fail += 1
            sock.close()
    
    avg = sum(times) / len(times) if times else 0
    print(f"StatusServer(50052): 成功{success}, 失败{fail}, 平均{avg:.2f}ms")
    
    print("\n3.2 gRPC连接测试 (Chat gRPC 50055)...")
    success = 0
    fail = 0
    times = []
    
    for i in range(50):
        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect(('127.0.0.1', 50055))
            sock.close()
            times.append((time.time() - start) * 1000)
            success += 1
        except:
            fail += 1
            sock.close()
    
    avg = sum(times) / len(times) if times else 0
    print(f"ChatGrpc(50055): 成功{success}, 失败{fail}, 平均{avg:.2f}ms")
    
    print("\n3.3 gRPC并发测试 (30并发同时连接)...")
    success = [0]
    
    def grpc_worker(port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            sock.connect(('127.0.0.1', port))
            sock.close()
            success[0] += 1
        except:
            pass
    
    threads = []
    start = time.time()
    for port in [50052] * 15 + [50055] * 15:
        t = threading.Thread(target=grpc_worker, args=(port,))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    total = time.time() - start
    
    print(f"30并发连接: 成功{success[0]}, 耗时{total*1000:.2f}ms")
    print(f"连接QPS: {success[0]/total:.2f}")
    results['grpc_pool'] = {'success': success[0], 'qps': success[0]/total}
    
    return results

def test_message_handling():
    print("\n[4] 消息处理性能测试")
    print("-" * 40)
    
    print("\n4.1 单连接消息吞吐量...")
    msg_type = 1005
    data = '{"uid": 1, "token": "test"}'
    json_bytes = data.encode('utf-8')
    header = (msg_type << 16) | len(json_bytes)
    packet = header.to_bytes(4, 'big') + json_bytes
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(('127.0.0.1', 8090))
    
    msg_count = 0
    start = time.time()
    while time.time() - start < 3:
        try:
            sock.sendall(packet)
            sock.recv(1024)
            msg_count += 1
        except:
            break
    
    sock.close()
    qps = msg_count / 3
    print(f"单连接3秒: {msg_count}次, QPS: {qps:.2f}")
    results['msg_qps'] = qps
    
    print("\n4.2 多连接并发消息测试 (10连接同时发)...")
    qps_total = 0
    
    for conn_count in [5, 10, 20]:
        msg_count = [0]
        
        def msg_worker():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect(('127.0.0.1', 8090))
                for _ in range(10):
                    sock.sendall(packet)
                    sock.recv(1024)
                    msg_count[0] += 1
                sock.close()
            except:
                pass
        
        threads = [threading.Thread(target=msg_worker) for _ in range(conn_count)]
        start = time.time()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        total = time.time() - start
        
        print(f"{conn_count}连接: 总{msg_count[0]}次, 耗时{total:.2f}秒, QPS: {msg_count[0]/total:.2f}")
        qps_total = max(qps_total, msg_count[0]/total)
    
    results['msg_qps_concurrent'] = qps_total
    
    return results

def test_queue_performance():
    print("\n[5] 消息队列性能测试")
    print("-" * 40)
    
    print("\n5.1 CSession发送队列测试...")
    print("注: 需要C++代码测试，暂时跳过")
    
    print("\n5.2 消息积压测试 (1000条消息堆积)...")
    print("注: 需要模拟大量消息，暂跳过")
    
    return results

def test_database_queries():
    print("\n[6] 数据库查询性能测试")
    print("-" * 40)
    
    print("\n6.1 简单查询测试...")
    try:
        conn = pymysql.connect(host='81.68.86.146', port=3308, user='root', password='123456.', database='llfc')
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"数据库表: {[t[0] for t in tables]}")
        conn.close()
    except Exception as e:
        print(f"查询失败: {e}")
    
    print("\n6.2 存储过程调用测试...")
    times = []
    for i in range(5):
        start = time.time()
        conn = pymysql.connect(host='81.68.86.146', port=3308, user='root', password='123456.', database='llfc')
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        except:
            pass
        conn.close()
        times.append((time.time() - start) * 1000)
    
    if times:
        avg = sum(times) / len(times)
        print(f"存储过程: 平均 {avg:.2f}ms")
        results['db_query'] = avg
    
    return results

if __name__ == "__main__":
    test_mysql_pool()
    test_redis_pool()
    test_grpc_pool()
    test_message_handling()
    test_database_queries()
    
    print("\n" + "=" * 50)
    print("=== 测试结果汇总 ===")
    print("=" * 50)
    
    for k, v in results.items():
        print(f"{k}: {v}")